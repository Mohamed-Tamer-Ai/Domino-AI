"""Difficulty levels for the Domino AI player.

Each level configures:
- depth:         how many moves (plies) Alpha-Beta looks ahead per sampled world.
- random_chance: probability of playing a random legal move instead of searching.
- worlds:        number of hidden worlds sampled for PIMC search (1 = single sample).
- budget:        soft time limit (seconds) per decision once at least 3 worlds finish.

- easy:   depth 2, 50% random, 1 world  -> plays fast and makes mistakes for beginners
- medium: depth 4, deterministic, 6 worlds -> solid tactical play and fast response
- hard:   depth 10, deterministic, 32 worlds -> deep PIMC + Alpha-Beta + deduction

Measured average time per move (tests/benchmark.py): easy ~0.000s, medium ~0.006s, hard ~0.204s.
"""

# ==============================================================================
# [EN] Module: ai/difficulty.py — Calibrated depth, randomness & PIMC worlds per tier
# [AR] الملف: إعدادات عمق البحث والعشوائية وعدد العوالم المحتملة لكل مستوى صعوبة
# ==============================================================================

# [EN] Mapping from difficulty name -> {depth, random_chance, worlds, budget}.
# [AR] قاموس يحدد إعدادات كل مستوى صعوبة لتحقيق تدرج واضح في قوة الذكاء الاصطناعي
DIFFICULTY_LEVELS = {
    # [EN] Easy: shallow 2-ply lookahead with 50% random moves on a single sampled world.
    # [AR] المستوى السهل: بحث سطحي بخطوتين مع احتمال خطأ عشوائي مرتفع يناسب المبتدئين
    "easy": {"depth": 2, "random_chance": 0.5, "worlds": 1, "budget": 0.3},
    # [EN] Medium: 4-ply deterministic PIMC across up to 6 sampled worlds.
    # [AR] المستوى المتوسط: بحث حتمي لأربع خطوات عبر 6 عوالم محتملة
    "medium": {"depth": 4, "random_chance": 0.0, "worlds": 6, "budget": 0.6},
    # [EN] Hard: 10-ply deterministic PIMC across up to 32 sampled worlds with time budget.
    # [AR] المستوى الصعب: بحث عميق لعشر خطوات عبر 32 عالماً محتملاً مع ميزانية زمنية
    "hard": {"depth": 10, "random_chance": 0.0, "worlds": 32, "budget": 1.2},
}
