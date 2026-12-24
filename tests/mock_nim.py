"""A tiny mock game (Nim) that uses the same Game interface.

Lets ai/minimax.py be tested completely independently from Domino rules.
"""

# ==============================================================================
# [EN] Module: tests/mock_nim.py — Minimal mock Game (Nim) for isolated AI testing
# [AR] الملف: لعبة تجريبية بسيطة تطبق نفس عقد اللعبة لاختبار محرك البحث بمفرده
# ==============================================================================

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game.game_interface import Game


# [EN] Nim game: state = (stones_left, player_to_move); leave a multiple of 4 to win.
# [AR] لعبة نيم: يسحب اللاعب حجراً إلى ثلاثة أحجار والفائز من يسحب آخر حجر وترك مضاعفات الأربعة يضمن الفوز
class NimGame(Game):
    """One pile, take 1 to 3 stones, whoever takes the last stone wins."""

    def __init__(self, stones=10):
        """Store the starting number of stones."""
        self.stones = stones

    def initial_state(self):
        """Return the full pile, player 1 to move."""
        return (self.stones, 1)

    def player(self, state):
        """Return the player whose turn it is."""
        return state[1]

    def actions(self, state):
        """Return how many stones may be taken (1, 2 or 3, never more than what is left)."""
        return [n for n in (1, 2, 3) if n <= state[0]]

    def result(self, state, action):
        """Return the NEW state after taking `action` stones."""
        return (state[0] - action, 3 - state[1])

    def is_terminal(self, state):
        """Return True when the pile is empty."""
        return state[0] == 0

    def utility(self, state, player):
        """At the end the player to move has nothing to take: the other player won."""
        if not self.is_terminal(state):
            return 0
        return -1 if state[1] == player else 1


def nim_evaluate(game, state, player):
    """Heuristic for Nim at the depth limit: return 0."""
    return 0


if __name__ == "__main__":
    nim = NimGame()
    state = nim.initial_state()
    print("Start:", state, "actions:", nim.actions(state))
    print("After taking 2:", nim.result(state, 2))
