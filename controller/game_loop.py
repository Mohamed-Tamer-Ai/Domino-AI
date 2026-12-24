"""Game loop: runs one full Domino round, talking to the user only through the UI."""

# ==============================================================================
# [EN] Module: controller/game_loop.py — Controller orchestrating a single round
# [AR] الملف: وحدة التحكم التي تدير جولة كاملة بين لاعبين وتتواصل عبر الواجهة فقط
# ==============================================================================

from game.constants import (
    ACT_DRAW,
    ACT_PASS,
    SIDE_CENTER,
    SIDE_LEFT,
    tile_label,
)
from players.human_player import HumanPlayer


# [EN] Custom exception raised by GUI "New Game" button to abort back to mode menu.
# [AR] استثناء مخصص ترفعه الواجهة عند طلب جولة جديدة للعودة فوراً للقائمة الرئيسية
class GameRestart(Exception):
    """Raised by a UI when the user asks for a new game in the middle of a round."""


# [EN] Format a readable move description plus AI search statistics if available.
# [AR] صياغة وصف مقروء للحركة مع إضافة إحصائيات بحث الذكاء الاصطناعي إن وجدت
def describe_move(player_number, action, player):
    """Return text describing `action` played by `player_number`, with optional AI stats."""
    tag = action[0]
    if tag == ACT_DRAW:
        text = f"Player {player_number} draws from the boneyard"
    elif tag == ACT_PASS:
        text = f"Player {player_number} passes"
    else:
        _, tile_id, side = action
        lbl = tile_label(tile_id)
        if side == SIDE_CENTER:
            text = f"Player {player_number} starts with {lbl}"
        elif side == SIDE_LEFT:
            text = f"Player {player_number} plays {lbl} on the left"
        else:
            text = f"Player {player_number} plays {lbl} on the right"

    stats = getattr(player, "last_stats", None)
    if stats is not None:
        if stats.get("forced"):
            text += "  (forced)"
        elif stats.get("random"):
            text += "  (random move)"
        else:
            text += (
                f"  |  Worlds: {stats.get('worlds', 0)}"
                f"  Nodes: {stats['nodes']:,}"
                f"  Time: {stats['time']:.2f}s"
            )
    return text


# [EN] Run one full round using only the 6 Game methods and the shared UI protocol.
# [AR] تشغيل جولة كاملة بالتعامل مع اللعبة عبر الدوال الست فقط ومع المستخدم عبر الواجهة فقط
def play_game(game, player1, player2, ui):
    """Play one Domino round and return the final State."""
    if hasattr(ui, "set_players"):
        ui.set_players(isinstance(player1, HumanPlayer), isinstance(player2, HumanPlayer))

    players = {1: player1, 2: player2}
    state = game.initial_state()
    ui.show_state(state)

    while not game.is_terminal(state):
        # Never assume turns alternate: drawing from the boneyard keeps the same player's turn.
        current = game.player(state)
        action = players[current].choose_action(game, state)
        state = game.result(state, action)

        ui.show_message(describe_move(current, action, players[current]))
        if game.is_terminal(state):
            break
        ui.show_state(state)

    ui.show_winner(state)
    return state
