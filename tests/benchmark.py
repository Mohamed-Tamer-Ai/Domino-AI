"""Benchmark: pruning speedup, speed per AI level, and mirrored-deal tournament.

Run: python tests/benchmark.py          (default 10 games per pairing)
     python tests/benchmark.py 20       (20 games per pairing)
"""

# ==============================================================================
# [EN] Module: tests/benchmark.py — Pruning speedup, level speed & mirrored tournament
# [AR] الملف: قياس تسريع التقليم وسرعة كل مستوى صعوبة وإقامة دوري متكافئ بتبادل التوزيعات
# ==============================================================================

import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai.difficulty import DIFFICULTY_LEVELS
from ai.evaluation import evaluate
from ai.minimax import minimax_decision
from game.constants import EMPTY, NUM_TILES, PLAYER_1, PLAYER_2
from game.domino import Domino
from players.ai_player import AIPlayer

MAX_PLAIN_DEPTH = 7     # plain minimax slows down steeply past depth 7
MAX_PRUNED_DEPTH = 9


# [EN] Find a rich mid-game position with >= 5 legal moves for pruning comparison.
# [AR] إيجاد موقف غني في منتصف الجولة بخمس حركات أو أكثر لقياس أثر التقليم بدقة
def find_branching_state(game):
    """Search deterministic deals for an early position with at least 5 legal moves."""
    best_state = game.initial_state()
    best_len = 0
    for seed in range(80):
        g = Domino(seed=seed)
        state = g.initial_state()
        for _ in range(12):
            if g.is_terminal(state):
                break
            legal = g.actions(state)
            if len(legal) > best_len:
                best_len = len(legal)
                best_state = state
            if best_len >= 6:
                return best_state
            state = g.result(state, legal[0])
    return best_state


def measure(game, state, depth, prune):
    """Return (seconds, nodes) needed to pick a move in `state`."""
    stats = {"nodes": 0}
    start = time.perf_counter()
    minimax_decision(game, state, depth, evaluate, prune=prune, stats=stats)
    return time.perf_counter() - start, stats["nodes"]


def pruning_table(game):
    """Compare plain Minimax vs Alpha-Beta (with heavy-first move ordering)."""
    state = find_branching_state(game)
    n_moves = len(game.actions(state))
    print(f"== Branching position ({n_moves} legal moves): plain Minimax vs Alpha-Beta ==")
    print(f"{'depth':>5} | {'minimax nodes':>13} {'time':>8} | {'alpha-beta nodes':>16} {'time':>8} | {'speed-up':>8}")
    for depth in range(1, MAX_PRUNED_DEPTH + 1):
        ab_time, ab_nodes = measure(game, state, depth, prune=True)
        if depth <= MAX_PLAIN_DEPTH:
            mm_time, mm_nodes = measure(game, state, depth, prune=False)
            speedup = mm_time / max(ab_time, 1e-9)
            print(f"{depth:>5} | {mm_nodes:>13,} {mm_time:>7.3f}s | {ab_nodes:>16,} {ab_time:>7.3f}s | "
                  f"{speedup:>7.1f}x")
        else:
            print(f"{depth:>5} | {'-':>13} {'-':>8} | {ab_nodes:>16,} {ab_time:>7.3f}s | {'-':>8}")
    print()


def speed_per_level(game):
    """Measure average & slowest move time, nodes, and worlds over 2 self-play rounds."""
    print("== Time per move (2 full self-play rounds per level) ==")
    for level, cfg in DIFFICULTY_LEVELS.items():
        times, nodes, worlds, moves = [], [], [], 0
        for seed in (101, 202):
            g = Domino(seed=seed)
            p1 = AIPlayer(level, seed=seed)
            p2 = AIPlayer(level, seed=seed + 10)
            players = {PLAYER_1: p1, PLAYER_2: p2}
            state = g.initial_state()
            while not g.is_terminal(state):
                p = players[g.player(state)]
                action = p.choose_action(g, state)
                if not p.last_stats["forced"]:
                    times.append(p.last_stats["time"])
                    nodes.append(p.last_stats["nodes"])
                    worlds.append(p.last_stats["worlds"])
                moves += 1
                state = g.result(state, action)
        avg_t = sum(times) / max(1, len(times))
        max_t = max(times, default=0.0)
        avg_n = sum(nodes) // max(1, len(nodes))
        avg_w = sum(worlds) / max(1, len(worlds))
        print(
            f"{level:7s} depth {cfg['depth']} worlds {cfg['worlds']:>2}: "
            f"avg {avg_t:.3f}s, slowest {max_t:.3f}s, avg nodes {avg_n:,}, "
            f"avg worlds {avg_w:.1f}, total moves {moves}"
        )
    print()


def play_deal(game, order, p1, p2):
    """Play one round from an explicit tile permutation and return final State."""
    players = {PLAYER_1: p1, PLAYER_2: p2}
    state = game.deal_from_order(order)
    while not game.is_terminal(state):
        state = game.result(state, players[game.player(state)].choose_action(game, state))
    return state


def tournament(game, games_per_pairing):
    """Round-robin using mirrored deals so each pairing swaps both hands fairly."""
    # Ensure even count so deals are cleanly paired
    pairs = max(1, games_per_pairing // 2)
    total_games = pairs * 2
    print(f"== Mirrored Tournament ({total_games} games per pairing) ==")
    rng = random.Random(42)
    levels = list(DIFFICULTY_LEVELS)

    for i, lvl_a in enumerate(levels):
        for lvl_b in levels[i + 1:]:
            wins_a = wins_b = draws = 0
            pts_a = pts_b = 0
            for pair_idx in range(pairs):
                order = list(range(NUM_TILES))
                rng.shuffle(order)
                swapped_order = order[7:14] + order[:7] + order[14:]
                for g_idx, deal_order in enumerate((order, swapped_order)):
                    a_p1 = (g_idx == 0)
                    p1 = AIPlayer(lvl_a if a_p1 else lvl_b, seed=1000 + pair_idx * 7 + g_idx)
                    p2 = AIPlayer(lvl_b if a_p1 else lvl_a, seed=2000 + pair_idx * 7 + g_idx)
                    end = play_deal(game, deal_order, p1, p2)
                    if end.winner == EMPTY:
                        draws += 1
                    elif (end.winner == PLAYER_1) == a_p1:
                        wins_a += 1
                        pts_a += end.points
                    else:
                        wins_b += 1
                        pts_b += end.points
            print(
                f"{lvl_a:>6} vs {lvl_b:<6}: {lvl_a} wins {wins_a:>2} ({pts_a:>3} pts) | "
                f"draws {draws:>2} | {lvl_b} wins {wins_b:>2} ({pts_b:>3} pts)"
            )
    print()


def main():
    games = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    game = Domino(seed=0)
    pruning_table(game)
    speed_per_level(game)
    tournament(game, games)


if __name__ == "__main__":
    main()
