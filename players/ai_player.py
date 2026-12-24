"""AI player using PIMC + Alpha-Beta Minimax (no peeking at opponent's hand)."""

# ==============================================================================
# [EN] Module: players/ai_player.py — AI agent combining PIMC, deduction & stats
# [AR] الملف: وكيل الذكاء الاصطناعي الذي يربط مستوى الصعوبة بالبحث ويسجل إحصائيات الأداء
# ==============================================================================

import random
import time

from ai.difficulty import DIFFICULTY_LEVELS
from ai.evaluation import evaluate, sample_world
from ai.minimax import minimax_decision, pimc_decision
from players.base_player import BasePlayer


# [EN] AI agent that never peeks at the opponent's true hand (always samples a world).
# [AR] وكيل ذكي لا يغش بالنظر ليد الخصم الحقيقية بل يولّد عوالم محتملة متوافقة مع ما ظهر
class AIPlayer(BasePlayer):
    """Represent an AI player using PIMC with depth-limited Alpha-Beta search."""

    def __init__(self, difficulty="medium", seed=None):
        """Initialize the AI player with a difficulty tier and optional RNG seed."""
        if difficulty not in DIFFICULTY_LEVELS:
            raise ValueError(f"Invalid difficulty level: {difficulty}")
        self.difficulty = difficulty
        self._rng = random.Random(seed)
        self.last_stats = None  # {"nodes", "worlds", "time", "random", "forced"}

    def choose_action(self, game, state):
        """Choose a legal action using the configured difficulty settings."""
        settings = DIFFICULTY_LEVELS[self.difficulty]
        start = time.perf_counter()
        legal = game.actions(state)

        # [EN] Single forced action (e.g. starter tile, forced draw, forced pass): skip search.
        # [AR] حركة وحيدة إجبارية مثل ضربة البداية أو السحب أو التمرير دون حاجة للبحث
        if len(legal) == 1:
            self.last_stats = {
                "nodes": 0,
                "worlds": 0,
                "time": time.perf_counter() - start,
                "random": False,
                "forced": True,
            }
            return legal[0]

        # [EN] Optional random branch used by Easy mode to simulate beginner mistakes.
        # [AR] مسار الحركة العشوائية في المستوى السهل لخلق فرص منافسة عادلة للمبتدئين
        if self._rng.random() < settings.get("random_chance", 0.0):
            action = self._rng.choice(legal)
            self.last_stats = {
                "nodes": 0,
                "worlds": 0,
                "time": time.perf_counter() - start,
                "random": True,
                "forced": False,
            }
            return action

        stats = {"nodes": 0, "worlds": 0}
        worlds = settings.get("worlds", 1)
        if worlds > 1:
            action = pimc_decision(
                game,
                state,
                settings["depth"],
                evaluate,
                sample_world,
                worlds=worlds,
                time_budget=settings.get("budget", 1.2),
                stats=stats,
                rng=self._rng,
            )
        else:
            # [EN] Even single-world search uses a sampled world so it never cheats.
            # [AR] حتى عند البحث في عالم واحد نستخدم عينة متوافقة حتى لا يطلع الوكيل على يد الخصم
            world = sample_world(state, game.player(state), self._rng)
            action = minimax_decision(
                game,
                world,
                settings["depth"],
                evaluate,
                stats=stats,
            )
            stats["worlds"] = 1

        self.last_stats = {
            "nodes": stats["nodes"],
            "worlds": stats.get("worlds", 0),
            "time": time.perf_counter() - start,
            "random": False,
            "forced": False,
        }
        return action
