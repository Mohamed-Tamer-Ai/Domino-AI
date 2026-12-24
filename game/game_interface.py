"""Abstract contract for a two-player game (see CONTRACT.md).

Both the AI (ai/minimax.py) and the game loop (controller/game_loop.py) talk to
the game ONLY through these 6 methods, so they work on Domino and on the mock
game Nim without changing a line.
"""

# ==============================================================================
# [EN] Module: game/game_interface.py — Abstract Game contract (6 methods)
# [AR] الملف: الواجهة المجردة التي تحدد الدوال الست الأساسية لأي لعبة تنافسية
# ==============================================================================

from abc import ABC, abstractmethod


# [EN] Every concrete game (Domino, NimGame) implements these exact 6 methods.
# [AR] أي لعبة في المشروع يجب أن ترث هذا الصنف وتطبق الدوال الست التالية بالضبط
class Game(ABC):
    """The 6 methods every game in this project must provide."""

    # [EN] Create and return the initial state of a new round.
    # [AR] إنشاء وإرجاع حالة البداية لجولة جديدة
    @abstractmethod
    def initial_state(self):
        """Return the starting State."""

    # [EN] Return the active player ID (1 or 2) in the given state.
    # [AR] إرجاع رقم اللاعب صاحب الدور الحالي (1 أو 2)
    @abstractmethod
    def player(self, state):
        """Return the player (1 or 2) whose turn it is in `state`."""

    # [EN] Return a list of all legal actions for the active player.
    # [AR] إرجاع قائمة بجميع الحركات القانونية المتاحة للاعب الحالي
    @abstractmethod
    def actions(self, state):
        """Return a list of legal actions in `state`."""

    # [EN] Apply an action and return a brand-new immutable State.
    # [AR] تطبيق الحركة وإرجاع حالة جديدة تماماً دون تعديل الحالة السابقة
    @abstractmethod
    def result(self, state, action):
        """Return the NEW State produced by playing `action` in `state`.

        Must not modify `state`. Must raise ValueError for an illegal action.
        """

    # [EN] Return True if the round has reached a winning, losing, or drawn end state.
    # [AR] التحقق مما إذا كانت الجولة قد انتهت بفوز أو تعادل أو إغلاق
    @abstractmethod
    def is_terminal(self, state):
        """Return True if the game is over in `state`."""

    # [EN] Return the signed outcome score from `player`'s point of view.
    # [AR] إرجاع قيمة المنفعة النهائية من منظور اللاعب المحدد
    @abstractmethod
    def utility(self, state, player):
        """Return the final value of `state` from the point of view of `player`."""
