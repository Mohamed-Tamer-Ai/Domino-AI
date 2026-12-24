"""Abstract base class for any Domino player (Human or AI)."""

# ==============================================================================
# [EN] Module: players/base_player.py — Shared BasePlayer interface
# [AR] الملف: الكلاس الأب المشترك لجميع أنواع اللاعبين (إنسان أو ذكاء اصطناعي)
# ==============================================================================


# [EN] Polymorphic player contract so play_game treats human and AI identically.
# [AR] واجهة موحدة تجعل حلقة اللعب تتعامل مع الإنسان والذكاء الاصطناعي بنفس الطريقة
class BasePlayer:
    """Common interface for every player: implements choose_action(game, state)."""

    def choose_action(self, game, state):
        """Return a legal action for `state`."""
        raise NotImplementedError("Subclasses must implement choose_action().")
