"""Graphical interface for Double-Six Dominoes (tkinter, zero external dependencies).

Offers the same methods as ui/cli.py (show_state, show_message, show_winner, get_move),
so HumanPlayer and play_game work unchanged. Contains no game rules: it only draws the
State it receives and returns the action chosen by the user.
"""

# ==============================================================================
# [EN] Module: ui/gui.py — Green-felt Tkinter dominoes table with clickable tiles
# [AR] الملف: واجهة الطاولة الخضراء باستخدام tkinter مع رسم القطع والنقاط دون منطق قواعد بداخلها
# ==============================================================================

import time
import tkinter as tk

from controller.game_loop import GameRestart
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
)
from game.domino import open_ends

# ---- layout (pixels) ----
# [EN] Window dimensions, tile sizes, chain center coordinates, and AI pacing delay.
# [AR] أبعاد النافذة ومقاسات قطع الدومينو ومركز السلسلة وزمن التوقف بين حركات الذكاء الاصطناعي
WIDTH, HEIGHT = 820, 680
BOARD_XMIN, BOARD_XMAX = 48, WIDTH - 48
CHAIN_CX, CHAIN_CY = WIDTH // 2, 286
ROW_H = 68

TL, TS = 56, 28        # board tile: long side, short side
HL, HS = 82, 42        # player hand tile (vertical): height, width
BL, BS = 56, 28        # opponent hand tile back (vertical)

AI_DELAY = 0.35        # pause after each redraw so AI vs AI games can be followed

# ---- colors (classic green felt & wood table) ----
# [EN] Classic dominoes palette: walnut frame, emerald felt, ivory tiles, gold accents.
# [AR] ألوان طاولة الدومينو الكلاسيكية: إطار خشبي، بساط أخضر، قطع عاجية، وتحديد ذهبي
WOOD_OUTER = "#5c3a22"
WOOD_DARK = "#3c2414"
WOOD_TRIM = "#7a5434"
FELT_BG = "#145739"
FELT_DARK = "#0f3f29"
FELT_RAIL = "#247652"
PANEL = "#123225"

IVORY = "#f9f5e8"
IVORY_BORDER = "#b0a692"
IVORY_DIM = "#8f9d95"
DIVIDER = "#7d705c"
INK = "#1c1c22"
GOLD = "#ecbe54"
GOOD = "#82e696"
BAD = "#ff8c7d"
TXT = "#f0f4f0"
DIM = "#a8c7b6"

BACK_OUTER = "#14223e"
BACK_INNER = "#2e4e80"
BACK_LINE = "#4c72b0"

BTN_IDLE = "#214b39"
BTN_HOVER = "#2d644c"
BTN_BORDER = "#5a9a7a"

# [EN] Standard pip dot positions on a normalized 3x3 grid inside each half of a tile.
# [AR] مواقع النقاط داخل كل نصف من قطعة الدومينو على شبكة 3×3
PIP_CELLS = {
    0: (),
    1: ((1, 1),),
    2: ((0, 0), (2, 2)),
    3: ((0, 0), (1, 1), (2, 2)),
    4: ((0, 0), (2, 0), (0, 2), (2, 2)),
    5: ((0, 0), (2, 0), (1, 1), (0, 2), (2, 2)),
    6: ((0, 0), (0, 1), (0, 2), (2, 0), (2, 1), (2, 2)),
}


# [EN] Snake-wrapping layout helper computing screen rectangles for one arm of the chain.
# [AR] دالة حساب مواقع القطع في أحد ذراعي السلسلة مع التفاف تلقائي للسطر عند بلوغ حافة الطاولة
def _layout_arm(arm, start_x, direction, row_step, ghost_dbl=False):
    """Return list of `(rec_or_None, (x1, y1, x2, y2), direction)` for an arm + ghost slot."""
    out = []
    x = start_x
    d = direction
    row = 0
    for rec in list(arm) + [None]:
        if rec is None:
            is_dbl = ghost_dbl
        else:
            is_dbl = rec[1] == rec[2]
        w = TS if is_dbl else TL
        h = TL if is_dbl else TS
        if d == 1 and x + w > BOARD_XMAX:
            row += row_step
            d = -1
        elif d == -1 and x - w < BOARD_XMIN:
            row += row_step
            d = 1
        x1 = x if d == 1 else x - w
        x2 = x1 + w
        x = x2 if d == 1 else x1
        cy = CHAIN_CY + row * ROW_H
        y1 = cy - h // 2
        y2 = y1 + h
        out.append((rec, (x1, y1, x2, y2), d))
    return out


# [EN] Tkinter window class implementing the exact UI protocol plus integrated menu screens.
# [AR] صنف النافذة الرسومية الذي يطبق بروتوكول الواجهة كاملاً مع شاشات القوائم والنتيجة
class GUI:
    """A tkinter dominoes window that draws the State and waits for player clicks."""

    def __init__(self):
        """Create the window, bind mouse handlers, and draw the static table frame."""
        self.root = tk.Tk()
        self.root.title("Dominoes AI")
        self.root.resizable(False, False)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        self.canvas = tk.Canvas(self.root, width=WIDTH, height=HEIGHT, highlightthickness=0)
        self.canvas.pack()
        self.canvas.bind("<Motion>", self._on_motion)
        self.canvas.bind("<Leave>", lambda event: self._set_hover(None))
        self.canvas.bind("<Button-1>", self._on_click)

        # [EN] View-only state fields (no game rules live inside GUI).
        # [AR] متغيرات العرض والتفاعل فقط دون أي منطق لقواعد اللعبة
        self.state = None
        self.human_seats = {PLAYER_1: True, PLAYER_2: True}
        self.legal_actions = []
        self.selected_tile = None
        self.hover_tile = None
        self.hover_btn = None
        self.message = ""
        self.winner_banner = None     # (title, subtitle, color) when round ends
        self.chosen = tk.StringVar(value="")
        self.closed = False
        self.new_game_requested = False
        self.screen = "game"          # "game" or "menu"
        self.menu_boxes = {}          # key -> (x1, y1, x2, y2)
        self.hand_boxes = {}          # tile_id -> (x1, y1, x2, y2)
        self.ghost_boxes = {}         # side ('L'/'R') -> (x1, y1, x2, y2)
        self.boneyard_box = (660, 444, 766, 530)
        self.pass_box = (650, 466, 774, 514)
        self.buttons = {
            "new": (244, 608, 404, 650),
            "quit": (416, 608, 576, 650),
        }
        self._draw_game()

    # ---- optional player-seat hook ----

    def set_players(self, p1_human, p2_human):
        """Record which seats are human so hidden opponent tiles render face-down."""
        self.human_seats = {PLAYER_1: p1_human, PLAYER_2: p2_human}

    # ---- shared UI protocol (same names as ui/cli.py) ----

    def show_state(self, state):
        """Redraw the domino table for `state` and pause briefly for readability."""
        self._check_open()
        self.state = state
        self.screen = "game"
        self.winner_banner = None
        self._draw_game()
        self.root.update()
        time.sleep(AI_DELAY)
        self._check_open()

    def show_message(self, text):
        """Update the bottom status line and redraw."""
        self._check_open()
        self.message = text
        if self.screen == "game":
            self._draw_game()
            self.root.update()

    def show_winner(self, state):
        """Reveal both hands and display the round result banner."""
        self._check_open()
        self.state = state
        self.screen = "game"
        reason = "Game blocked!" if state.blocked else "Hand emptied!"
        p1_pips = hand_pips(state.hands[0])
        p2_pips = hand_pips(state.hands[1])
        if state.winner == EMPTY:
            title, color = "It's a Draw!", GOLD
            sub = f"{reason}  P1: {p1_pips} pips  |  P2: {p2_pips} pips  (0 pts)"
        else:
            title = f"Player {state.winner} Wins!"
            color = GOOD if state.winner == PLAYER_1 else GOLD
            sub = f"{reason}  +{state.points} pts  (P1: {p1_pips}  |  P2: {p2_pips})"
        self.winner_banner = (title, sub, color)
        self.message = "Tap New Game to play again"
        self._draw_game()
        self.root.update()

    def get_move(self, state, legal_actions):
        """Wait until the user clicks a legal tile, end slot, boneyard, or pass button."""
        self._check_open()
        self.state = state
        self.screen = "game"
        # [EN] Flush queued clicks before enabling controls so clicks during AI turns are ignored.
        # [AR] تجاهل أي نقرات قديمة حدثت أثناء تفكير الذكاء الاصطناعي قبل تفعيل الأدوات
        self.root.update()
        self._check_open()

        self.legal_actions = list(legal_actions)
        self.selected_tile = None
        self.hover_tile = None
        if legal_actions == [(ACT_DRAW,)]:
            self.message = f"Player {state.player}: click the Boneyard to draw"
        elif legal_actions == [(ACT_PASS,)]:
            self.message = f"Player {state.player}: click PASS TURN (boneyard empty)"
        else:
            self.message = f"Player {state.player}: click a highlighted tile to play"

        self._draw_game()
        self.chosen.set("")
        try:
            self.root.wait_variable(self.chosen)
        except tk.TclError:
            raise SystemExit("Game ended.")

        result_text = self.chosen.get()
        self.legal_actions = []
        self.selected_tile = None
        self.hover_tile = None
        self._check_open()

        if result_text == "draw":
            return (ACT_DRAW,)
        if result_text == "pass":
            return (ACT_PASS,)
        _, tile_str, side = result_text.split(":")
        return (ACT_PLAY, int(tile_str), side)

    # ---- extra menu helpers used by main.py via hasattr ----

    def ask_choice(self, title, options):
        """Display a centered menu card with large buttons and return the chosen key."""
        self._check_open()
        self.screen = "menu"
        self._draw_menu(title, options)
        self.chosen.set("")
        try:
            self.root.wait_variable(self.chosen)
        except tk.TclError:
            raise SystemExit("Game ended.")
        self.menu_boxes = {}
        self._check_open()
        return self.chosen.get()[len("menu:"):]

    def wait_for_new_game(self):
        """Keep the winner card visible until the user taps New Game or Quit."""
        if self.closed:
            raise SystemExit("Game ended.")
        if not self.new_game_requested:
            self.chosen.set("")
            try:
                self.root.wait_variable(self.chosen)
            except tk.TclError:
                raise SystemExit("Game ended.")
        if self.closed:
            raise SystemExit("Game ended.")
        self.new_game_requested = False
        self.state = None
        self.winner_banner = None
        self.message = ""

    def close(self):
        """Destroy the tkinter window cleanly on exit."""
        if not self.closed:
            self.closed = True
            self.root.destroy()

    # ---- event handlers ----

    def _on_close(self):
        """Close button or Quit: unblock wait_variable and destroy root."""
        if not self.closed:
            self.closed = True
            self.chosen.set("closed")
            self.root.destroy()

    def _on_new_game(self):
        """New Game button: request restart back to the mode menu."""
        self.new_game_requested = True
        self.chosen.set("new game")

    def _check_open(self):
        """Convert close/restart flags into SystemExit or GameRestart."""
        if self.closed:
            raise SystemExit("Game ended.")
        if self.new_game_requested:
            self.new_game_requested = False
            self.legal_actions = []
            self.selected_tile = None
            self.state = None
            self.winner_banner = None
            self.message = ""
            raise GameRestart()

    def _in_box(self, x, y, box):
        """Return True if point (x, y) lies inside rectangle (x1, y1, x2, y2)."""
        x1, y1, x2, y2 = box
        return x1 <= x <= x2 and y1 <= y <= y2

    def _set_hover(self, tile_id):
        """Update hovered hand tile and redraw if changed."""
        if tile_id != self.hover_tile:
            self.hover_tile = tile_id
            if self.screen == "game":
                self._draw_game()

    def _on_motion(self, event):
        """Highlight playable hand tiles or buttons on mouse hover."""
        if self.screen == "menu":
            found = None
            for key, box in self.menu_boxes.items():
                if self._in_box(event.x, event.y, box):
                    found = f"menu:{key}"
                    break
            if found != self.hover_btn:
                self.hover_btn = found
                self.canvas.configure(cursor="hand2" if found else "")
            return

        hovered_tile = None
        if self.legal_actions and self.legal_actions[0][0] == ACT_PLAY:
            playable = {act[1] for act in self.legal_actions}
            for tile_id, box in reversed(list(self.hand_boxes.items())):
                if self._in_box(event.x, event.y, box) and tile_id in playable:
                    hovered_tile = tile_id
                    break
        self._set_hover(hovered_tile)

        hand_cursor = hovered_tile is not None
        if not hand_cursor:
            for box in self.buttons.values():
                if self._in_box(event.x, event.y, box):
                    hand_cursor = True
                    break
        if not hand_cursor and self.selected_tile is not None:
            for box in self.ghost_boxes.values():
                if self._in_box(event.x, event.y, box):
                    hand_cursor = True
                    break
        if not hand_cursor and self.legal_actions == [(ACT_DRAW,)] and self._in_box(event.x, event.y, self.boneyard_box):
            hand_cursor = True
        if not hand_cursor and self.legal_actions == [(ACT_PASS,)] and self._in_box(event.x, event.y, self.pass_box):
            hand_cursor = True
        self.canvas.configure(cursor="hand2" if hand_cursor else "")

    def _on_click(self, event):
        """Handle clicks on menu options, footer buttons, tiles, ghosts, boneyard, or pass."""
        if self.screen == "menu":
            for key, box in self.menu_boxes.items():
                if self._in_box(event.x, event.y, box):
                    self.chosen.set(f"menu:{key}")
                    return
            return

        if self._in_box(event.x, event.y, self.buttons["new"]):
            self._on_new_game()
            return
        if self._in_box(event.x, event.y, self.buttons["quit"]):
            self._on_close()
            return

        if not self.legal_actions:
            return

        # Forced draw click on boneyard
        if self.legal_actions == [(ACT_DRAW,)]:
            if self._in_box(event.x, event.y, self.boneyard_box):
                self.chosen.set("draw")
            return

        # Forced pass click on pass button
        if self.legal_actions == [(ACT_PASS,)]:
            if self._in_box(event.x, event.y, self.pass_box):
                self.chosen.set("pass")
            return

        # If a tile fitting both ends is selected, check ghost end slots first.
        if self.selected_tile is not None:
            for side, box in self.ghost_boxes.items():
                pad_box = (box[0] - 10, box[1] - 10, box[2] + 10, box[3] + 10)
                if self._in_box(event.x, event.y, pad_box):
                    self.chosen.set(f"play:{self.selected_tile}:{side}")
                    return

        # Check clicks on player hand tiles.
        for tile_id, box in reversed(list(self.hand_boxes.items())):
            if self._in_box(event.x, event.y, box):
                sides = [act[2] for act in self.legal_actions if act[0] == ACT_PLAY and act[1] == tile_id]
                if not sides:
                    self.selected_tile = None
                    self.message = "That tile does not match either open end."
                    self._draw_game()
                    return
                if len(sides) == 1:
                    self.chosen.set(f"play:{tile_id}:{sides[0]}")
                    return
                # Fits both left and right ends: let user click the glowing slot.
                self.selected_tile = tile_id
                self.message = "Fits both ends — click the glowing LEFT or RIGHT slot!"
                self._draw_game()
                return

        if self.selected_tile is not None:
            self.selected_tile = None
            self._draw_game()

    # ---- drawing helpers ----

    def _round_rect(self, x1, y1, x2, y2, r=12, **kwargs):
        """Draw a smooth rounded rectangle on the canvas."""
        pts = [
            x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
            x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
            x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
        ]
        return self.canvas.create_polygon(pts, smooth=True, **kwargs)

    def _draw_table_bg(self):
        """Draw wooden border and green felt playfield."""
        c = self.canvas
        c.delete("all")
        c.create_rectangle(0, 0, WIDTH, HEIGHT, fill=WOOD_OUTER, outline=WOOD_DARK, width=6)
        c.create_rectangle(10, 10, WIDTH - 10, HEIGHT - 10, fill=FELT_BG, outline=WOOD_TRIM, width=3)
        self._round_rect(28, 146, WIDTH - 28, 424, r=24, fill=FELT_DARK, outline=FELT_RAIL, width=2)

    def _draw_tile_face(self, box, v1, v2, vertical=False, dim=False, glow=None):
        """Draw an ivory domino tile with crisp black pips and gold center pin."""
        c = self.canvas
        x1, y1, x2, y2 = box
        # Drop shadow
        self._round_rect(x1 + 3, y1 + 4, x2 + 3, y2 + 4, r=7, fill="#082418", outline="")
        if glow:
            self._round_rect(x1 - 4, y1 - 4, x2 + 4, y2 + 4, r=10, fill="", outline=glow, width=3)
        face = IVORY_DIM if dim else IVORY
        self._round_rect(x1, y1, x2, y2, r=7, fill=face, outline=IVORY_BORDER, width=2)

        w, h = x2 - x1, y2 - y1
        if vertical:
            mid_y = y1 + h / 2
            c.create_line(x1 + 5, mid_y, x2 - 5, mid_y, fill=DIVIDER, width=2)
            pip_r = max(2, int(w * 0.088))
            for half, val in ((0, v1), (1, v2)):
                hy = y1 + half * (h / 2)
                for px_i, py_i in PIP_CELLS[val]:
                    px = x1 + w * (0.24 + 0.26 * px_i)
                    py = hy + (h / 2) * (0.24 + 0.26 * py_i)
                    c.create_oval(px - pip_r, py - pip_r, px + pip_r, py + pip_r, fill=INK, outline="")
            c.create_oval(x1 + w / 2 - 2, mid_y - 2, x1 + w / 2 + 2, mid_y + 2, fill=GOLD, outline="")
        else:
            mid_x = x1 + w / 2
            c.create_line(mid_x, y1 + 5, mid_x, y2 - 5, fill=DIVIDER, width=2)
            pip_r = max(2, int(h * 0.088))
            for half, val in ((0, v1), (1, v2)):
                hx = x1 + half * (w / 2)
                for px_i, py_i in PIP_CELLS[val]:
                    px = hx + (w / 2) * (0.24 + 0.26 * px_i)
                    py = y1 + h * (0.24 + 0.26 * py_i)
                    c.create_oval(px - pip_r, py - pip_r, px + pip_r, py + pip_r, fill=INK, outline="")
            c.create_oval(mid_x - 2, y1 + h / 2 - 2, mid_x + 2, y1 + h / 2 + 2, fill=GOLD, outline="")

    def _draw_tile_back(self, box):
        """Draw the navy-and-gold back of a face-down domino tile."""
        x1, y1, x2, y2 = box
        self._round_rect(x1 + 2, y1 + 3, x2 + 2, y2 + 3, r=6, fill="#082418", outline="")
        self._round_rect(x1, y1, x2, y2, r=6, fill=BACK_OUTER, outline=BACK_LINE, width=1)
        self._round_rect(x1 + 4, y1 + 4, x2 - 4, y2 - 4, r=4, fill=BACK_INNER, outline=BACK_LINE, width=1)
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        self.canvas.create_polygon(cx, cy - 5, cx + 5, cy, cx, cy + 5, cx - 5, cy, fill=GOLD, outline="")

    def _visible_seats(self):
        """Return `(bottom_player, top_player, show_top_face_up)` based on mode."""
        state = self.state
        p1_h, p2_h = self.human_seats[PLAYER_1], self.human_seats[PLAYER_2]
        if p1_h and not p2_h:
            bottom, top = PLAYER_1, PLAYER_2
        elif p2_h and not p1_h:
            bottom, top = PLAYER_2, PLAYER_1
        elif p1_h and p2_h:
            bottom = state.player if state else PLAYER_1
            top = (PLAYER_1 + PLAYER_2) - bottom
        else:
            bottom, top = PLAYER_1, PLAYER_2
        both_ai = not p1_h and not p2_h
        reveal_top = both_ai or (state is not None and (state.winner != EMPTY or state.blocked))
        return bottom, top, reveal_top

    def _draw_header(self, bottom_p, top_p):
        """Draw title, active turn badge, and boneyard count."""
        c = self.canvas
        c.create_text(36, 36, text="DOMINOES AI", anchor="w", fill=TXT, font=("Segoe UI", 18, "bold"))
        if self.state is None:
            return
        turn_color = GOOD if self.state.player == bottom_p else GOLD
        self._round_rect(WIDTH // 2 - 96, 18, WIDTH // 2 + 96, 54, r=14, fill=PANEL, outline=turn_color, width=2)
        c.create_text(
            WIDTH // 2, 36,
            text=f"Player {self.state.player}'s Turn",
            fill=turn_color, font=("Segoe UI", 12, "bold"),
        )
        ends = open_ends(self.state)
        end_txt = f"Ends: {ends[0]}  |  {ends[1]}" if ends else "Opening move"
        c.create_text(WIDTH - 36, 36, text=end_txt, anchor="e", fill=GOLD, font=("Segoe UI", 11, "bold"))

    def _draw_top_hand(self, top_p, reveal):
        """Draw the opponent/top player's hand at the top of the table."""
        hand = self.state.hands[top_p - 1]
        n = len(hand)
        step = min(BS + 8, 560 / max(1, n))
        total_w = (n - 1) * step + BS if n else 0
        x0 = (WIDTH - total_w) / 2
        for i, tile_id in enumerate(hand):
            box = (x0 + i * step, 68, x0 + i * step + BS, 68 + BL)
            if reveal:
                a, b = TILES[tile_id]
                self._draw_tile_face(box, a, b, vertical=True)
            else:
                self._draw_tile_back(box)
        p_label = f"Player {top_p}  ({n} tile{'s' if n != 1 else ''})"
        if reveal:
            p_label += f"  •  {hand_pips(hand)} pips"
        self.canvas.create_text(WIDTH // 2, 134, text=p_label, fill=DIM, font=("Segoe UI", 10, "bold"))

    def _draw_chain(self):
        """Draw the domino chain in the center felt area plus optional ghost drop slots."""
        self.ghost_boxes = {}
        state = self.state
        if state.center is None:
            self.canvas.create_text(
                CHAIN_CX, CHAIN_CY,
                text="Click the starting tile to open the round",
                fill=DIM, font=("Segoe UI", 13, "bold"),
            )
            return

        c_tid, c_left, c_right = state.center
        c_dbl = c_left == c_right
        cw, ch = (TS, TL) if c_dbl else (TL, TS)
        c_box = (CHAIN_CX - cw // 2, CHAIN_CY - ch // 2, CHAIN_CX + cw // 2, CHAIN_CY + ch // 2)

        right_layout = _layout_arm(state.right_arm, c_box[2], 1, 1)
        left_layout = _layout_arm(state.left_arm, c_box[0], -1, -1)

        # Draw center tile
        self._draw_tile_face(c_box, c_left, c_right, vertical=c_dbl)
        # Draw left & right arms
        for rec, box, d in right_layout[:-1] + left_layout[:-1]:
            _, conn, far = rec
            if conn == far:
                self._draw_tile_face(box, conn, far, vertical=True)
            else:
                v1, v2 = (conn, far) if d == 1 else (far, conn)
                self._draw_tile_face(box, v1, v2, vertical=False)

        # Draw glowing ghost slots when user selected a tile fitting both ends
        if self.selected_tile is not None:
            sides = {act[2] for act in self.legal_actions if act[0] == ACT_PLAY and act[1] == self.selected_tile}
            ghost_map = {SIDE_LEFT: left_layout[-1][1], SIDE_RIGHT: right_layout[-1][1]}
            for side in sides:
                box = ghost_map.get(side)
                if box:
                    self.ghost_boxes[side] = box
                    self._round_rect(box[0], box[1], box[2], box[3], r=6, fill="#385e2a", outline=GOLD, width=3)
                    txt = "L" if side == SIDE_LEFT else "R"
                    self.canvas.create_text(
                        (box[0] + box[2]) / 2, (box[1] + box[3]) / 2,
                        text=txt, fill=GOLD, font=("Segoe UI", 11, "bold"),
                    )

    def _draw_bottom_hand(self, bottom_p):
        """Draw the bottom player's hand, boneyard pile, and optional pass button."""
        self.hand_boxes = {}
        state = self.state
        hand = state.hands[bottom_p - 1]
        n = len(hand)
        playable = {
            act[1] for act in self.legal_actions if act[0] == ACT_PLAY
        } if state.player == bottom_p else set()
        waiting_play = bool(playable)

        step = min(HS + 8, (590 - HS) / max(1, n - 1)) if n > 1 else 0
        total_w = (n - 1) * step + HS if n else 0
        x0 = 40 + (596 - total_w) / 2
        for i, tile_id in enumerate(hand):
            lift = 0
            glow = None
            if tile_id == self.selected_tile:
                lift = 18
                glow = GOLD
            elif tile_id == self.hover_tile:
                lift = 12
                glow = GOOD
            elif waiting_play and tile_id in playable:
                glow = "#5cd68d"

            x1 = x0 + i * step
            y1 = 446 - lift
            box = (x1, y1, x1 + HS, y1 + HL)
            a, b = TILES[tile_id]
            dim = waiting_play and tile_id not in playable
            self._draw_tile_face(box, a, b, vertical=True, dim=dim, glow=glow)
            self.hand_boxes[tile_id] = box

        lbl = f"Player {bottom_p}  ({n} tile{'s' if n != 1 else ''}  •  {hand_pips(hand)} pips)"
        self.canvas.create_text(338, 540, text=lbl, fill=TXT, font=("Segoe UI", 10, "bold"))

        # Boneyard pile or Pass button on the bottom right
        if self.legal_actions == [(ACT_PASS,)]:
            x1, y1, x2, y2 = self.pass_box
            self._round_rect(x1, y1, x2, y2, r=12, fill="#7a3026", outline=GOLD, width=3)
            self.canvas.create_text((x1 + x2) / 2, (y1 + y2) / 2, text="PASS TURN", fill=TXT, font=("Segoe UI", 11, "bold"))
            return

        bn = len(state.boneyard)
        bx1, by1, bx2, by2 = self.boneyard_box
        if self.legal_actions == [(ACT_DRAW,)]:
            self._round_rect(bx1 - 6, by1 - 6, bx2 + 6, by2 + 6, r=12, fill="", outline=GOLD, width=3)
            self.canvas.create_text((bx1 + bx2) / 2, by1 - 16, text="Click to draw", fill=GOLD, font=("Segoe UI", 9, "bold"))
        for k in range(min(4, bn)):
            ox = bx1 + 28 + k * 6
            oy = by1 + 12 - k * 3
            self._draw_tile_back((ox, oy, ox + BS, oy + BL))
        if bn == 0:
            self._round_rect(bx1 + 34, by1 + 12, bx1 + 34 + BS, by1 + 12 + BL, r=6, fill="", outline=FELT_RAIL, width=2)
        self.canvas.create_text((bx1 + bx2) / 2, 540, text=f"Boneyard: {bn}", fill=TXT, font=("Segoe UI", 10, "bold"))

    def _draw_footer(self):
        """Draw status pill and New Game / Quit buttons."""
        c = self.canvas
        self._round_rect(36, 558, WIDTH - 36, 594, r=12, fill=PANEL, outline=FELT_RAIL, width=1)
        c.create_text(WIDTH // 2, 576, text=self.message, fill=TXT, font=("Segoe UI", 10, "bold"))

        for key, label in (("new", "New Game"), ("quit", "Quit")):
            x1, y1, x2, y2 = self.buttons[key]
            fill = "#6e2c26" if key == "quit" else BTN_IDLE
            border = "#c06055" if key == "quit" else BTN_BORDER
            self._round_rect(x1, y1, x2, y2, r=12, fill=fill, outline=border, width=2)
            c.create_text((x1 + x2) / 2, (y1 + y2) / 2, text=label, fill=TXT, font=("Segoe UI", 11, "bold"))

    def _draw_winner_banner(self):
        """Draw centered round-result overlay card."""
        if not self.winner_banner:
            return
        title, sub, color = self.winner_banner
        x1, y1, x2, y2 = WIDTH // 2 - 230, 316, WIDTH // 2 + 230, 408
        self._round_rect(x1, y1, x2, y2, r=18, fill=PANEL, outline=color, width=3)
        self.canvas.create_text(WIDTH // 2, y1 + 30, text=title, fill=color, font=("Segoe UI", 20, "bold"))
        self.canvas.create_text(WIDTH // 2, y1 + 64, text=sub, fill=TXT, font=("Segoe UI", 11))

    def _draw_game(self):
        """Render the complete domino table screen."""
        self._draw_table_bg()
        bottom_p, top_p, reveal_top = self._visible_seats()
        self._draw_header(bottom_p, top_p)
        if self.state is not None:
            self._draw_top_hand(top_p, reveal_top)
            self._draw_chain()
            self._draw_bottom_hand(bottom_p)
        self._draw_winner_banner()
        self._draw_footer()

    def _draw_menu(self, title, options):
        """Render a clean centered menu screen with large clickable buttons."""
        self._draw_table_bg()
        c = self.canvas
        c.create_text(WIDTH // 2, 118, text="DOMINOES AI", fill=GOLD, font=("Segoe UI", 30, "bold"))
        c.create_text(WIDTH // 2, 160, text="PIMC + Alpha-Beta Minimax + Logical Deduction", fill=DIM, font=("Segoe UI", 12))

        card_w = 420
        btn_h = 54
        gap = 16
        card_h = 96 + len(options) * (btn_h + gap)
        x1 = (WIDTH - card_w) // 2
        y1 = 200
        self._round_rect(x1, y1, x1 + card_w, y1 + card_h, r=20, fill=PANEL, outline=FELT_RAIL, width=2)
        c.create_text(WIDTH // 2, y1 + 42, text=title, fill=TXT, font=("Segoe UI", 16, "bold"))

        self.menu_boxes = {}
        y = y1 + 78
        for key, label in options.items():
            bx1, bx2 = x1 + 38, x1 + card_w - 38
            self.menu_boxes[key] = (bx1, y, bx2, y + btn_h)
            self._round_rect(bx1, y, bx2, y + btn_h, r=14, fill=BTN_IDLE, outline=GOLD, width=2)
            c.create_text(WIDTH // 2, y + btn_h // 2, text=label, fill=TXT, font=("Segoe UI", 13, "bold"))
            y += btn_h + gap
