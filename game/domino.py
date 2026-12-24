"""Rules of Double-Six Dominoes, implementing the Game contract."""

# ==============================================================================
# [EN] Module: game/domino.py — Double-Six Domino rules engine (Domino(Game))
# [AR] الملف: محرك قواعد لعبة الدومينو (دبل ستة) المطبق لعقد اللعبة المجرد
# ==============================================================================

import random

from game.constants import (
    ACT_DRAW,
    ACT_PASS,
    ACT_PLAY,
    BLOCK_WIN_BONUS,
    EMPTY,
    GO_OUT_BONUS,
    HAND_SIZE,
    NUM_TILES,
    PIPS,
    PLAYER_1,
    PLAYER_2,
    SIDE_CENTER,
    SIDE_LEFT,
    SIDE_RIGHT,
    TILES,
    hand_pips,
)
from game.game_interface import Game
from game.state import State


# [EN] Return (left_end, right_end) open pip values, or None before the first play.
# [AR] إرجاع قيمتي الطرفين المفتوحين للسلسلة أو None قبل لعب أول قطعة
def open_ends(state):
    """Return `(left_end, right_end)` for `state`, or None if the board is empty."""
    if state.center is None:
        return None
    left_val = state.left_arm[-1][2] if state.left_arm else state.center[1]
    right_val = state.right_arm[-1][2] if state.right_arm else state.center[2]
    return left_val, right_val


# [EN] Concrete Game implementation handling deal, legal moves, draw/pass logic & scoring.
# [AR] التطبيق الفعلي لقواعد الدومينو: التوزيع، الحركات القانونية، السحب، التمرير، وحساب النقاط
class Domino(Game):
    """Double-Six Dominoes: 28 tiles, 7 per player, 14 in the boneyard."""

    # [EN] Optional seed allows reproducible shuffles for unit tests and benchmarks.
    # [AR] إمكانية تمرير بذرة عشوائية لإعادة نفس التوزيع في الاختبارات وقياس الأداء
    def __init__(self, seed=None):
        """Initialize a Domino rules object with an optional random seed."""
        self._seed = seed
        self._rng = random.Random(seed)

    # ---- helper methods ----

    # [EN] Build a starting State from an explicit permutation of tile IDs 0..27.
    # [AR] إنشاء حالة بداية من ترتيب محدد للقطع لتسهيل الاختبارات والمباريات المتكافئة
    def deal_from_order(self, order):
        """Return an initial State dealt from a permutation `order` of 0..NUM_TILES-1."""
        if len(order) != NUM_TILES or set(order) != set(range(NUM_TILES)):
            raise ValueError(f"order must be a permutation of 0..{NUM_TILES - 1}.")
        sort_key = lambda t: (PIPS[t], t)
        hand_1 = tuple(sorted(order[:HAND_SIZE], key=sort_key))
        hand_2 = tuple(sorted(order[HAND_SIZE:2 * HAND_SIZE], key=sort_key))
        boneyard = tuple(order[2 * HAND_SIZE:])
        starter_tile, starter_player = self._find_starter(hand_1, hand_2)
        return State(
            hands=(hand_1, hand_2),
            boneyard=boneyard,
            center=None,
            left_arm=(),
            right_arm=(),
            player=starter_player,
            starter_tile=starter_tile,
            passes=0,
            drawn=(0, 0),
            lack_events=((), ()),
            noted_lack=False,
            last_move=None,
            winner=EMPTY,
            blocked=False,
            points=0,
            moves_played=0,
        )

    # [EN] Internal helper: highest double starts; if no doubles dealt, highest-pip tile starts.
    # [AR] قاعدة البدء: صاحب أعلى دبل يبدأ أولاً، وإلا صاحب أعلى قطعة في عدد النقاط
    def _find_starter(self, hand_1, hand_2):  # internal method
        """Return (starter_tile_id, starting_player) maximizing (is_double, pips, max_pip)."""
        best_key = None
        best_tile = None
        best_player = PLAYER_1
        for player_num, hand in ((PLAYER_1, hand_1), (PLAYER_2, hand_2)):
            for tile_id in hand:
                a, b = TILES[tile_id]
                key = (a == b, PIPS[tile_id], max(a, b))
                if best_key is None or key > best_key:
                    best_key = key
                    best_tile = tile_id
                    best_player = player_num
        return best_tile, best_player

    # [EN] Internal helper: append (left, right, drawn_before) once per draw/pass streak.
    # [AR] تسجيل واقعة عدم القدرة على اللعب علناً ليستفيد منها الذكاء الاصطناعي في الاستنتاج المنطقي
    def _record_lack(self, state, player_num):  # internal method
        """Record that `player_num` could not play at the current open ends (if not yet noted)."""
        if state.noted_lack or state.center is None:
            return state.lack_events
        ends = open_ends(state)
        idx = player_num - 1
        event = (ends[0], ends[1], state.drawn[idx])
        events_1, events_2 = state.lack_events
        if player_num == PLAYER_1:
            return (events_1 + (event,), events_2)
        return (events_1, events_2 + (event,))

    # [EN] Internal helper: determine blocked-round winner (lowest remaining pips wins diff).
    # [AR] حساب الفائز والنقاط عند إغلاق الجولة بتمرير متتالي من اللاعبين
    def _resolve_blocked(self, hands):  # internal method
        """Return (winner, points) when both players pass consecutively."""
        pips_1 = hand_pips(hands[0])
        pips_2 = hand_pips(hands[1])
        if pips_1 == pips_2:
            return EMPTY, 0
        winner = PLAYER_1 if pips_1 < pips_2 else PLAYER_2
        return winner, abs(pips_1 - pips_2)

    # [EN] Internal helper: return new (hand_1, hand_2) tuple replacing one player's hand.
    # [AR] إرجاع زوج جديد من أيدي اللاعبين بعد تحديث يد اللاعب الحالي فقط
    def _replace_hand(self, hands, player_num, new_hand):  # internal method
        """Return a new `(hand_1, hand_2)` tuple with `player_num`'s hand replaced."""
        if player_num == PLAYER_1:
            return (new_hand, hands[1])
        return (hands[0], new_hand)

    # ---- contract methods (exact 6 methods from game_interface.py) ----

    # [EN] Shuffle all 28 tiles and deal a fresh round.
    # [AR] خلط الـ 28 قطعة وتوزيع جولة جديدة
    def initial_state(self):  # contract method
        """Return a freshly shuffled starting State."""
        order = list(range(NUM_TILES))
        self._rng.shuffle(order)
        return self.deal_from_order(order)

    # [EN] Return which player (1 or 2) holds the turn.
    # [AR] إرجاع رقم اللاعب صاحب الدور الحالي
    def player(self, state):  # contract method
        """Return the player (1 or 2) whose turn it is."""
        return state.player

    # [EN] List legal actions ordered heaviest-tile-first (or forced DRAW / PASS).
    # [AR] إرجاع الحركات القانونية مرتبة بالأعلى نقاطاً أولاً لتسريع تقليم ألفا-بيتا
    def actions(self, state):  # contract method
        """Return legal actions in `state` (heavy PLAY tiles first, else DRAW or PASS)."""
        if self.is_terminal(state):
            return []

        hand = state.hands[state.player - 1]
        if state.center is None:
            return [(ACT_PLAY, state.starter_tile, SIDE_CENTER)]

        left_val, right_val = open_ends(state)
        playable = []
        # [EN] Sort descending by pip sum so Alpha-Beta tries high-value tiles first.
        # [AR] الترتيب التنازلي حسب النقاط يحسّن كفاءة التقليم داخل شجرة البحث
        for tile_id in sorted(hand, key=lambda t: (-PIPS[t], -t)):
            a, b = TILES[tile_id]
            if left_val in (a, b):
                playable.append((ACT_PLAY, tile_id, SIDE_LEFT))
            # [EN] Avoid duplicate symmetric action when both ends share the same value.
            # [AR] منع تكرار نفس الحركة مرتين عندما يتساوى الطرفان المفتوحان
            if left_val != right_val and right_val in (a, b):
                playable.append((ACT_PLAY, tile_id, SIDE_RIGHT))

        if playable:
            return playable
        if state.boneyard:
            return [(ACT_DRAW,)]
        return [(ACT_PASS,)]

    # [EN] Transition function returning a brand-new immutable State for PLAY, DRAW, or PASS.
    # [AR] دالة الانتقال التي تنفذ اللعب أو السحب أو التمرير وتعيد حالة جديدة تماماً
    def result(self, state, action):  # contract method
        """Return the NEW State after applying `action`; raise ValueError if illegal."""
        if self.is_terminal(state):
            raise ValueError("Cannot play in a terminal state.")
        if action not in self.actions(state):
            raise ValueError(f"Illegal action: {action}")

        p = state.player
        opp = (PLAYER_1 + PLAYER_2) - p
        idx = p - 1
        tag = action[0]

        if tag == ACT_PLAY:
            _, tile_id, side = action
            new_hand = tuple(t for t in state.hands[idx] if t != tile_id)
            hands = self._replace_hand(state.hands, p, new_hand)
            a, b = TILES[tile_id]

            center = state.center
            left_arm = state.left_arm
            right_arm = state.right_arm
            if side == SIDE_CENTER:
                center = (tile_id, a, b)
            elif side == SIDE_LEFT:
                conn = open_ends(state)[0]
                far = b if a == conn else a
                left_arm = left_arm + ((tile_id, conn, far),)
            else:
                conn = open_ends(state)[1]
                far = b if a == conn else a
                right_arm = right_arm + ((tile_id, conn, far),)

            winner = EMPTY
            points = 0
            next_player = opp
            if not new_hand:
                winner = p
                points = hand_pips(hands[opp - 1])
                next_player = p

            return State(
                hands=hands,
                boneyard=state.boneyard,
                center=center,
                left_arm=left_arm,
                right_arm=right_arm,
                player=next_player,
                starter_tile=state.starter_tile,
                passes=0,
                drawn=state.drawn,
                lack_events=state.lack_events,
                noted_lack=False,
                last_move=(p, action),
                winner=winner,
                blocked=False,
                points=points,
                moves_played=state.moves_played + 1,
            )

        if tag == ACT_DRAW:
            lack_events = self._record_lack(state, p)
            drawn_tile = state.boneyard[0]
            new_boneyard = state.boneyard[1:]
            sort_key = lambda t: (PIPS[t], t)
            new_hand = tuple(sorted(state.hands[idx] + (drawn_tile,), key=sort_key))
            hands = self._replace_hand(state.hands, p, new_hand)
            d1, d2 = state.drawn
            drawn = (d1 + 1, d2) if p == PLAYER_1 else (d1, d2 + 1)

            # [EN] Drawing keeps the turn with the same player (non-alternating turn!).
            # [AR] السحب يبقي الدور مع نفس اللاعب حتى يتمكن من اللعب أو ينفد كومة السحب
            return State(
                hands=hands,
                boneyard=new_boneyard,
                center=state.center,
                left_arm=state.left_arm,
                right_arm=state.right_arm,
                player=p,
                starter_tile=state.starter_tile,
                passes=state.passes,
                drawn=drawn,
                lack_events=lack_events,
                noted_lack=True,
                last_move=(p, action),
                winner=EMPTY,
                blocked=False,
                points=0,
                moves_played=state.moves_played + 1,
            )

        # tag == ACT_PASS
        lack_events = self._record_lack(state, p)
        passes = state.passes + 1
        blocked = passes >= 2
        winner = EMPTY
        points = 0
        if blocked:
            winner, points = self._resolve_blocked(state.hands)

        return State(
            hands=state.hands,
            boneyard=state.boneyard,
            center=state.center,
            left_arm=state.left_arm,
            right_arm=state.right_arm,
            player=opp,
            starter_tile=state.starter_tile,
            passes=passes,
            drawn=state.drawn,
            lack_events=lack_events,
            noted_lack=False,
            last_move=(p, action),
            winner=winner,
            blocked=blocked,
            points=points,
            moves_played=state.moves_played + 1,
        )

    # [EN] Terminal when someone emptied their hand (winner != 0) or both passed (blocked).
    # [AR] تنتهي الجولة عندما يفرغ أحد اللاعبين يده أو يُغلق اللعب بتمريرين متتاليين
    def is_terminal(self, state):  # contract method
        """Return True if a player won or the round ended blocked."""
        return state.winner != EMPTY or state.blocked

    # [EN] Signed margin: +points+bonus if `player` won, negative if lost, 0 on draw/ongoing.
    # [AR] قيمة المنفعة الموقّعة: موجبة للفائز وسالبة للخاسر وصفر عند التعادل أو استمرار الجولة
    def utility(self, state, player):  # contract method
        """Return signed round utility from `player`'s perspective."""
        if not self.is_terminal(state) or state.winner == EMPTY:
            return 0
        margin = state.points + (BLOCK_WIN_BONUS if state.blocked else GO_OUT_BONUS)
        return margin if state.winner == player else -margin
