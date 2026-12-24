"""Command-line interface for Double-Six Dominoes."""

# ==============================================================================
# [EN] Module: ui/cli.py — Terminal text interface sharing the same protocol as GUI
# [AR] الملف: واجهة الطرفية النصية التي تشترك في نفس دوال التواصل مع الواجهة الرسومية
# ==============================================================================

from game.constants import (
    ACT_DRAW,
    ACT_PASS,
    ACT_PLAY,
    EMPTY,
    PLAYER_1,
    PLAYER_2,
    SIDE_CENTER,
    SIDE_LEFT,
    SIDE_RIGHT,
    TILES,
    hand_pips,
    tile_label,
)
from game.domino import open_ends

# [EN] Track which seats are controlled by humans so AI hands stay hidden during play.
# [AR] تحديد اللاعبين البشريين لإخفاء يد الخصم الذكي أثناء اللعب وكشفها عند النهاية
_HUMAN_SEATS = {PLAYER_1: True, PLAYER_2: True}


# [EN] Optional hook called by play_game to configure hidden/visible hand display.
# [AR] دالة اختيارية تحدد أي المقاعد يتحكم فيها إنسان وأيها ذكاء اصطناعي
def set_players(p1_human, p2_human):
    """Record which players are human so the CLI hides secret opponent tiles."""
    _HUMAN_SEATS[PLAYER_1] = p1_human
    _HUMAN_SEATS[PLAYER_2] = p2_human


# [EN] Render the played domino chain left-to-right with open pip values on both ends.
# [AR] تنسيق سلسلة الدومينو من اليسار لليمين مع إظهار قيمتي الطرفين المفتوحين
def format_chain(state):
    """Return a single-line string representing the current domino chain."""
    if state.center is None:
        return "(empty board)"

    parts = []
    # Left arm is stored outward from center, so reverse it for left-to-right display.
    for _, conn, far in reversed(state.left_arm):
        parts.append(f"[{far}|{conn}]")
    _, c_left, c_right = state.center
    parts.append(f"[{c_left}|{c_right}]")
    for _, conn, far in state.right_arm:
        parts.append(f"[{conn}|{far}]")
    return "─".join(parts)


# [EN] Format a single hand either face-up with tile labels or hidden as a tile count.
# [AR] عرض يد اللاعب مكشوفة بقيمها أو مخفية كعدد قطع فقط
def _format_hand(hand, show_tiles):
    """Return formatted tiles and pip count (or hidden count)."""
    if show_tiles:
        if not hand:
            return "(empty)"
        tiles_str = "  ".join(tile_label(t) for t in hand)
        return f"{tiles_str}   (pips: {hand_pips(hand)})"
    return f"{len(hand)} hidden tile(s)"


# [EN] Format the full board snapshot for terminal output.
# [AR] تجهيز النص الكامل للوحة وحالة اللاعبين وكومة السحب للطباعة في الطرفية
def format_board(state, reveal_all=False):
    """Return the board, hands (respecting hidden info), boneyard count, and open ends."""
    both_ai = not _HUMAN_SEATS[PLAYER_1] and not _HUMAN_SEATS[PLAYER_2]
    show_p1 = reveal_all or both_ai or (_HUMAN_SEATS[PLAYER_1] and state.player == PLAYER_1)
    show_p2 = reveal_all or both_ai or (_HUMAN_SEATS[PLAYER_2] and state.player == PLAYER_2)

    lines = [
        f"Boneyard: {len(state.boneyard)} tile(s)   |   Passes: {state.passes}",
        f"Player 1 ({len(state.hands[0])}): {_format_hand(state.hands[0], show_p1)}",
        f"Player 2 ({len(state.hands[1])}): {_format_hand(state.hands[1], show_p2)}",
        "",
        "Chain:",
        f"  {format_chain(state)}",
    ]
    ends = open_ends(state)
    if ends is not None:
        lines.append(f"Open ends: Left = {ends[0]}  |  Right = {ends[1]}")
    return "\n".join(lines)


# [EN] Display the current board state and turn indicator.
# [AR] طباعة الحالة الحالية للسلسلة والأيدي والدور الحالي
def show_state(state):
    """Print the current domino table and whose turn it is."""
    print()
    print(format_board(state))
    print(f"\nPlayer {state.player}'s turn.")


# [EN] Print one informational message or move summary line.
# [AR] طباعة رسالة توضيحية أو ملخص الحركة وإحصائيات الذكاء الاصطناعي
def show_message(text):
    """Print a message to the user."""
    print(text)


# [EN] Reveal both hands, final pip counts, round outcome, and points awarded.
# [AR] كشف جميع الأيدي وحساب النقاط النهائية وإعلان الفائز أو التعادل
def show_winner(state):
    """Print the final board with both hands revealed and announce the winner."""
    print()
    print(format_board(state, reveal_all=True))
    reason = "Game blocked!" if state.blocked else "Hand emptied!"
    p1_pips = hand_pips(state.hands[0])
    p2_pips = hand_pips(state.hands[1])
    print(f"\n{reason}  Final pips -> P1: {p1_pips} | P2: {p2_pips}")
    if state.winner == EMPTY:
        print("Round over: it's a draw! (0 points)")
    else:
        print(f"Round over: Player {state.winner} wins (+{state.points} points)!")


# [EN] Format one legal action tuple into a human-friendly menu label.
# [AR] تحويل الحركة القانونية إلى نص واضح في قائمة الاختيارات
def _format_action(action):
    """Return readable text describing a legal action."""
    tag = action[0]
    if tag == ACT_DRAW:
        return "Draw a tile from the boneyard"
    if tag == ACT_PASS:
        return "Pass turn (boneyard is empty)"
    _, tile_id, side = action
    side_name = {SIDE_CENTER: "Center (start)", SIDE_LEFT: "Left end (L)", SIDE_RIGHT: "Right end (R)"}[side]
    return f"Play {tile_label(tile_id)} on {side_name}"


# [EN] Parse shorthand input like '6|4 l', 'draw', 'pass', or a 1-based menu index.
# [AR] تحليل إدخال المستخدم سواء كان رقماً من القائمة أو اختصاراً مثل 6|4 l
def parse_action(text, legal_actions):
    """Parse a user string into a matching action from `legal_actions`, or None."""
    cleaned = text.strip().lower()
    if cleaned.isdigit():
        idx = int(cleaned) - 1
        if 0 <= idx < len(legal_actions):
            return legal_actions[idx]
        return None

    if cleaned in ("d", "draw"):
        return (ACT_DRAW,) if (ACT_DRAW,) in legal_actions else None
    if cleaned in ("p", "pass"):
        return (ACT_PASS,) if (ACT_PASS,) in legal_actions else None

    parts = cleaned.split()
    if len(parts) in (1, 2) and "|" in parts[0]:
        try:
            a_str, b_str = parts[0].split("|", 1)
            a, b = int(a_str), int(b_str)
        except ValueError:
            return None
        pair = (min(a, b), max(a, b))
        side_filter = parts[1].upper() if len(parts) == 2 else None
        matches = [
            act for act in legal_actions
            if act[0] == ACT_PLAY and TILES[act[1]] == pair and (side_filter is None or act[2] == side_filter)
        ]
        if len(matches) == 1:
            return matches[0]
    return None


# [EN] Print terminal input instructions and special commands.
# [AR] طباعة شرح طرق إدخال الحركة وأمر الخروج
def show_help():
    """Explain how to enter a move in CLI mode."""
    print("Type the option number (e.g. 1) from the legal moves list,")
    print("or shorthand: '6|4 l', '6|4 r', 'draw', 'pass'.")
    print("Type 'q' to quit.")


# [EN] Input validation loop prompting until a legal action is selected.
# [AR] حلقة التحقق من الإدخال التي تستمر حتى يدخل المستخدم حركة قانونية صحيحة
def get_move(state, legal_actions):
    """Display legal actions and ask Player `state.player` until a valid move is chosen."""
    print(f"\nLegal moves for Player {state.player}:")
    for idx, action in enumerate(legal_actions, start=1):
        print(f"  {idx}. {_format_action(action)}")

    while True:
        raw = input(f"Player {state.player}, choose move (1-{len(legal_actions)}, help/q): ").strip().lower()
        if raw == "q":
            raise SystemExit("Game ended.")
        if raw == "help":
            show_help()
            continue

        action = parse_action(raw, legal_actions)
        if action is None:
            print(f"Invalid move. Enter a number 1-{len(legal_actions)} or type 'help'.")
        else:
            return action


# [EN] Standalone demo allowing ui/cli.py to be previewed on its own.
# [AR] عرض تجريبي مستقل لاختبار الواجهة النصية وحدها دون تشغيل المشروع بالكامل
if __name__ == "__main__":
    from game.domino import Domino

    game = Domino(seed=7)
    demo = game.initial_state()
    set_players(True, False)
    show_state(demo)
    print("Chosen action:", get_move(demo, game.actions(demo)))
