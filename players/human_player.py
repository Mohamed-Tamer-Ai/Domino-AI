"""Human player delegating move selection to the active UI (CLI or GUI)."""

# ==============================================================================
# [EN] Module: players/human_player.py — HumanPlayer forwarding to ui.get_move()
# [AR] الملف: كلاس اللاعب البشري الذي يحصل على حركته من الواجهة الرسومية أو النصية
# ==============================================================================

from players.base_player import BasePlayer


# [EN] Delegates input reading and validation completely to the injected UI object.
# [AR] يفوّض قراءة الحركة والتحقق منها للواجهة النشطة دون تكرار أي منطق
class HumanPlayer(BasePlayer):
    """A human player that asks the UI for a legal move."""

    def __init__(self, ui):
        """Store the UI module or object providing get_move(state, legal_actions)."""
        self.ui = ui

    def choose_action(self, game, state):
        """Ask the UI to return a legal action for `state`."""
        return self.ui.get_move(state, game.actions(state))
