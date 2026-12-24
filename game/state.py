"""Immutable game state for Double-Six Dominoes. Data only, no game logic."""

# ==============================================================================
# [EN] Module: game/state.py — Frozen immutable dataclass representing one round
# [AR] الملف: تمثيل حالة جولة الدومينو ككائن ثابت غير قابل للتعديل بدون أي منطق قواعد
# ==============================================================================

from dataclasses import dataclass


# [EN] Frozen dataclass ensures result() never mutates an earlier search-tree state.
# [AR] استخدام frozen=True يضمن عدم تعديل أي حالة سابقة داخل شجرة البحث التنافسي
@dataclass(frozen=True)
class State:
    """One snapshot of a Domino round. Never modified in place."""

    hands: tuple          # (hand_p1, hand_p2), each a sorted tuple of tile IDs (0..27)
    boneyard: tuple       # remaining face-down tile IDs; index 0 is the next tile drawn
    center: tuple         # None before the first play, else (tile_id, left_val, right_val)
    left_arm: tuple       # tuple of (tile_id, conn_val, far_val) extending left from center
    right_arm: tuple      # tuple of (tile_id, conn_val, far_val) extending right from center
    player: int           # 1 or 2, the player whose turn it is
    starter_tile: int     # tile ID that must be played first in the center
    passes: int           # consecutive passes (0, 1, or 2)
    drawn: tuple          # (drawn_p1, drawn_p2) counts of tiles drawn so far
    lack_events: tuple    # (events_p1, events_p2), each tuple of (left_end, right_end, drawn_before)
    noted_lack: bool      # whether current player's lack on current ends was already logged
    last_move: tuple      # None at the start, else (player_num, action)
    winner: int           # 0 = nobody yet or draw, 1 or 2 = the winner
    blocked: bool         # True if the round ended with two consecutive passes
    points: int           # round points scored by winner (0 if unfinished or draw)
    moves_played: int     # total actions applied so far
