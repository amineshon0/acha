# -*- coding: utf-8 -*-
"""مافیا — بازی چندنفره با نقش‌دهی در پیام خصوصی.

طراحی: موتور بازی کاملاً «خالص» است و هیچ پیامی نمی‌فرستد؛ فقط رویداد تولید می‌کند:
    [Event(uid, text, keyboard)]  →  لایه‌ی UI آن را به هر بازیکن می‌رساند.

چرخه: lobby → night → day → (night → day …) → end
نقش‌ها: مافیا، دکتر، کارآگاه، شهروند
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Any

from core.games import Game, GameBase

MAFIA, DOCTOR, DETECTIVE, CITIZEN = "mafia", "doctor", "detective", "citizen"
ROLE_FA = {MAFIA: "🕵️ مافیا", DOCTOR: "🩺 دکتر", DETECTIVE: "🔍 کارآگاه",
           CITIZEN: "👤 شهروند"}
CITY = "city"
TEAM_FA = {MAFIA: "تیم مافیا", DOCTOR: "شهر", DETECTIVE: "شهر", CITIZEN: "شهر",
           CITY: "شهر"}


@dataclass
class Event:
    """یک پیام که UI باید به کاربر بفرستد."""
    uid: int | None          # None = پیام عمومی در چت
    text: str
    buttons: list[list[tuple[str, str]]] = field(default_factory=list)
    alert: bool = False


def role_pool(n: int) -> list[str]:
    """ترکیب نقش‌ها بر اساس تعداد بازیکن (استاندارد و متعادل)."""
    if n < 4:
        raise ValueError("مافیا حداقل ۴ بازیکن می‌خواهد")
    mafia = 1 if n <= 6 else 2
    others = [MAFIA] * mafia + [DOCTOR]
    if n >= 5:
        others.append(DETECTIVE)
    others += [CITIZEN] * (n - len(others))
    return others


class Mafia(GameBase):
    kind = "mafia"
    title = "مافیا"
    min_players = 4
    max_players = 10
    NIGHT_SECONDS = 60

    # ── ساخت ────────────────────────────────────────────────────────────────
    def new(self, chat_key: str, owner: int, seed: int | None = None, **_: Any) -> Game:
        return Game(key=self.new_key(), kind=self.kind, chat_key=chat_key,
                    owner=owner, players=[owner],
                    state={"phase": "lobby",
                           "order": [], "roles": {}, "alive": {},
                           "day": 0, "night": {}, "votes": {},
                           "log": [], "winner": None, "seed": seed,
                           "names": {}})

    # ── کمکی‌ها ──────────────────────────────────────────────────────────────
    def _rng(self, g: Game) -> random.Random:
        if "_rng" not in g.state:
            g.state["_rng"] = random.Random(g.state.get("seed"))
        return g.state["_rng"]

    @staticmethod
    def _alive(g: Game) -> list[int]:
        return [u for u in g.state["order"] if g.state["alive"].get(u)]

    @staticmethod
    def _alive_mafia(g: Game) -> list[int]:
        return [u for u in Mafia._alive(g) if g.state["roles"].get(u) == MAFIA]

    def _name(self, g: Game, uid: int) -> str:
        return g.state["names"].get(uid) or f"@{uid}"

    # ── پیوستن ───────────────────────────────────────────────────────────────
    def join(self, g: Game, uid: int, name: str = "") -> tuple[bool, str, list[Event]]:
        st = g.state
        if st["phase"] != "lobby":
            return False, "بازی شروع شده؛ برای دسته‌ی بعد صبر کن.", []
        if uid in st["alive"]:
            return False, "قبلاً پیوستی.", []
        if len(st["order"]) >= self.max_players:
            return False, "ظرفیت پر است.", []
        st["order"].append(uid)
        st["alive"][uid] = True
        st["names"][uid] = name or f"@{uid}"
        if uid not in g.players:
            g.players.append(uid)
        return True, f"{st['names'][uid]} پیوست ({len(st['order'])}/{self.max_players})", []

    # ── شروع و نقش‌دهی ───────────────────────────────────────────────────────
    def start(self, g: Game, actor: int) -> tuple[bool, str, list[Event]]:
        st = g.state
        if st["phase"] != "lobby":
            return False, "بازی قبلاً شروع شده.", []
        if actor != g.owner and actor not in st["order"]:
            return False, "فقط سازنده می‌تواند شروع کند.", []
        n = len(st["order"])
        if n < self.min_players:
            return False, f"حداقل {self.min_players} بازیکن لازم است (الان {n}).", []

        roles = role_pool(n)
        self._rng(g).shuffle(roles)
        for uid, role in zip(st["order"], roles):
            st["roles"][uid] = role
        st["phase"] = "night"
        st["day"] = 1
        st["night"] = {}
        st["votes"] = {}

        events = [Event(None, f"🎭 <b>مافیا شروع شد!</b> ({n} بازیکن)\n"
                              f"نقش‌ها در پیام خصوصی فرستاده شد.\n"
                              f"🌙 شب اول — مافیا هدفش را انتخاب کند.")]
        for uid in st["order"]:
            role = st["roles"][uid]
            mates = ""
            if role == MAFIA and len(self._alive_mafia(g)) > 1:
                mates = "\nهم‌تیمی‌های تو: " + "، ".join(
                    self._name(g, m) for m in self._alive_mafia(g) if m != uid)
            events.append(Event(uid, f"🎭 نقش تو: <b>{ROLE_FA[role]}</b>\n"
                                     f"{self._role_hint(role)}{mates}", [], alert=True))
        return True, "بازی شروع شد.", events

    @staticmethod
    def _role_hint(role: str) -> str:
        return {
            MAFIA: "هر شب یک نفر را حذف کن؛ روزها پنهان بمان.",
            DOCTOR: "هر شب یک نفر را نجات بده (می‌توانی خودت را هم نجات دهی).",
            DETECTIVE: "هر شب نقش یک نفر را بپرس.",
            CITIZEN: "روزها با استدلال رأی بده و مافیا را پیدا کن.",
        }[role]

    # ── شب ───────────────────────────────────────────────────────────────────
    def night_action(self, g: Game, uid: int, target: int | None) -> tuple[bool, str]:
        st = g.state
        if st["phase"] != "night":
            return False, "الان شب نیست."
        if not st["alive"].get(uid):
            return False, "تو حذف شده‌ای."
        role = st["roles"].get(uid)
        if role == MAFIA:
            st["night"]["mafia"] = target
            return True, "هدف ثبت شد."
        if role == DOCTOR:
            st["night"]["doctor"] = target
            return True, "نجات ثبت شد."
        if role == DETECTIVE:
            if target is None or not st["alive"].get(target):
                return False, "هدف نامعتبر."
            st["night"]["detective"] = target
            return True, "نتیجه به پیام خصوصی می‌آید."
        return False, "نقش تو در شب کاری ندارد."

    def detective_result(self, g: Game) -> Event | None:
        st = g.state
        det = next((u for u, r in st["roles"].items() if r == DETECTIVE
                    and st["alive"].get(u)), None)
        target = st["night"].get("detective")
        if not det or not target:
            return None
        is_mafia = st["roles"].get(target) == MAFIA
        return Event(det, f"🔍 نتیجه‌ی تحقیق: {self._name(g, target)} "
                          f"{'مافیاست 🕵️' if is_mafia else 'شهروند است 👤'}", [], alert=True)

    def resolve_night(self, g: Game) -> tuple[str, list[Event]]:
        st = g.state
        if st["phase"] != "night":
            return "الان شب نیست.", []
        target = st["night"].get("mafia")
        saved = st["night"].get("doctor")
        events: list[Event] = []
        det_ev = self.detective_result(g)
        if det_ev:
            events.append(det_ev)

        killed = None
        if target and st["alive"].get(target):
            if target != saved:
                st["alive"][target] = False
                killed = target

        st["log"].append(f"🌙 شب {st['day']}: " +
                         (f"{self._name(g, killed)} حذف شد." if killed else "کسی حذف نشد."))
        head = (f"☀️ <b>صبح روز {st['day']}</b>\n" +
                (f"💀 {self._name(g, killed)} شب گذشته حذف شد."
                 if killed else "🎉 امشب کسی حذف نشد!"))

        winner = self._check_winner(g)
        if winner:
            st["phase"] = "end"
            st["winner"] = winner
            g.finished = True
            g.result = "win" if winner == CITY else "loss"
            roles = "، ".join(f"{self._name(g, u)}: {ROLE_FA[r]}"
                              for u, r in st["roles"].items())
            head += f"\n\n🏁 <b>پایان!</b> {TEAM_FA[MAFIA if winner == 'mafia' else CITY]} برد.\n{roles}"
            return head, events

        st["phase"] = "day"
        st["votes"] = {}
        head += "\n\n🗳 رأی‌گیری روز: چه کسی باید حذف شود؟"
        return head, events

    # ── روز و رأی ────────────────────────────────────────────────────────────
    def vote(self, g: Game, uid: int, target: int | None) -> tuple[bool, str]:
        st = g.state
        if st["phase"] != "day":
            return False, "الان وقت رأی نیست."
        if not st["alive"].get(uid):
            return False, "تو حذف شده‌ای."
        if target is not None and not st["alive"].get(target):
            return False, "این بازیکن حذف شده است."
        if target == uid:
            return False, "به خودت رأی نده."
        st["votes"][uid] = target
        return True, "رأی ثبت شد."

    def resolve_vote(self, g: Game) -> tuple[str, bool]:
        """نتیجه‌ی رأی‌گیری. خروجی: (متن, آیا بازی تمام شد)"""
        st = g.state
        if st["phase"] != "day":
            return "الان وقت رأی نیست.", False
        tally: dict[int | None, int] = {}
        for tgt in st["votes"].values():
            tally[tgt] = tally.get(tgt, 0) + 1
        if not tally:
            return "کسی رأی نداد؛ شب می‌شود.", False
        alive = self._alive(g)
        need = len(alive) // 2 + 1
        top = max(tally.values())
        winners = [t for t, c in tally.items() if c == top]
        if len(winners) != 1 or top < need:
            st["phase"] = "night"
            st["day"] += 1
            st["night"] = {}
            st["votes"] = {}
            return (f"🗳 رأی‌گیری بی‌نتیجه ماند (بیشترین {top} از {need} لازم).\n"
                    f"🌙 شب {st['day']} شروع شد."), False

        out = winners[0]
        if out is None:
            st["phase"] = "night"
            st["day"] += 1
            st["night"] = {}
            st["votes"] = {}
            return "اکثریت رأی به «حذف نکردن» داد.\n🌙 شب بعدی شروع شد.", False

        st["alive"][out] = False
        text = f"🗳 {self._name(g, out)} با {top} رأی حذف شد."
        winner = self._check_winner(g)
        if winner:
            st["phase"] = "end"
            st["winner"] = winner
            g.finished = True
            g.result = "win" if winner == CITY else "loss"
            roles = "، ".join(f"{self._name(g, u)}: {ROLE_FA[r]}"
                              for u, r in st["roles"].items())
            text += f"\n\n🏁 <b>پایان!</b> {TEAM_FA[MAFIA if winner == 'mafia' else CITY]} برد.\n{roles}"
            return text, True
        st["phase"] = "night"
        st["day"] += 1
        st["night"] = {}
        st["votes"] = {}
        text += f"\n🌙 شب {st['day']} شروع شد."
        return text, False

    def _check_winner(self, g: Game) -> str | None:
        alive = self._alive(g)
        mafia = self._alive_mafia(g)
        if not mafia:
            return CITY
        if len(mafia) >= len(alive) - len(mafia):
            return "mafia"
        return None

    # ── رندر عمومی ───────────────────────────────────────────────────────────
    def render(self, g: Game) -> tuple[str, list[list[tuple[str, str]]]]:
        st = g.state
        if st["phase"] == "lobby":
            names = "\n".join(f"{i + 1}. {self._name(g, u)}" for i, u in enumerate(st["order"]))
            text = (f"🎭 <b>لابی مافیا</b> ({len(st['order'])}/{self.max_players})\n"
                    f"{names or 'هنوز کسی نیست.'}\n\n"
                    f"حداقل {self.min_players} بازیکن لازم است.")
            rows: list[list[tuple[str, str]]] = [[("✋ پیوستن", "mafia:join")]]
            if len(st["order"]) >= self.min_players:
                rows.insert(0, [("▶️ شروع", "mafia:start")])
            rows.append([("❌ لغو", "mafia:cancel")])
            return text, rows

        alive = self._alive(g)
        if st["phase"] == "end":
            return (f"🏁 مافیا تمام شد — {TEAM_FA[MAFIA if st['winner'] == 'mafia' else CITY]} برد.\n"
                    + "\n".join(st["log"]),
                    [[("🔁 بازی جدید", "mafia:new")], [("🏠 منو", "menu:games")]])

        if st["phase"] == "night":
            rows = [[(self._name(g, u)[:16], f"mafia:night:{u}")] for u in alive]
            return (f"🌙 <b>شب {st['day']}</b>\nبازیکنان زنده: "
                    f"{', '.join(self._name(g, u) for u in alive)}\n\n"
                    f"مافیا/دکتر/کارآگاه از پیام خصوصی یا دکمه انتخاب کنند."
                    f"\n\n" + "\n".join(st["log"][-3:])), rows

        rows = [[(self._name(g, u)[:16], f"mafia:vote:{u}")] for u in alive]
        rows.append([("🤷 رأی نمی‌دهم", "mafia:vote:0")])
        return (f"☀️ <b>روز {st['day']}</b>\nزنده‌ها: "
                f"{', '.join(self._name(g, u) for u in alive)}\n"
                f"آرای ثبت‌شده: {len(st['votes'])}/{len(alive)}\n\n"
                + "\n".join(st["log"][-3:])), rows

    def move(self, g: Game, uid: int, payload: str) -> tuple[bool, str]:
        """حرکت از دکمه‌های چت عمومی (بدون نقش‌دهی)."""
        cmd = payload.replace("mafia:", "")
        if cmd == "join":
            ok, msg, _ev = self.join(g, uid)
            return ok, msg
        if cmd == "cancel":
            g.finished = True
            return True, "لغو شد."
        return False, "از دکمه‌های پیام خصوصی استفاده کن."


