"""Shared constants and tile lookup tables for Double-Six Dominoes.

Every other module imports these values instead of hard-coding numbers or strings.
"""

# ==============================================================================
# [EN] Module: game/constants.py — Double-Six tiles, bitmasks, actions & bonuses
# [AR] الملف: الثوابت المشتركة وجداول قطع الدومينو (28 قطعة) وأقنعة البت وأنواع الحركات
# ==============================================================================

# ---- core game dimensions ----
# [EN] Standard Double-Six domino set: pip values 0..6, 7 tiles per player (14 in boneyard).
# [AR] طقم الدومينو القياسي (دبل ستة): قيم النقاط من 0 إلى 6، وسبع قطع لكل لاعب والباقي في السحب
MAX_PIP = 6
HAND_SIZE = 7
EMPTY = 0
PLAYER_1, PLAYER_2 = 1, 2

# ---- tile lookup tables (tile id 0..27 <-> (a, b) with a <= b) ----
# [EN] Precomputed immutable tables mapping integer tile IDs to pip pairs and pip sums.
# [AR] جداول جاهزة ثابتة تربط رقم القطعة (0..27) بقيمتي نصفيها ومجموع نقاطها
TILES = tuple((a, b) for a in range(MAX_PIP + 1) for b in range(a, MAX_PIP + 1))
NUM_TILES = len(TILES)
TILE_INDEX = {tile: idx for idx, tile in enumerate(TILES)}
PIPS = tuple(a + b for a, b in TILES)

# [EN] Bitmask table: HAS_PIP[v] has bit i set iff tile i contains pip value v.
# [AR] أقنعة البت: كل قناع يحدد في لحظة جميع القطع التي تحتوي على رقم نقطة معين
def _build_has_pip():
    """Build a tuple of bitmasks mapping each pip value 0..MAX_PIP to matching tile IDs."""
    masks = [0] * (MAX_PIP + 1)
    for idx, (a, b) in enumerate(TILES):
        masks[a] |= 1 << idx
        masks[b] |= 1 << idx
    return tuple(masks)


HAS_PIP = _build_has_pip()
ALL_TILES_MASK = (1 << NUM_TILES) - 1

# ---- action tags and board sides ----
# [EN] Symbolic tags used in action tuples ("PLAY", tile_id, side), ("DRAW",), ("PASS",).
# [AR] ثوابت نصية لأنواع الحركات (لعب، سحب، تمرير) واتجاهات الإضافة على السلسلة
ACT_PLAY = "PLAY"
ACT_DRAW = "DRAW"
ACT_PASS = "PASS"

SIDE_CENTER = "C"
SIDE_LEFT = "L"
SIDE_RIGHT = "R"

# ---- terminal utility bonuses ----
# [EN] Extra margin added in utility() so going out is valued above winning a blocked round.
# [AR] مكافأة إضافية لحسم الجولة بتفريغ اليد مقارنة بالفوز عند إغلاق اللعب
GO_OUT_BONUS = 10
BLOCK_WIN_BONUS = 5


# [EN] Human-readable tile label, e.g. tile_id 27 -> '6|6'.
# [AR] تحويل رقم القطعة إلى نص مقروء مثل 6|6
def tile_label(tile_id):
    """Return a readable string like '6|4' for the given tile ID."""
    a, b = TILES[tile_id]
    return f"{a}|{b}"


# [EN] Total pip count across a collection of tile IDs.
# [AR] حساب مجموع النقاط الكلي لمجموعة من قطع الدومينو
def hand_pips(hand):
    """Return the total number of pips in `hand`."""
    return sum(PIPS[t] for t in hand)
