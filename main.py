"""Entry point: choose the mode and the difficulty, then play Dominoes.

    python main.py        asks whether to play in the terminal or in a window
    python main.py gui    window (menus are inside the window too)
    python main.py cli    terminal
"""

# ==============================================================================
# [EN] Module: main.py — Application entry point, menus, and replay session loop
# [AR] الملف: نقطة تشغيل اللعبة المسؤولة عن اختيار الواجهة والنمط والصعوبة وإعادة اللعب
# ==============================================================================

import sys

from ai.difficulty import DIFFICULTY_LEVELS
from controller.game_loop import GameRestart, play_game
from game.domino import Domino
from players.ai_player import AIPlayer
from players.human_player import HumanPlayer
import ui.cli as cli

# [EN] Supported game modes shared by both GUI button screens and CLI menus.
# [AR] أنماط اللعب الثلاثة المتاحة في كل من الواجهة الرسومية والطرفية
MODES = {
    "1": "Human vs Human",
    "2": "Human vs AI",
    "3": "AI vs AI",
}


# [EN] Terminal helper: loops until the user enters one of the valid keys in `options`.
# [AR] دالة مساعدة للطرفية تعيد السؤال حتى يدخل المستخدم اختياراً صحيحاً من الخيارات
def ask_choice(prompt, options):
    """Terminal: ask until the user types one of the options, then return it."""
    while True:
        text = input(prompt).strip().lower()
        if text in options:
            return text
        print(f"Please choose one of: {', '.join(options)}")


# [EN] Unified menu selector: uses GUI button screen if present, otherwise CLI text menu.
# [AR] دالة موحدة لعرض القوائم تستخدم أزرار النافذة إن وجدت وإلا تطبع القائمة في الطرفية
def ask_menu(ui, title, options):
    """Ask a question and return the chosen key. options: {key: label}."""
    if hasattr(ui, "ask_choice"):
        return ui.ask_choice(title, options)
    print(f"\n{title}")
    for key, label in options.items():
        print(f"  {key}. {label}")
    return ask_choice("> ", options)


# [EN] Prompt user for play mode ('1', '2', or '3').
# [AR] سؤال المستخدم لاختيار نمط اللعب المطلوب وإرجاع رقمه
def choose_mode(ui):
    """Ask which mode to play and return its key ('1', '2', or '3')."""
    return ask_menu(ui, "Choose a mode", MODES)


# [EN] Dynamically construct numbered difficulty menu from DIFFICULTY_LEVELS keys.
# [AR] بناء قائمة مستويات الصعوبة تلقائياً من القاموس وإرجاع اسم المستوى المختار
def choose_difficulty(ui, label):
    """Ask for a difficulty level and return its name (e.g. 'easy')."""
    levels = {str(i + 1): name for i, name in enumerate(DIFFICULTY_LEVELS)}
    options = {key: name.capitalize() for key, name in levels.items()}
    return levels[ask_menu(ui, f"Difficulty for {label}", options)]


# [EN] Select CLI or GUI from sys.argv[1] or interactive prompt; lazy-import tkinter GUI.
# [AR] اختيار الواجهة النصية أو الرسومية مع تأخير استيراد الواجهة الرسومية عند الحاجة فقط
def choose_ui():
    """Return the UI object: the terminal module (cli) or a window (GUI)."""
    choice = sys.argv[1].lower() if len(sys.argv) > 1 else ""
    if choice not in ("gui", "cli"):
        print("\nChoose an interface:")
        print("  1. Terminal")
        print("  2. Window (GUI)")
        choice = "cli" if ask_choice("Interface: ", ("1", "2")) == "1" else "gui"
    if choice == "cli":
        return cli
    # [EN] Lazy import allows CLI mode to run even on machines without tkinter.
    # [AR] استيراد عند الطلب فقط حتى يعمل الوضع النصي دون الحاجة لوجود مكتبة الواجهة الرسومية
    from ui.gui import GUI
    return GUI()


# [EN] Factory creating the (player1, player2) pair corresponding to the chosen mode.
# [AR] دالة مصنع تنشئ كائني اللاعب الأول والثاني بناءً على نمط اللعب المختار
def build_players(mode, ui):
    """Return (player1, player2) for the chosen mode."""
    if mode == "1":
        return HumanPlayer(ui), HumanPlayer(ui)

    if mode == "2":
        level = choose_difficulty(ui, "the AI")
        return HumanPlayer(ui), AIPlayer(level)

    return AIPlayer(choose_difficulty(ui, "Player 1")), AIPlayer(choose_difficulty(ui, "Player 2"))


# [EN] Post-round replay check: wait on result card in GUI, or ask y/n in CLI.
# [AR] بعد انتهاء الجولة: انتظار ضغط لعبة جديدة في النافذة أو سؤال المستخدم في الطرفية
def wants_another_game(ui):
    """After a round: True to play again. In the window the result stays until New Game."""
    if hasattr(ui, "wait_for_new_game"):
        ui.wait_for_new_game()
        return True
    return ask_choice("\nPlay again? (y/n): ", ("y", "n")) == "y"


# [EN] Main loop: creates game & UI, catches GameRestart to return to menu, closes cleanly.
# [AR] الحلقة الرئيسية للبرنامج: تنشئ اللعبة والواجهة وتتعامل مع إعادة اللعب والإغلاق الآمن
def main():
    """Run Domino rounds until the user chooses to quit."""
    print("=== Dominoes AI ===")
    game = Domino()
    ui = choose_ui()
    try:
        while True:
            player1, player2 = build_players(choose_mode(ui), ui)
            try:
                play_game(game, player1, player2, ui)
            except GameRestart:
                continue
            if not wants_another_game(ui):
                break
    finally:
        if hasattr(ui, "close"):
            ui.close()


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nGame ended.")
