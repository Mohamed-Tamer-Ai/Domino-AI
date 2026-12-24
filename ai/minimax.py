"""Minimax with Alpha-Beta pruning, move ordering, and PIMC wrapper.

Uses ONLY the 6 Game methods (see CONTRACT.md), so the same code also plays Nim (tests/mock_nim.py).

Score convention:
- A finished game is scored with terminal_value():
    win  ->  +WIN_SCORE + utility * 100 + depth   (bigger & faster wins rank highest)
    loss ->  -WIN_SCORE + utility * 100 - depth   (smaller & slower losses rank highest)
    draw ->  0
- At the depth limit the heuristic `evaluate(game, state, my_player)` is used. It always stays
  strictly between -WIN_SCORE and +WIN_SCORE, so a real win is always better than any heuristic.
- For imperfect-information games like Domino, `pimc_decision()` averages Alpha-Beta values
  over multiple sampled consistent worlds (Perfect-Information Monte Carlo).
"""

# ==============================================================================
# [EN] Module: ai/minimax.py — Depth-limited Minimax, Alpha-Beta & PIMC search
# [AR] الملف: خوارزمية البحث التنافسي محددة العمق مع تقليم ألفا-بيتا والبحث المونت كارلو للمعلومات المخفية
# ==============================================================================

import random
import time

# [EN] Large terminal magnitude far above any heuristic score in Domino (~150 max).
# [AR] قيمة ضخمة لحالات الفوز والخسارة تفوق أي تقدير استدلالي لضمان أولوية الحسم الحقيقي
WIN_SCORE = 1_000_000


# [EN] Increment visited node counter if caller passed a stats dict (for GUI/benchmark).
# [AR] زيادة عداد العقد التي زارتها الخوارزمية عند تمرير قاموس إحصائيات
def _count_node(stats):
    """Add one visited node to `stats` (if the caller wants statistics)."""
    if stats is not None:
        stats["nodes"] += 1


# [EN] Bigger and faster wins score higher; smaller and slower losses score higher.
# [AR] الفوز الأكبر والأسرع يحصل على درجة أعلى، والخسارة الأصغر والأبطأ تكون أقل ضرراً
def terminal_value(game, state, depth, my_player):
    """Value of a finished game for `my_player`, preferring bigger & faster wins."""
    score = game.utility(state, my_player)
    if score > 0:
        return WIN_SCORE + score * 100 + depth
    if score < 0:
        return -WIN_SCORE + score * 100 - depth
    return 0


# [EN] Plain depth-limited Minimax without pruning (baseline for tests and speedup comparison).
# [AR] نسخة البحث التنافسي الصريحة بدون تقليم وتستخدم مرجعاً لاختبار الدقة ومقارنة السرعة
def minimax_value(game, state, depth, my_player, evaluate, stats=None):
    """Plain depth-limited minimax value of `state` for `my_player` (no pruning)."""
    _count_node(stats)
    if game.is_terminal(state):
        return terminal_value(game, state, depth, my_player)
    if depth == 0:
        return evaluate(game, state, my_player)

    values = [
        minimax_value(game, game.result(state, action), depth - 1, my_player, evaluate, stats)
        for action in game.actions(state)
    ]
    # Ask the game whose turn it is instead of alternating a boolean (see CONTRACT.md).
    # [EN] Dynamic MAX/MIN handles non-alternating draw streaks in Domino correctly.
    # [AR] سؤال اللعبة عن صاحب الدور الفعلي يضمن صحة البحث عند سحب القطع وتكرار الدور
    if game.player(state) == my_player:
        return max(values)
    return min(values)


# [EN] Build (action, child) pairs once; stable sort puts immediate wins first.
# [AR] توليد الحالات التالية مرة واحدة مع ترتيب الفوز الفوري أولاً والحفاظ على ترتيب القطع الثقيلة
def _ordered_children(game, state, my_player, order=True):
    """Return [(action, child_state), ...], most promising first if `order` is True."""
    children = [(action, game.result(state, action)) for action in game.actions(state)]
    if order and len(children) > 1:
        maximizing = game.player(state) == my_player
        children.sort(key=lambda pair: game.utility(pair[1], my_player), reverse=maximizing)
    return children


# [EN] Public helper sorting actions by immediate utility (winning move first).
# [AR] دالة مساعدة لترتيب الحركات بحيث تُختبر الحركات الحاسمة أولاً لتعزيز التقليم
def order_actions(game, state, actions, my_player):
    """Sort `actions` so immediate winning moves are tried first."""
    maximizing = game.player(state) == my_player

    def score(action):
        return game.utility(game.result(state, action), my_player)

    return sorted(actions, key=score, reverse=maximizing)


# [EN] Alpha-Beta pruning: returns exact same value as minimax_value while pruning branches.
# [AR] تقليم ألفا-بيتا يعيد نفس القيمة الدقيقة للبحث الكامل لكنه يتخطى الفروع غير المؤثرة
def alphabeta_value(game, state, depth, alpha, beta, my_player, evaluate, order=True, stats=None):
    """Same value as minimax_value, but skips branches that cannot change the result.

    alpha: best value MAX can already guarantee on the current path.
    beta:  best value MIN can already guarantee on the current path.
    """
    _count_node(stats)
    if game.is_terminal(state):
        return terminal_value(game, state, depth, my_player)
    if depth == 0:
        return evaluate(game, state, my_player)

    children = _ordered_children(game, state, my_player, order)

    # [EN] MAX node: raise alpha and prune when value >= beta.
    # [AR] عقدة التعظيم: ترفع الحد الأدنى المضمون وتتوقف فوراً عند تجاوز حد الخصم الأعلى
    if game.player(state) == my_player:  # MAX node
        value = float("-inf")
        for _, child in children:
            value = max(value, alphabeta_value(game, child, depth - 1, alpha, beta,
                                               my_player, evaluate, order, stats))
            alpha = max(alpha, value)
            if value >= beta:
                break
        return value

    # [EN] MIN node: lower beta and prune when value <= alpha.
    # [AR] عقدة التقليل: تخفض الحد الأعلى وتتوقف فوراً إذا أصبحت أقل من خيارنا المضمون
    value = float("inf")  # MIN node
    for _, child in children:
        value = min(value, alphabeta_value(game, child, depth - 1, alpha, beta,
                                           my_player, evaluate, order, stats))
        beta = min(beta, value)
        if value <= alpha:
            break
    return value


# [EN] Root search on a fully known state: returns the strictly best legal action.
# [AR] دالة القرار الرئيسية على حالة معلومة بالكامل لإرجاع أفضل حركة قانونية
def minimax_decision(game, state, depth, evaluate, prune=True, order=True, stats=None):
    """Return the best action for the player whose turn it is in `state`."""
    my_player = game.player(state)
    legal = game.actions(state)
    if len(legal) == 1:
        _count_node(stats)
        return legal[0]

    _count_node(stats)
    best_action = None
    best_value = float("-inf")
    for action, child in _ordered_children(game, state, my_player, order):
        if prune:
            value = alphabeta_value(game, child, depth - 1, best_value, float("inf"),
                                    my_player, evaluate, order, stats)
        else:
            value = minimax_value(game, child, depth - 1, my_player, evaluate, stats)
        if value > best_value:
            best_value, best_action = value, action
    return best_action


# [EN] Perfect-Information Monte Carlo: average Alpha-Beta evaluations over sampled worlds.
# [AR] البحث المونت كارلو بالمعلومات الكاملة: تقييم كل حركة على عوالم مخفية متوافقة وأخذ المتوسط
def pimc_decision(
    game,
    state,
    depth,
    evaluate,
    sample_world_fn,
    worlds=12,
    time_budget=1.2,
    prune=True,
    order=True,
    stats=None,
    rng=None,
):
    """Choose the move with the highest average Alpha-Beta value across sampled worlds."""
    legal = game.actions(state)
    if len(legal) == 1:
        _count_node(stats)
        if stats is not None:
            stats["worlds"] = 0
            stats["move_scores"] = [(legal[0], None)]
        return legal[0]

    my_player = game.player(state)
    local_rng = rng if rng is not None else random.Random()
    totals = [0.0] * len(legal)
    sampled = 0
    start = time.perf_counter()

    # [EN] Always sample at least 3 worlds before checking the wall-clock time budget.
    # [AR] اختبار 3 عوالم على الأقل قبل فحص الميزانية الزمنية لضمان ثبات القرار
    while sampled < worlds and (sampled < 3 or time.perf_counter() - start < time_budget):
        world = sample_world_fn(state, my_player, local_rng)
        for idx, action in enumerate(legal):
            child = game.result(world, action)
            if prune:
                value = alphabeta_value(game, child, depth - 1, float("-inf"), float("inf"),
                                        my_player, evaluate, order, stats)
            else:
                value = minimax_value(game, child, depth - 1, my_player, evaluate, stats)
            totals[idx] += value
        sampled += 1

    averages = [total / max(1, sampled) for total in totals]
    best_idx = 0
    for idx in range(1, len(legal)):
        if averages[idx] > averages[best_idx]:
            best_idx = idx

    if stats is not None:
        stats["worlds"] = sampled
        stats["move_scores"] = list(zip(legal, averages))
    return legal[best_idx]
