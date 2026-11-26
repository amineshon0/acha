# -*- coding: utf-8 -*-
"""کپچا (ضد ربات/ضد اسپم ورودی) و بن فدرالی.

کپچا: کاربر تازه‌وارد باید در ۹۰ ثانیه یک سؤال ساده را حل کند، وگرنه اخراج می‌شود.
فدرال: لیست بن مشترک بین گروه‌های یک مدیر — یک‌جا بن، همه‌جا بن.
"""
from __future__ import annotations

import random
import time
from dataclasses import dataclass, field
from typing import Any, Literal

from core.db import db

CaptchaResult = Literal["ok", "wrong", "expired", "not_found"]
KINDS = ("math", "emoji", "button")


@dataclass
class Captcha:
    chat_id: int
    user_id: int
    kind: str
    answer: str
    created: float
    ttl: int = 90
    attempts: int = 0
    options: list[tuple[str, str]] = field(default_factory=list)

    def expired(self, now: float | None = None) -> bool:
        return (now or time.time()) - self.created > self.ttl


EMOJI_QUESTIONS = [
    ("کدام یکی گربه است؟", "🐱", ["🐱", "🐶", "🐭"]),
    ("کدام یکی سیب است؟", "🍎", ["🍎", "🍌", "🍇"]),
    ("کدام یکی ماشین است؟", "🚗", ["🚗", "✈️", "🚲"]),
    ("کدام یکی ماه است؟", "🌙", ["🌙", "☀️", "⭐"]),
]


class CaptchaManager:
    def __init__(self) -> None:
        self.pending: dict[tuple[int, int], Captcha] = {}

    def new(self, chat_id: int, user_id: int, kind: str = "random",
            ttl: int = 90, now: float | None = None,
            rng: random.Random | None = None) -> Captcha:
        rng = rng or random.Random()
        kind = rng.choice(KINDS) if kind == "random" else kind
        if kind == "math":
            a, b = rng.randint(2, 9), rng.randint(2, 9)
            answer = str(a + b)
            text = f"🧮 {a} + {b} = ?"
            wrongs = [str(int(answer) + rng.choice([-2, -1, 1, 2, 3])) for _ in range(2)]
            options = [(answer, f"cap:{answer}")] + [(w, f"cap:{w}") for w in set(wrongs)]
        elif kind == "emoji":
            q, answer, choices = rng.choice(EMOJI_QUESTIONS)
            text = q
            options = [(c, f"cap:{c}") for c in choices]
        else:
            answer = "✅"
            text = "برای تأیید، دکمه‌ی زیر را بزن."
            options = [("✅ من ربات نیستم", "cap:✅")]

        rng.shuffle(options)
        cap = Captcha(chat_id=chat_id, user_id=user_id, kind=kind, answer=answer,
                      created=now or time.time(), ttl=ttl, options=options)
        self.pending[(chat_id, user_id)] = cap
        return cap

    def check(self, chat_id: int, user_id: int, payload: str,
              now: float | None = None) -> tuple[CaptchaResult, Captcha | None]:
        cap = self.pending.get((chat_id, user_id))
        if not cap:
            return "not_found", None
        if cap.expired(now):
            self.pending.pop((chat_id, user_id), None)
            return "expired", cap
        value = payload.replace("cap:", "").strip()
        if value == cap.answer:
            self.pending.pop((chat_id, user_id), None)
            return "ok", cap
        cap.attempts += 1
        if cap.attempts >= 3:
            self.pending.pop((chat_id, user_id), None)
            return "expired", cap
        return "wrong", cap

    def expired_now(self, now: float | None = None) -> list[Captcha]:
        now = now or time.time()
        dead = [c for c in self.pending.values() if c.expired(now)]
        for c in dead:
            self.pending.pop((c.chat_id, c.user_id), None)
        return dead

    def prompt(self, cap: Captcha, name: str = "") -> str:
        return (f"👋 {name}، خوش آمدی!\n\n{self.question(cap)}\n\n"
                f"⏳ {cap.ttl} ثانیه فرصت داری، وگرنه اخراج می‌شوی.")

    @staticmethod
    def question(cap: Captcha) -> str:
        if cap.kind == "math":
            return "برای تأیید، حاصل جمع را انتخاب کن:"
        if cap.kind == "emoji":
            return "برای تأیید، پاسخ درست را انتخاب کن:"
        return "برای تأیید دکمه را بزن:"


# ── بن فدرالی ───────────────────────────────────────────────────────────────
async def fed_ban(uid: int, user_id: int, reason: str = "") -> None:
    await db.fed_ban(uid, user_id, reason)


async def fed_unban(uid: int, user_id: int) -> None:
    await db.fed_unban(uid, user_id)


async def fed_check(uid: int, user_id: int) -> bool:
    return await db.fed_is_banned(uid, user_id)


async def fed_list(uid: int, limit: int = 30) -> list[dict[str, Any]]:
    return await db.fed_list(uid, limit)


def fed_summary(rows: list[dict[str, Any]]) -> str:
    if not rows:
        return "🕊 لیست فدرال خالی است."
    lines = [f"⛔ {r['user_id']}" + (f" — {r['reason']}" if r.get("reason") else "")
             for r in rows]
    return f"🌐 <b>بن فدرالی</b> ({len(rows)} نفر)\n" + "\n".join(lines)
