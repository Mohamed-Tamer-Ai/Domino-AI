# CONTRACT: Shared names for the whole project

Everyone must follow these names exactly.
Do not change anything here without telling the whole team.

Read these two files first (they are the source of truth):
- `game/game_interface.py`  -> class `Game` and its 6 methods
- `game/state.py`           -> class `State` and its fields

## 1. Game basics

- Tile set: Double-Six Dominoes (`28` unique tiles indexed `0..27`, `(a, b)` with `0 <= a <= b <= 6`).
- Deal: `7` tiles per player (`14` dealt), remaining `14` tiles form the face-down `boneyard`.
- Constants live in `game/constants.py`: `MAX_PIP = 6`, `HAND_SIZE = 7`, `NUM_TILES = 28`, `EMPTY = 0`, `PLAYER_1 = 1`, `PLAYER_2 = 2`, `TILES`, `TILE_INDEX`, `PIPS`, `HAS_PIP`, `ALL_TILES_MASK`, `ACT_PLAY = "PLAY"`, `ACT_DRAW = "DRAW"`, `ACT_PASS = "PASS"`, `SIDE_CENTER = "C"`, `SIDE_LEFT = "L"`, `SIDE_RIGHT = "R"`, `GO_OUT_BONUS = 10`, `BLOCK_WIN_BONUS = 5`. Import them; never hard-code `28`, `7`, `6`, `0`, `"PLAY"`, `"DRAW"`, `"PASS"`, `"L"`, `"R"`, or `"C"`.
- Players: `1` and `2`. The player holding the highest double (or highest-pip tile if no doubles were dealt) starts by playing that tile in the center.
- Turn rules: match one of the two open ends of the chain. If the current player has no playable tile and the boneyard is non-empty, they must draw from the boneyard and **keep their turn**. If the boneyard is empty, they pass and the turn switches.
- End of round: a player empties their hand (**go out**, scoring the opponent's remaining pips), or both players pass consecutively (**blocked**, lower remaining pips wins the pip difference; equal pips = draw).

## 2. Action

```python
("PLAY", tile_id, side)   # side in ("C", "L", "R"); when left == right only "L" is emitted
("DRAW",)                 # forced draw when player cannot play and boneyard is non-empty
("PASS",)                 # forced pass when player cannot play and boneyard is empty
```

## 3. State fields (game/state.py)

```python
hands         # (hand_p1, hand_p2): each a sorted tuple of tile IDs (0..27)
boneyard      # tuple of face-down tile IDs; index 0 is the next tile drawn
center        # None before the first play, else (tile_id, left_val, right_val)
left_arm      # tuple of (tile_id, conn_val, far_val) extending left from center
right_arm     # tuple of (tile_id, conn_val, far_val) extending right from center
player        # 1 or 2, the player whose turn it is
starter_tile  # tile ID that must open the round
passes        # consecutive passes (0, 1, or 2)
drawn         # (drawn_p1, drawn_p2) counts of tiles drawn from the boneyard
lack_events   # (events_p1, events_p2), each a tuple of (left_end, right_end, drawn_before)
noted_lack    # True if current player's lack on the current ends was already recorded
last_move     # None or (player_num, action)
winner        # 0 = nobody yet / draw, 1 or 2 = the winner
blocked       # True if the round ended by two consecutive passes
points        # round points awarded to winner (0 if unfinished or draw)
moves_played  # total number of actions played so far
```

## 4. Game interface (game/game_interface.py)

```python
initial_state()
player(state)            # 1 or 2
actions(state)           # legal actions (PLAY sorted heaviest-first, or DRAW, or PASS)
result(state, action)    # returns a NEW State; raises ValueError for illegal action
is_terminal(state)       # winner != 0 or blocked
utility(state, player)   # signed win/loss margin (positive = player won, 0 = draw/ongoing)
```

Implementation class: `Domino(Game)` in `game/domino.py`.

## 5. Golden rules

1. `ai/minimax.py` and `controller/game_loop.py` talk to the game ONLY through the 6 methods above.
   Only `game/`, `ui/cli.py`, `ui/gui.py`, and `ai/evaluation.py` (read-only heuristic + belief/world sampling exception) may read `State` fields.
   The UI may read the State only to draw the board, hide/show hands, and announce the winner.
2. Never assume turns alternate. Always ask `game.player(state)`.
   (A player who draws from the boneyard keeps their turn.)
3. `State` is immutable. `result()` returns a NEW state.

## 6. Names between modules

| Module | Names |
|---|---|
| `players/base_player.py` | `class BasePlayer` with `choose_action(self, game, state)` -> Action |
| `players/human_player.py` | `class HumanPlayer(BasePlayer)`: `HumanPlayer(ui)`, reads the move with `ui.get_move(state, legal_actions)` |
| `players/ai_player.py` | `class AIPlayer(BasePlayer)`: `AIPlayer(difficulty="medium")`, stores `last_stats` |
| `ai/minimax.py` | `WIN_SCORE`, `terminal_value`, `minimax_value`, `order_actions`, `alphabeta_value`, `minimax_decision`, `pimc_decision` |
| `ai/evaluation.py` | `evaluate(game, state, player)`, `sample_world(state, player, rng=None)`, `compute_belief`, `format_deductions` |
| `ai/difficulty.py` | `DIFFICULTY_LEVELS = {"easy": {...}, "medium": {...}, "hard": {...}}` (`depth`, `random_chance`, `worlds`, `budget`) |
| `controller/game_loop.py` | `class GameRestart(Exception)`, `describe_move`, `play_game(game, player1, player2, ui)` |
| `ui/cli.py`, `ui/gui.py` | `show_state(state)`, `get_move(state, legal_actions)`, `show_message(text)`, `show_winner(state)` |
| `tests/mock_nim.py` | `class NimGame(Game)`: a simple mock game for testing AI independently |
| `main.py` | menu for interface, mode and difficulty, then `play_game(game, player1, player2, ui)` |

## 7. Code style

- Code, comments and docstrings in English (with concise bilingual `[EN]`/`[AR]` section notes).
- Files, functions, variables: `snake_case`. Classes: `PascalCase`. Constants: `UPPER_CASE`.
- Every function has a short docstring.
- Everyone must understand and be able to explain their code and their teammates' code.

## 8. Git rules

- Never commit directly to `main`. One branch per task: `feature/<task-name>`.
- Only edit your own task files.
- Need a change in the contract or in `State`/`Game`? Tell the group first.
