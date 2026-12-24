"""Automated verification tests for Minimax, Alpha-Beta, PIMC, and evaluation.

Run: python tests/test_minimax.py
"""

# ==============================================================================
# [EN] Module: tests/test_minimax.py — Proof of correctness for search & world sampling
# [AR] الملف: اختبارات إثبات صحة Minimax و Alpha-Beta و PIMC والاستنتاج المنطقي
# ==============================================================================

import os
import random
import sys

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(TESTS_DIR))
sys.path.insert(0, TESTS_DIR)

from ai.evaluation import evaluate, format_deductions, sample_world
from ai.minimax import (
    WIN_SCORE,
    alphabeta_value,
    minimax_decision,
    minimax_value,
    pimc_decision,
)
from game.constants import (
    ACT_PLAY,
    EMPTY,
    HAS_PIP,
    NUM_TILES,
    PLAYER_1,
    PLAYER_2,
    SIDE_LEFT,
    SIDE_RIGHT,
    TILE_INDEX,
)
from game.domino import Domino
from game.state import State
from mock_nim import NimGame, nim_evaluate


def _midgame_domino_state():
    """Return a deterministic branching Domino position with multiple legal moves."""
    game = Domino(seed=99)
    state = game.initial_state()
    state = game.result(state, game.actions(state)[0])  # play starter
    # Play 2 more moves if deterministic, then return a branching position
    for _ in range(10):
        if len(game.actions(state)) >= 3 or game.is_terminal(state):
            break
        state = game.result(state, game.actions(state)[0])
    return game, state


def test_nim_optimal_winning_move():
    nim = NimGame(stones=10)
    state = nim.initial_state()
    # 10 mod 4 == 2 -> winning move is to take 2 stones (leaving 8)
    best = minimax_decision(nim, state, depth=12, evaluate=nim_evaluate, prune=True)
    assert best == 2, f"Expected 2 on Nim(10), got {best}"


def test_nim_alphabeta_matches_minimax():
    nim = NimGame()
    for stones in range(1, 10):
        state = (stones, 1)
        mm_val = minimax_value(nim, state, depth=10, my_player=1, evaluate=nim_evaluate)
        ab_ord = alphabeta_value(nim, state, depth=10, alpha=float("-inf"), beta=float("inf"),
                                 my_player=1, evaluate=nim_evaluate, order=True)
        ab_raw = alphabeta_value(nim, state, depth=10, alpha=float("-inf"), beta=float("inf"),
                                 my_player=1, evaluate=nim_evaluate, order=False)
        assert mm_val == ab_ord == ab_raw, f"Mismatch on Nim({stones}): {mm_val} vs {ab_ord} vs {ab_raw}"


def test_nim_alphabeta_prunes_nodes():
    nim = NimGame(stones=10)
    state = nim.initial_state()
    mm_stats = {"nodes": 0}
    ab_stats = {"nodes": 0}
    minimax_value(nim, state, depth=10, my_player=1, evaluate=nim_evaluate, stats=mm_stats)
    alphabeta_value(nim, state, depth=10, alpha=float("-inf"), beta=float("inf"),
                    my_player=1, evaluate=nim_evaluate, order=True, stats=ab_stats)
    assert ab_stats["nodes"] < mm_stats["nodes"], (
        f"Expected fewer nodes with Alpha-Beta: {ab_stats['nodes']} vs {mm_stats['nodes']}"
    )


def test_domino_alphabeta_matches_minimax():
    game, state = _midgame_domino_state()
    me = game.player(state)
    for depth in (1, 2, 3, 4):
        mm_stats = {"nodes": 0}
        ab_stats = {"nodes": 0}
        mm_val = minimax_value(game, state, depth, me, evaluate, stats=mm_stats)
        ab_ord = alphabeta_value(game, state, depth, float("-inf"), float("inf"),
                                 me, evaluate, order=True, stats=ab_stats)
        ab_raw = alphabeta_value(game, state, depth, float("-inf"), float("inf"),
                                 me, evaluate, order=False)
        assert mm_val == ab_ord == ab_raw, (
            f"Depth {depth} mismatch: mm={mm_val}, ab_ord={ab_ord}, ab_raw={ab_raw}"
        )
        if depth >= 2:
            assert ab_stats["nodes"] <= mm_stats["nodes"]


def test_domino_takes_immediate_win():
    # Center is 3|6 -> ends (3, 6). P1 holds 3|4 (wins immediately!) and 1|2 (dead).
    # Better case: P1 holds 3|4 (goes out immediately) -> must pick 3|4.
    t_36 = TILE_INDEX[(3, 6)]
    t_34 = TILE_INDEX[(3, 4)]
    t_66 = TILE_INDEX[(6, 6)]
    t_01 = TILE_INDEX[(0, 1)]
    t_25 = TILE_INDEX[(2, 5)]
    state = State(
        hands=((t_34, t_66), (t_01, t_25)),
        boneyard=(),
        center=(t_36, 3, 6),
        left_arm=(),
        right_arm=(),
        player=PLAYER_1,
        starter_tile=t_36,
        passes=0,
        drawn=(0, 0),
        lack_events=((), ()),
        noted_lack=False,
        last_move=None,
        winner=EMPTY,
        blocked=False,
        points=0,
        moves_played=1,
    )
    game = Domino()
    # One-tile win check: P1 holds only 3|4 -> trivial; let's check 2-ply win where 6|6 blocks vs 3|4 leaves win
    t_45 = TILE_INDEX[(4, 5)]
    t_55 = TILE_INDEX[(5, 5)]
    win_state = State(
        hands=((t_34,), (t_45, t_55)),
        boneyard=(),
        center=(t_36, 3, 6),
        left_arm=(),
        right_arm=(),
        player=PLAYER_1,
        starter_tile=t_36,
        passes=0,
        drawn=(0, 0),
        lack_events=((), ()),
        noted_lack=False,
        last_move=None,
        winner=EMPTY,
        blocked=False,
        points=0,
        moves_played=1,
    )
    best = minimax_decision(game, win_state, depth=3, evaluate=evaluate)
    assert best == (ACT_PLAY, t_34, SIDE_LEFT)

    # Also test 2-ply forced win when P1 has TWO legal moves:
    # Center 3|6 -> P1 has 3|4 (leaves ends 4,6) and 6|6 (leaves ends 3,6).
    # P2 has only 1|2 (cannot play on either -> passes!).
    # On 3|4, P1 next plays 6|6? No, 6|6 matches 6! Both win in 3 plies, so pick higher immediate win first:
    # Let's craft a clear 2-move preference where playing 6|6 wins after P2 passes and 3|3 gives P2 a win!
    t_33 = TILE_INDEX[(3, 3)]
    t_35 = TILE_INDEX[(3, 5)]
    trap_state = State(
        hands=((t_33, t_66), (t_35,)),
        boneyard=(),
        center=(t_36, 3, 6),
        left_arm=(),
        right_arm=(),
        player=PLAYER_1,
        starter_tile=t_36,
        passes=0,
        drawn=(0, 0),
        lack_events=((), ()),
        noted_lack=False,
        last_move=None,
        winner=EMPTY,
        blocked=False,
        points=0,
        moves_played=1,
    )
    # If P1 plays 3|3 (left): ends become (3, 6) -> P2 plays 3|5 and GOES OUT (P1 loses!).
    # If P1 plays 6|6 (right): ends become (3, 6) -> wait, both keep 3!
    # So use center (2, 6): P1 has 2|2 and 6|6; P2 has 2|5 -> playing 2|2 lets P2 go out? No, 6|6 leaves 2!
    # Center (2, 6), P1 has 2|3 and 6|5; P2 has 3|4:
    #   - P1 plays 2|3 -> ends (3, 6) -> P2 plays 3|4 and GOES OUT!
    #   - P1 plays 6|5 -> ends (2, 5) -> P2 has NO move and passes -> P1 plays 2|3 and WINS!
    t_26 = TILE_INDEX[(2, 6)]
    t_23 = TILE_INDEX[(2, 3)]
    t_56 = TILE_INDEX[(5, 6)]
    clear_trap = State(
        hands=((t_23, t_56), (t_34,)),
        boneyard=(),
        center=(t_26, 2, 6),
        left_arm=(),
        right_arm=(),
        player=PLAYER_1,
        starter_tile=t_26,
        passes=0,
        drawn=(0, 0),
        lack_events=((), ()),
        noted_lack=False,
        last_move=None,
        winner=EMPTY,
        blocked=False,
        points=0,
        moves_played=1,
    )
    best_safe = minimax_decision(game, clear_trap, depth=4, evaluate=evaluate)
    assert best_safe == (ACT_PLAY, t_56, SIDE_RIGHT), f"Expected safe winning move 5|6 R, got {best_safe}"


def test_evaluate_stays_within_bounds():
    rng = random.Random(10)
    game = Domino(seed=10)
    for _ in range(25):
        state = game.initial_state()
        while not game.is_terminal(state):
            score = evaluate(game, state, game.player(state))
            assert -WIN_SCORE < score < WIN_SCORE, f"Heuristic out of bounds: {score}"
            state = game.result(state, rng.choice(game.actions(state)))


def test_sample_world_conserves_tiles_and_respects_hard_deduction():
    # Mark that Player 2 failed to play on ends (6, 6) with 0 draws after -> holds NO 6s!
    t_66 = TILE_INDEX[(6, 6)]
    t_01 = TILE_INDEX[(0, 1)]
    t_02 = TILE_INDEX[(0, 2)]
    used = {t_66, t_01, t_02}
    remaining = tuple(t for t in range(NUM_TILES) if t not in used)
    state = State(
        hands=((t_01,), (t_02,)),
        boneyard=remaining,
        center=(t_66, 6, 6),
        left_arm=(),
        right_arm=(),
        player=PLAYER_1,
        starter_tile=t_66,
        passes=1,
        drawn=(0, 0),
        lack_events=((), ((6, 6, 0),)),
        noted_lack=False,
        last_move=None,
        winner=EMPTY,
        blocked=False,
        points=0,
        moves_played=2,
    )
    rng = random.Random(5)
    for _ in range(30):
        world = sample_world(state, PLAYER_1, rng)
        assert world.hands[0] == state.hands[0]  # own hand preserved
        assert len(world.hands[1]) == len(state.hands[1])
        assert len(world.boneyard) == len(state.boneyard)
        all_tiles = list(world.hands[0]) + list(world.hands[1]) + list(world.boneyard) + [world.center[0]]
        assert len(all_tiles) == NUM_TILES and set(all_tiles) == set(range(NUM_TILES))
        # Check hard deduction: opponent holds no tile with pip 6
        for tile_id in world.hands[1]:
            assert not ((HAS_PIP[6] >> tile_id) & 1), "Hard deduction violated!"
    ded = format_deductions(state, PLAYER_1)
    assert len(ded) == 1 and "certainly holds no 6" in ded[0]


def test_pimc_decision_returns_legal_move():
    game, state = _midgame_domino_state()
    legal = game.actions(state)
    stats = {"nodes": 0, "worlds": 0}
    move = pimc_decision(game, state, depth=3, evaluate=evaluate,
                         sample_world_fn=sample_world, worlds=5,
                         time_budget=1.0, stats=stats, rng=random.Random(1))
    assert move in legal
    assert stats["worlds"] == 5
    assert stats["nodes"] > 0


def main():
    tests = [
        test_nim_optimal_winning_move,
        test_nim_alphabeta_matches_minimax,
        test_nim_alphabeta_prunes_nodes,
        test_domino_alphabeta_matches_minimax,
        test_domino_takes_immediate_win,
        test_evaluate_stays_within_bounds,
        test_sample_world_conserves_tiles_and_respects_hard_deduction,
        test_pimc_decision_returns_legal_move,
    ]
    for fn in tests:
        fn()
        print(f"  PASS: {fn.__name__}")
    print(f"All {len(tests)} AI/minimax tests passed.")


if __name__ == "__main__":
    main()
