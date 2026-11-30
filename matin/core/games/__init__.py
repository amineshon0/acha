# -*- coding: utf-8 -*-
"""موتور بازی‌های فرانسوی — ایزوله، تست‌پذیر و مستقل از UI.

طراحی: هر بازی یک کلاس با سه متد است
    new(...)    → وضعیت اولیه
    render(g)   → (متن, دکمه‌ها)   [دکمه‌ها: list[list[(label, payload)]]]
    move(g,uid,payload) → (ok, پیام)

همین اینترفیس هم در ربات (aiogram) و هم در یوزربات (Telethon) استفاده می‌شود،
پس بازی‌ها یک بار نوشته می‌شوند و همه‌جا یکسان کار می‌کنند.
"""
from __future__ import annotations

import random
import re
import uuid
from dataclasses import dataclass, field
from typing import Any, Callable

ZWNJ = "\u200c"
EMPTY, X, O = 0, 1, 2
SYM = {EMPTY: "⬜", X: "❌", O: "⭕"}


@dataclass
class Game:
    key: str
    kind: str
    chat_key: str
    owner: int
    players: list[int] = field(default_factory=list)
    state: dict[str, Any] = field(default_factory=dict)
    finished: bool = False
    result: str = ""            # "win" | "loss" | "draw"

    @property
    def turn_uid(self) -> int | None:
        t = self.state.get("turn")
        return t if isinstance(t, int) else None


class GameBase:
    kind = "base"
    title = "بازی"
    min_players = 1
    max_players = 2

    def new(self, chat_key: str, owner: int, **opts: Any) -> Game:  # pragma: no cover
        raise NotImplementedError

    def render(self, g: Game) -> tuple[str, list[list[tuple[str, str]]]]:  # pragma: no cover
        raise NotImplementedError

    def move(self, g: Game, uid: int, payload: str) -> tuple[bool, str]:  # pragma: no cover
        raise NotImplementedError

    # کمکی
    @staticmethod
    def new_key() -> str:
        return uuid.uuid4().hex[:10]


# ─────────────────────────────────────────────────────────────────────────────
#  دوز (TicTacToe) — تک‌نفره با ربات (۳ سختی) یا دو نفره در گروه/چت
# ─────────────────────────────────────────────────────────────────────────────
WINS = ((0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6),
        (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6))


def _winner(board: list[int]) -> int:
    for a, b, c in WINS:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a]
    return 0


def _full(board: list[int]) -> bool:
    return all(board)


def _minimax(board: list[int], me: int, turn: int, depth: int = 0) -> int:
    w = _winner(board)
    if w == me:
        return 10 - depth
    if w and w != me:
        return depth - 10
    if _full(board):
        return 0
    scores = []
    for i in range(9):
        if board[i] == EMPTY:
            board[i] = turn
            scores.append(_minimax(board, me, O if turn == X else X, depth + 1))
            board[i] = EMPTY
    return max(scores) if turn == me else min(scores)


def best_move(board: list[int], me: int) -> int:
    best, best_score = -1, -999
    for i in range(9):
        if board[i] == EMPTY:
            board[i] = me
            sc = _minimax(board, me, O if me == X else X, 1)
            board[i] = EMPTY
            if sc > best_score:
                best, best_score = i, sc
    return best


class TicTacToe(GameBase):
    kind = "ttt"
    title = "دوز"
    min_players = 1
    max_players = 2

    def new(self, chat_key: str, owner: int, vs_ai: bool = True,
            difficulty: str = "hard", **_: Any) -> Game:
        return Game(
            key=self.new_key(), kind=self.kind, chat_key=chat_key, owner=owner,
            players=[] if not vs_ai else [owner],
            state={"board": [EMPTY] * 9, "turn": X, "vs_ai": vs_ai,
                   "difficulty": difficulty, "marks": {owner: X} if vs_ai else {},
                   "ai_mark": O, "started": not vs_ai and False},
        )

    # ——— کمکی ———
    @staticmethod
    def _mark_of(g: Game, uid: int) -> int:
        return g.state["marks"].get(uid, EMPTY)

    def _ai_turn(self, g: Game) -> None:
        board = g.state["board"]
        diff = g.state.get("difficulty", "hard")
        empties = [i for i in range(9) if board[i] == EMPTY]
        if not empties:
            return
        if diff == "easy":
            cell = random.choice(empties)
        elif diff == "medium":
            cell = best_move(board, O) if random.random() < 0.55 else random.choice(empties)
        else:
            cell = best_move(board, O)
        board[cell] = O

    def _finish_check(self, g: Game) -> str:
        board = g.state["board"]
        w = _winner(board)
        if w:
            g.finished = True
            if g.state["vs_ai"]:
                g.result = "win" if w == X else "loss"
                return "🎉 بردی!" if w == X else "❌ باختی!"
            winner_uid = next((u for u, m in g.state["marks"].items() if m == w), 0)
            g.result = "win"
            return f"🏆 @{winner_uid} برد!" if winner_uid else "🏆 یکی برد!"
        if _full(board):
            g.finished = True
            g.result = "draw"
            return "🤝 مساوی شد!"
        return ""

    # ——— اینترفیس ———
    def render(self, g: Game) -> tuple[str, list[list[tuple[str, str]]]]:
        board = g.state["board"]
        rows: list[list[tuple[str, str]]] = []
        for r in range(3):
            rows.append([(SYM[board[r * 3 + c]], f"ttt:{r * 3 + c}")
                         for c in range(3)])
        if g.finished:
            rows.append([("🔁 بازی جدید", "ttt:new"), ("🏠 منو", "menu:games")])
            return f"{self.title} — {g.result_text if hasattr(g, 'result_text') else ''}".strip(), rows

        if g.state["vs_ai"]:
            who = "نوبت تو (❌)" if g.state["turn"] == X else "نوبت ربات (⭕)…"
        else:
            need = self.max_players - len(g.players)
            if need > 0:
                who = f"منتظر بازیکن دوم… ({len(g.players)}/{self.max_players})"
            else:
                uid = next((u for u, m in g.state["marks"].items()
                            if m == g.state["turn"]), None)
                who = f"نوبت @{uid}" if uid else "نوبت بعدی"
        text = f"🎮 <b>{self.title}</b>\n{who}\n\n❌ = بازیکن ۱ · ⭕ = بازیکن ۲"
        if len(g.players) < self.max_players and not g.state["vs_ai"]:
            rows.append([("✋ من هم بازی می‌کنم", "ttt:join")])
        rows.append([("❌ لغو", "ttt:cancel")])
        return text, rows

    def join(self, g: Game, uid: int) -> tuple[bool, str]:
        if g.state["vs_ai"]:
            return False, "این بازی تک‌نفره است."
        if uid in g.players:
            return False, "تو الان بازیکنی."
        if len(g.players) >= self.max_players:
            return False, "بازی پر است."
        g.players.append(uid)
        g.state["marks"][uid] = X if len(g.players) == 1 else O
        if len(g.players) == self.max_players:
            first = g.players[0]
            g.state["turn"] = g.state["marks"][first]
        return True, "پیوستی!"

    def move(self, g: Game, uid: int, payload: str) -> tuple[bool, str]:
        if g.finished:
            return False, "بازی تمام شده."
        if payload == "join":
            return self.join(g, uid)
        if payload == "cancel":
            g.finished = True
            g.result = "draw"
            return True, "لغو شد."
        if not payload.startswith("ttt:") and not payload.isdigit():
            return False, "حرکت نامعتبر."
        idx = int(payload.replace("ttt:", ""))
        board = g.state["board"]
        if not (0 <= idx < 9) or board[idx] != EMPTY:
            return False, "این خانه پر است."

        if g.state["vs_ai"]:
            if uid not in g.state["marks"]:
                g.state["marks"][uid] = X
            if g.state["turn"] != X:
                return False, "صبر کن، نوبت ربات است."
            board[idx] = X
            msg = self._finish_check(g)
            if g.finished:
                return True, msg
            self._ai_turn(g)
            msg = self._finish_check(g)
            return True, msg or "حرکت ربات انجام شد."

        if len(g.players) < 2:
            return False, "بازیکن دوم هنوز نپیوسته."
        mark = g.state["marks"].get(uid)
        if mark is None:
            return False, "تو بازیکن این دسته نیستی."
        if mark != g.state["turn"]:
            return False, "نوبت تو نیست."
        board[idx] = mark
        g.state["turn"] = O if mark == X else X
        return True, self._finish_check(g)


# ─────────────────────────────────────────────────────────────────────────────
#  وردل فارسی — تک‌نفره
# ─────────────────────────────────────────────────────────────────────────────
WORDS = [
    "ستاره", "پنجره", "دقیقه", "آسمان", "شبانه", "باران", "دوستی", "سپیده",
    "پرنده", "خاطره", "لبخند", "گنجشک", "نقاشی", "نوازش", "آفتاب", "مهتاب",
    "پاییز", "یاسمن", "چکاوک", "کبوتر", "سنجاب", "روباه", "خرگوش", "چشمان",
    "دستان", "شکلات", "ماهور", "ترانه", "پرواز", "زمزمه", "شجاعت", "پیمان",
    "سوگند", "رازها", "سازها", "سفرها", "دلیری", "دفتری",
]
GREEN, YELLOW, GRAY = "🟩", "🟨", "⬛"


def _gn(word: str) -> str:
    """نرمال‌سازی مخصوص بازی: آ→ا، ی/ک عربی، حذف نیم‌فاصله."""
    return (word.strip().replace(ZWNJ, "").replace("آ", "ا")
            .replace("ي", "ی").replace("ك", "ک"))


def score_guess(guess: str, target: str) -> list[int]:
    """۲ = در جای درست، ۱ = در کلمه ولی جای دیگر، ۰ = نیست.

    الگوریتم دو پاسه تا حروف تکراری درست حساب شوند.
    """
    g, t = list(_gn(guess)), list(_gn(target))
    out = [0] * len(g)
    pool: dict[str, int] = {}
    for i in range(min(len(g), len(t))):
        if g[i] == t[i]:
            out[i] = 2
        else:
            pool[t[i]] = pool.get(t[i], 0) + 1
    for i in range(min(len(g), len(t))):
        if out[i] == 0 and pool.get(g[i], 0) > 0:
            out[i] = 1
            pool[g[i]] -= 1
    return out


class Wordle(GameBase):
    kind = "wordle"
    title = "وردل فارسی"
    min_players = 1
    max_players = 1
    MAX_TRIES = 6

    def new(self, chat_key: str, owner: int, word: str | None = None, **_: Any) -> Game:
        w = word or random.choice(WORDS)
        return Game(key=self.new_key(), kind=self.kind, chat_key=chat_key,
                    owner=owner, players=[owner],
                    state={"word": w, "guesses": [], "max": self.MAX_TRIES})

    def render(self, g: Game) -> tuple[str, list[list[tuple[str, str]]]]:
        st = g.state
        lines = []
        for gs in st["guesses"]:
            sc = score_guess(gs["w"], st["word"])
            lines.append("".join(GREEN if s == 2 else YELLOW if s == 1 else GRAY for s in sc)
                         + "  " + gs["w"])
        left = st["max"] - len(st["guesses"])
        body = "\n".join(lines) if lines else "هنوز حدسی نزدی."
        text = (f"🟩 <b>{self.title}</b> — یک کلمه‌ی ۵ حرفی\n{body}\n\n"
                f"باقی‌مانده: {left} از {st['max']}")
        if g.finished:
            return text + f"\n\n{g.state.get('final', '')}", [
                [("🔁 بازی جدید", "wordle:new")], [("🏠 منو", "menu:games")]]
        return text + "\n\n👉 کلمه‌ی ۵ حرفی را بنویس:", []

    def submit(self, g: Game, uid: int, text: str) -> tuple[bool, str]:
        if g.finished:
            return False, "بازی تمام شده."
        w = _gn(text)
        if len(w) != 5:
            return False, "باید دقیقاً ۵ حرف باشد."
        if not re.fullmatch(r"[\u0600-\u06FF]{5}", w):
            return False, "فقط حروف فارسی مجاز است."
        st = g.state
        st["guesses"].append({"w": text.strip()})
        sc = score_guess(text, st["word"])
        if all(s == 2 for s in sc):
            g.finished = True
            g.result = "win"
            st["final"] = f"🎉 در {len(st['guesses'])} حرکت بردی!"
            return True, st["final"]
        if len(st["guesses"]) >= st["max"]:
            g.finished = True
            g.result = "loss"
            st["final"] = f"😅 باختی! کلمه «{st['word']}» بود."
            return True, st["final"]
        # راهنمای حرف‌به‌حرف
        hint = " ".join(f"{c}{GREEN if s == 2 else YELLOW if s == 1 else GRAY}"
                        for c, s in zip(text.strip(), sc))
        return True, f"{hint}\n{st['max'] - len(st['guesses'])} حرکت مانده."


# ─────────────────────────────────────────────────────────────────────────────
#  حدس عدد — تک‌نفره با دکمه‌های بازه
# ─────────────────────────────────────────────────────────────────────────────
class GuessNumber(GameBase):
    kind = "guess"
    title = "حدس عدد"
    min_players = 1
    max_players = 1
    MAX_TRIES = 8

    def new(self, chat_key: str, owner: int, lo: int = 1, hi: int = 100, **_: Any) -> Game:
        return Game(key=self.new_key(), kind=self.kind, chat_key=chat_key,
                    owner=owner, players=[owner],
                    state={"target": random.randint(lo, hi), "lo": lo, "hi": hi,
                           "tries": 0, "max": self.MAX_TRIES})

    def render(self, g: Game) -> tuple[str, list[list[tuple[str, str]]]]:
        st = g.state
        if g.finished:
            return (f"🎯 <b>{self.title}</b>\n{st.get('final', '')}",
                    [[("🔁 بازی جدید", "guess:new"), ("🏠 منو", "menu:games")]])
        mid = (st["lo"] + st["hi"]) // 2
        rows = [[(str(mid), f"guess:{mid}")],
                [(f"کمتر از {mid}", f"guess:r<{mid}"), (f"بیشتر از {mid}", f"guess:r>{mid}")],
                [("❌ لغو", "guess:cancel")]]
        return (f"🎯 <b>{self.title}</b>\nعدد بین {st['lo']} تا {st['hi']} است.\n"
                f"تلاش: {st['tries']}/{st['max']}\n\nیک عدد بفرست یا دکمه بزن:", rows)

    def submit(self, g: Game, uid: int, text: str) -> tuple[bool, str]:
        if g.finished:
            return False, "بازی تمام شده."
        m = re.search(r"-?\d+", _gn(text))
        if not m:
            return False, "یک عدد بفرست."
        return self._check(g, int(m.group()))

    def _check(self, g: Game, n: int) -> tuple[bool, str]:
        st = g.state
        # حدس بیرون از بازه، تلاش حساب نمی‌شود
        if n < st["lo"] or n > st["hi"]:
            return False, f"بیرون بازه است ({st['lo']}..{st['hi']})."
        st["tries"] += 1
        if n == st["target"]:
            g.finished = True
            g.result = "win"
            st["final"] = f"🎉 درست بود! {n} — در {st['tries']} تلاش."
            return True, st["final"]
        if st["tries"] >= st["max"]:
            g.finished = True
            g.result = "loss"
            st["final"] = f"😅 تلاش‌ها تمام شد! عدد {st['target']} بود."
            return True, st["final"]
        if n < st["target"]:
            st["lo"] = n + 1
            return True, f"⬆️ بیشتر از {n} است. (بازه {st['lo']}..{st['hi']})"
        st["hi"] = n - 1
        return True, f"⬇️ کمتر از {n} است. (بازه {st['lo']}..{st['hi']})"

    def move(self, g: Game, uid: int, payload: str) -> tuple[bool, str]:
        if payload == "cancel":
            g.finished = True
            return True, "لغو شد."
        if payload.startswith("guess:r<"):
            g.state["hi"] = min(g.state["hi"], int(payload.split("<")[1]) - 1)
            return True, "باشه، بازه کوچک شد."
        if payload.startswith("guess:r>"):
            g.state["lo"] = max(g.state["lo"], int(payload.split(">")[1]) + 1)
            return True, "باشه، بازه کوچک شد."
        return self.submit(g, uid, payload.replace("guess:", ""))


# ─────────────────────────────────────────────────────────────────────────────
#  رجیستری
# ─────────────────────────────────────────────────────────────────────────────
from core.games.dungeon import Dungeon        # noqa: E402  (بعد از تعریف کلاس پایه)
from core.games.mafia import Mafia            # noqa: E402

GAMES: dict[str, GameBase] = {g.kind: g for g in
                              (TicTacToe(), Wordle(), GuessNumber(), Dungeon(),
                               Mafia())}
_active: dict[str, Game] = {}


def create(kind: str, chat_key: str, owner: int, **opts: Any) -> Game:
    if kind not in GAMES:
        raise KeyError(f"بازی ناشناخته: {kind}")
    g = GAMES[kind].new(chat_key, owner, **opts)
    _active[f"{chat_key}:{kind}"] = g
    return g


def get(kind: str, chat_key: str) -> Game | None:
    return _active.get(f"{chat_key}:{kind}")


def drop(kind: str, chat_key: str) -> None:
    _active.pop(f"{chat_key}:{kind}", None)


def handle(kind: str, g: Game, uid: int, payload: str, text: str = "") -> tuple[bool, str]:
    engine = GAMES[kind]
    if hasattr(engine, "submit") and text and not payload:
        return engine.submit(g, uid, text)          # type: ignore[attr-defined]
    return engine.move(g, uid, payload)


def render(kind: str, g: Game) -> tuple[str, list[list[tuple[str, str]]]]:
    return GAMES[kind].render(g)
