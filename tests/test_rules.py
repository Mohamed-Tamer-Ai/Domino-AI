"""Automated unit tests and 200-game stress test for Domino rules.

Run: python tests/test_rules.py
"""

# ==============================================================================
# [EN] Module: tests/test_rules.py — Rules unit tests + 200 random full simulations
# [AR] الملف: اختبارات قواعد لعبة الدومينو شاملةً محاكاة 200 جولة عشوائية كاملة
# ==============================================================================

import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game.constants import (
    ACT_DRAW,
    ACT_PASS,
    ACT_PLAY,
    BLOCK_WIN_BONUS,
    EMPTY,
    GO_OUT_BONUS,
    HAND_SIZE,
    HAS_PIP,
    NUM_TILES,
    PLAYER_1,
    PLAYER_2,
    SIDE_CENTER,
    SIDE_LEFT,
    SIDE_RIGHT,
    TILE_INDEX,
    TILES,
    hand_pips,
)
from game.domino import Domino, open_ends
from game.game_interface import Game
from game.state import State


def _check_conservation(state):
    """Verify every one of the 28 tiles appears exactly once across hands, boneyard & chain."""
    seen = list(state.hands[0]) + list(state.hands[1]) + list(state.boneyard)
    if state.center is not None:
        seen.append(state.center[0])
    seen.extend(rec[0] for rec in state.left_arm)
    seen.extend(rec[0] for rec in state.right_arm)
    assert len(seen) == NUM_TILES, f"Expected {NUM_TILES} tiles, saw {len(seen)}"
    assert set(seen) == set(range(NUM_TILES)), "Tile IDs are duplicated or missing"


def test_is_game_subclass():
    game = Domino(seed=1)
    assert isinstance(game, Game)


def test_constants_and_bitmasks():
    assert NUM_TILES == 28
    assert len(set(TILES)) == 28
    for idx, (a, b) in enumerate(TILES):
        assert 0 <= a <= b <= 6
        assert TILE_INDEX[(a, b)] == idx
        assert (HAS_PIP[a] >> idx) & 1
        assert (HAS_PIP[b] >> idx) & 1


def test_initial_deal_and_starter_double():
    game = Domino(seed=123)
    state = game.initial_state()
    assert len(state.hands[0]) == HAND_SIZE
    assert len(state.hands[1]) == HAND_SIZE
    assert len(state.boneyard) == NUM_TILES - 2 * HAND_SIZE
    assert state.center is None
    assert not game.is_terminal(state)
    assert game.utility(state, PLAYER_1) == 0
    _check_conservation(state)
    # Only one legal move: the forced starter tile at center
    actions = game.actions(state)
    assert actions == [(ACT_PLAY, state.starter_tile, SIDE_CENTER)]
    assert state.starter_tile in state.hands[state.player - 1]


def test_starter_highest_pip_when_no_double():
    # Give P1 (0,1)..(1,2) non-doubles and P2 (5,6) highest non-double; doubles go in boneyard
    non_doubles = [i for i, (a, b) in enumerate(TILES) if a != b]
    doubles = [i for i, (a, b) in enumerate(TILES) if a == b]
    p1 = non_doubles[:7]
    p2 = non_doubles[7:14]
    order = p1 + p2 + non_doubles[14:] + doubles
    game = Domino()
    state = game.deal_from_order(order)
    expected_starter = max(p1 + p2, key=lambda t: (TILES[t][0] + TILES[t][1], max(TILES[t])))
    assert state.starter_tile == expected_starter
    assert state.player == (PLAYER_1 if expected_starter in p1 else PLAYER_2)


def test_state_is_immutable_and_result_returns_new():
    game = Domino(seed=7)
    s0 = game.initial_state()
    hands_before = s0.hands
    moves_before = s0.moves_played
    action = game.actions(s0)[0]
    s1 = game.result(s0, action)
    assert s0.hands == hands_before
    assert s0.moves_played == moves_before
    assert s0.center is None
    assert s1.center is not None
    assert s1.moves_played == 1
    assert s1.player == 3 - s0.player
    _check_conservation(s1)


def test_illegal_action_raises_value_error():
    game = Domino(seed=4)
    state = game.initial_state()
    try:
        game.result(state, (ACT_PASS,))
        raise AssertionError("Expected ValueError for illegal PASS")
    except ValueError:
        pass
    try:
        game.result(state, (ACT_DRAW,))
        raise AssertionError("Expected ValueError for illegal DRAW")
    except ValueError:
        pass


def test_left_right_matching_and_no_duplicate_when_ends_equal():
    # Center is 6|6 -> ends are (6, 6); P2 holds 5|6 -> should only emit LEFT, not RIGHT
    t_66 = TILE_INDEX[(6, 6)]
    t_56 = TILE_INDEX[(5, 6)]
    t_01 = TILE_INDEX[(0, 1)]
    state = State(
        hands=((t_01,), (t_56,)),
        boneyard=(),
        center=(t_66, 6, 6),
        left_arm=(),
        right_arm=(),
        player=PLAYER_2,
        starter_tile=t_66,
        passes=0,
        drawn=(0, 0),
        lack_events=((), ()),
        noted_lack=False,
        last_move=(PLAYER_1, (ACT_PLAY, t_66, SIDE_CENTER)),
        winner=EMPTY,
        blocked=False,
        points=0,
        moves_played=1,
    )
    game = Domino()
    actions = game.actions(state)
    assert actions == [(ACT_PLAY, t_56, SIDE_LEFT)]
    nxt = game.result(state, actions[0])
    assert open_ends(nxt) == (5, 6)
    assert game.is_terminal(nxt)
    assert nxt.winner == PLAYER_2
    assert nxt.points == 1
    assert game.utility(nxt, PLAYER_2) == 1 + GO_OUT_BONUS
    assert game.utility(nxt, PLAYER_1) == -(1 + GO_OUT_BONUS)


def test_actions_sorted_heavy_first():
    t_06 = TILE_INDEX[(0, 6)]
    t_56 = TILE_INDEX[(5, 6)]
    t_26 = TILE_INDEX[(2, 6)]
    t_66 = TILE_INDEX[(6, 6)]
    state = State(
        hands=((t_06, t_56, t_26), (TILE_INDEX[(1, 1)],)),
        boneyard=(),
        center=(t_66, 6, 6),
        left_arm=(),
        right_arm=(),
        player=PLAYER_1,
        starter_tile=t_66,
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
    actions = game.actions(state)
    assert [a[1] for a in actions] == [t_56, t_26, t_06]


def test_draw_keeps_turn_and_logs_lack_once():
    t_66 = TILE_INDEX[(6, 6)]
    t_01 = TILE_INDEX[(0, 1)]
    t_02 = TILE_INDEX[(0, 2)]
    t_12 = TILE_INDEX[(1, 2)]
    t_34 = TILE_INDEX[(3, 4)]
    state = State(
        hands=((t_01,), (t_02,)),
        boneyard=(t_12, t_34),
        center=(t_66, 6, 6),
        left_arm=(),
        right_arm=(),
        player=PLAYER_1,
        starter_tile=t_66,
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
    assert game.actions(state) == [(ACT_DRAW,)]
    s1 = game.result(state, (ACT_DRAW,))
    assert s1.player == PLAYER_1  # keeps turn!
    assert s1.drawn == (1, 0)
    assert s1.lack_events == (((6, 6, 0),), ())
    assert s1.noted_lack is True
    assert game.actions(s1) == [(ACT_DRAW,)]
    s2 = game.result(s1, (ACT_DRAW,))
    assert s2.player == PLAYER_1
    assert s2.drawn == (2, 0)
    assert s2.lack_events == (((6, 6, 0),), ())  # not duplicated during same streak
    assert game.actions(s2) == [(ACT_PASS,)]


def test_double_pass_triggers_blocked_win_and_draw():
    t_66 = TILE_INDEX[(6, 6)]
    t_01 = TILE_INDEX[(0, 1)]
    t_23 = TILE_INDEX[(2, 3)]
    t_02 = TILE_INDEX[(0, 2)]
    t_11 = TILE_INDEX[(1, 1)]
    game = Domino()

    # Blocked win for P1 (1 pip vs 5 pips -> +4 points)
    s = State(
        hands=((t_01,), (t_23,)),
        boneyard=(),
        center=(t_66, 6, 6),
        left_arm=(),
        right_arm=(),
        player=PLAYER_1,
        starter_tile=t_66,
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
    s1 = game.result(s, (ACT_PASS,))
    assert not game.is_terminal(s1)
    assert s1.player == PLAYER_2
    assert s1.passes == 1
    s2 = game.result(s1, (ACT_PASS,))
    assert game.is_terminal(s2)
    assert s2.blocked is True
    assert s2.winner == PLAYER_1
    assert s2.points == 4
    assert game.utility(s2, PLAYER_1) == 4 + BLOCK_WIN_BONUS
    assert game.utility(s2, PLAYER_2) == -(4 + BLOCK_WIN_BONUS)

    # Blocked draw (2 pips vs 2 pips -> 0 points, winner = EMPTY)
    sd = State(
        hands=((t_02,), (t_11,)),
        boneyard=(),
        center=(t_66, 6, 6),
        left_arm=(),
        right_arm=(),
        player=PLAYER_1,
        starter_tile=t_66,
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
    end = game.result(game.result(sd, (ACT_PASS,)), (ACT_PASS,))
    assert game.is_terminal(end)
    assert end.blocked is True
    assert end.winner == EMPTY
    assert end.points == 0
    assert game.utility(end, PLAYER_1) == 0


def test_200_random_full_games():
    rng = random.Random(2026)
    game = Domino(seed=2026)
    for _ in range(200):
        state = game.initial_state()
        steps = 0
        while not game.is_terminal(state):
            _check_conservation(state)
            legal = game.actions(state)
            assert legal, "Non-terminal state must always have at least one legal action"
            action = rng.choice(legal)
            state = game.result(state, action)
            steps += 1
            assert steps < 200, "Game exceeded expected move bound"
        _check_conservation(state)
        if state.blocked:
            p1, p2 = hand_pips(state.hands[0]), hand_pips(state.hands[1])
            assert state.points == abs(p1 - p2)
            assert state.winner == (EMPTY if p1 == p2 else (PLAYER_1 if p1 < p2 else PLAYER_2))
        else:
            assert state.winner in (PLAYER_1, PLAYER_2)
            assert len(state.hands[state.winner - 1]) == 0
            assert state.points == hand_pips(state.hands[2 - state.winner])


def main():
    tests = [
        test_is_game_subclass,
        test_constants_and_bitmasks,
        test_initial_deal_and_starter_double,
        test_starter_highest_pip_when_no_double,
        test_state_is_immutable_and_result_returns_new,
        test_illegal_action_raises_value_error,
        test_left_right_matching_and_no_duplicate_when_ends_equal,
        test_actions_sorted_heavy_first,
        test_draw_keeps_turn_and_logs_lack_once,
        test_double_pass_triggers_blocked_win_and_draw,
        test_200_random_full_games,
    ]
    for fn in tests:
        fn()
        print(f"  PASS: {fn.__name__}")
    print(f"All {len(tests)} rules tests passed.")


if __name__ == "__main__":
    main()
