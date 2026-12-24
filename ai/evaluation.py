"""Heuristic evaluation, belief-state sampling, and logical deduction for Dominoes.

CONTRACT.md exception: this is the ONLY AI file allowed to read `State` fields (read-only),
because a Domino heuristic and imperfect-information world sampler must inspect the active
player's own hand, public chain ends, unseen tiles, and public `lack_events`.
"""

# ==============================================================================
# [EN] Module: ai/evaluation.py — Heuristic score, PIMC world sampler & belief deductions
# [AR] الملف: دالة التقييم الاستدلالية، توليد العوالم المحتملة، وحساب احتمالات يد الخصم والاستنتاجات
# ==============================================================================

import random

from ai.minimax import WIN_SCORE
from game.constants import (
    ALL_TILES_MASK,
    HAS_PIP,
    PIPS,
    PLAYER_1,
    PLAYER_2,
    TILES,
    hand_pips,
)
from game.domino import open_ends
from game.state import State

# ---- heuristic weights ----
# [EN] Named weights tuned for pip minimization, shedding tiles quickly, and mobility.
# [AR] أوزان التقييم: تقليل النقاط المتبقية، التخلص من القطع بسرعة، وزيادة حرية اللعب مقارنة بالخصم
PIP_DIFF_WEIGHT = 1.0
TILE_COUNT_WEIGHT = 2.0
MOBILITY_WEIGHT = 1.5
DOUBLE_HOLD_PENALTY = 1.0

# [EN] Maximum rejection-sampling attempts to satisfy soft pass/draw constraints.
# [AR] الحد الأقصى لمحاولات العينة العشوائية لتحقيق قيود السحب والتمرير السابقة
MAX_SAMPLE_TRIES = 40


# [EN] Convert a tuple of tile IDs into a 28-bit integer mask.
# [AR] تحويل مجموعة أرقام القطع إلى قناع بت لسرعة العمليات المنطقية
def _hand_mask(hand):
    """Return a bitmask with bit `t` set for each tile ID `t` in `hand`."""
    mask = 0
    for tile_id in hand:
        mask |= 1 << tile_id
    return mask


# [EN] Bitmask of all tiles currently placed on the domino chain.
# [AR] قناع بت لجميع القطع المكشوفة والموضوعة حالياً على الطاولة
def _chain_mask(state):
    """Return a bitmask of all tiles already played in the center and both arms."""
    mask = 0
    if state.center is not None:
        mask |= 1 << state.center[0]
    for rec in state.left_arm:
        mask |= 1 << rec[0]
    for rec in state.right_arm:
        mask |= 1 << rec[0]
    return mask


# [EN] Yield tile IDs corresponding to set bits in integer mask.
# [AR] استخراج أرقام القطع من قناع البت
def _iter_bits(mask):
    """Yield every bit index set in `mask`."""
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


# [EN] Return (unseen_mask, opp_hand_size, constraints) using ONLY public info + own hand.
# [AR] تجميع كل المعلومات المسموح للاعب معرفتها دون النظر إلى يد الخصم الحقيقية
def _public_knowledge(state, player_num):
    """Return `(my_mask, unseen_mask, opp_size, constraints)` visible to `player_num`."""
    idx = player_num - 1
    opp_idx = 1 - idx
    my_mask = _hand_mask(state.hands[idx])
    unseen_mask = ALL_TILES_MASK & ~my_mask & ~_chain_mask(state)
    opp_size = len(state.hands[opp_idx])
    opp_drawn = state.drawn[opp_idx]
    constraints = [
        (HAS_PIP[left_val] | HAS_PIP[right_val], opp_drawn - drawn_before)
        for (left_val, right_val, drawn_before) in state.lack_events[opp_idx]
    ]
    return my_mask, unseen_mask, opp_size, constraints


# [EN] Evaluate a Domino State from `player`'s perspective (strictly inside (-WIN_SCORE, +WIN_SCORE)).
# [AR] تقييم حالة الدومينو من منظور اللاعب الحالي بالاعتماد على النقاط وعدد القطع والحركة المتاحة
def evaluate(game, state, player):
    """Heuristic score of `state` for `player` (higher = better)."""
    if game.is_terminal(state):
        u = game.utility(state, player)
        if u > 0:
            return WIN_SCORE
        if u < 0:
            return -WIN_SCORE
        return 0

    idx = player - 1
    opp_idx = 1 - idx
    my_hand = state.hands[idx]
    opp_hand = state.hands[opp_idx]

    pip_diff = hand_pips(opp_hand) - hand_pips(my_hand)
    count_diff = len(opp_hand) - len(my_hand)

    ends = open_ends(state)
    if ends is None:
        mob_diff = 0
    else:
        ends_mask = HAS_PIP[ends[0]] | HAS_PIP[ends[1]]
        my_mob = (_hand_mask(my_hand) & ends_mask).bit_count()
        opp_mob = (_hand_mask(opp_hand) & ends_mask).bit_count()
        mob_diff = my_mob - opp_mob

    my_doubles = sum(1 for t in my_hand if TILES[t][0] == TILES[t][1])
    opp_doubles = sum(1 for t in opp_hand if TILES[t][0] == TILES[t][1])
    double_diff = opp_doubles - my_doubles

    return (
        PIP_DIFF_WEIGHT * pip_diff
        + TILE_COUNT_WEIGHT * count_diff
        + MOBILITY_WEIGHT * mob_diff
        + DOUBLE_HOLD_PENALTY * double_diff
    )


# [EN] Sample a valid assignment of unseen tiles to (opponent_hand, boneyard) respecting deductions.
# [AR] توليد عالم ممكن للقطع المخفية يحترم كل الاستنتاجات المنطقية من مرات السحب والتمرير السابقة
def _sample_assignment(state, player_num, rng):
    """Return `(opp_hand_tuple, boneyard_tuple)` consistent with public lack events."""
    _, unseen_mask, opp_size, constraints = _public_knowledge(state, player_num)
    unseen = list(_iter_bits(unseen_mask))

    # [EN] Hard constraints: D == 0 means the opponent passed with no draws -> holds zero matching tiles.
    # [AR] قيد مؤكد: التمرير مع كومة سحب فارغة يثبت أن الخصم لا يملك أي قطعة تحمل قيمتي الطرفين
    hard_forbidden = 0
    for mask, max_allowed in constraints:
        if max_allowed == 0:
            hard_forbidden |= mask

    allowed = [t for t in unseen if not (hard_forbidden >> t) & 1]
    forbidden = [t for t in unseen if (hard_forbidden >> t) & 1]

    opp_tiles = []
    rest_tiles = []
    for _ in range(MAX_SAMPLE_TRIES):
        rng.shuffle(allowed)
        rng.shuffle(forbidden)
        if len(allowed) >= opp_size:
            opp_tiles = allowed[:opp_size]
            rest_tiles = allowed[opp_size:] + forbidden
        else:
            needed = opp_size - len(allowed)
            opp_tiles = allowed + forbidden[:needed]
            rest_tiles = forbidden[needed:]

        opp_mask = _hand_mask(opp_tiles)
        if all((opp_mask & mask).bit_count() <= max_allowed for mask, max_allowed in constraints):
            break

    rng.shuffle(rest_tiles)
    sort_key = lambda t: (PIPS[t], t)
    return tuple(sorted(opp_tiles, key=sort_key)), tuple(rest_tiles)


# [EN] Build a determinized NEW State for PIMC search without peeking at opponent's true hand.
# [AR] بناء حالة جديدة متوافقة مع المعرفة الجزئية لاستخدامها داخل بحث المونت كارلو دون غش
def sample_world(state, player_num, rng=None):
    """Return a NEW determinized `State` keeping `player_num`'s hand & board unchanged."""
    local_rng = rng if rng is not None else random.Random()
    opp_hand, boneyard = _sample_assignment(state, player_num, local_rng)
    if player_num == PLAYER_1:
        hands = (state.hands[0], opp_hand)
    else:
        hands = (opp_hand, state.hands[1])

    return State(
        hands=hands,
        boneyard=boneyard,
        center=state.center,
        left_arm=state.left_arm,
        right_arm=state.right_arm,
        player=state.player,
        starter_tile=state.starter_tile,
        passes=state.passes,
        drawn=state.drawn,
        lack_events=state.lack_events,
        noted_lack=state.noted_lack,
        last_move=state.last_move,
        winner=state.winner,
        blocked=state.blocked,
        points=state.points,
        moves_played=state.moves_played,
    )


# [EN] Estimate probability that each unseen tile lies in the opponent's hand.
# [AR] تقدير احتمال وجود كل قطعة مخفية داخل يد الخصم عبر محاكاة عدد كبير من العوالم
def compute_belief(state, player_num, rng=None, samples=120):
    """Return `{tile_id: probability}` for every unseen tile being in the opponent's hand."""
    local_rng = rng if rng is not None else random.Random()
    _, unseen_mask, _, _ = _public_knowledge(state, player_num)
    counts = {tile_id: 0 for tile_id in _iter_bits(unseen_mask)}
    if not counts or samples <= 0:
        return counts
    for _ in range(samples):
        opp_hand, _ = _sample_assignment(state, player_num, local_rng)
        for tile_id in opp_hand:
            counts[tile_id] += 1
    return {tile_id: c / samples for tile_id, c in counts.items()}


# [EN] Generate human-readable logical deductions about the opponent from public lack events.
# [AR] صياغة استنتاجات منطقية مقروءة حول القطع المفقودة لدى الخصم اعتماداً على تاريخ السحب والتمرير
def format_deductions(state, observer):
    """Return list of readable deduction strings observed by `observer` about their opponent."""
    opp = (PLAYER_1 + PLAYER_2) - observer
    opp_idx = opp - 1
    lines = []
    for left_val, right_val, drawn_before in state.lack_events[opp_idx]:
        max_held = state.drawn[opp_idx] - drawn_before
        vals = f"{left_val}" if left_val == right_val else f"{left_val} or {right_val}"
        if max_held == 0:
            lines.append(
                f"Player {opp} could not play on {left_val}|{right_val} with empty boneyard "
                f"-> certainly holds no {vals}."
            )
        else:
            lines.append(
                f"Player {opp} drew {max_held} tile(s) after failing on {left_val}|{right_val} "
                f"-> holds at most {max_held} tile(s) with {vals}."
            )
    return lines
