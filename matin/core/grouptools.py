# -*- coding: utf-8 -*-
"""مدیریت گروه — منطق خالص و تست‌پذیر (بدون وابستگی به تلگرام).

هر «تصمیم» یک تابع خالص است، پس می‌شود دقیق تستش کرد؛ ورکر فقط اجرا می‌کند.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Literal

ActionKind = Literal["delete", "warn", "mute", "ban", "kick", "log", "reply", "allow"]

DEFAULTS: dict[str, Any] = {
    "enabled": True,
    "welcome": False,
    "welcome_text": "سلام {name}! 👋\nخوش آمدی به {chat}.",
    "welcome_buttons": "",
    "goodbye": False,
    "goodbye_text": "خداحافظ {name} 👋",
    "antilink": False,
    "antiforward": False,
    "antibot": False,
    "captcha": False,        # کپچای ورودی (توسط یوزربات اجرا می‌شود)
    "fed_enforce": False,    # اخراج خودکار اعضای بن‌شده در فدرال
    "typing_watch": False,   # گزارش «چه کسی دارد تایپ می‌کند»
    "antiflood": 0,          # ۰ = خاموش، وگرنه تعداد پیام در پنجره
    "flood_window": 10,      # ثانیه
    "warn_limit": 3,
    "warn_action": "mute",   # mute | ban | kick
    "night_start": 0,        # ۰ = خاموش
    "night_end": 0,
    "log_chat": 0,
    "locks": [],             # media|sticker|gif|forward|link|voice|video|photo|bot|username
}

LOCK_LABELS = {
    "media": "همه‌ی رسانه‌ها", "sticker": "استیکر", "gif": "گیف",
    "forward": "فوروارد", "link": "لینک", "voice": "ویس",
    "video": "ویدیو", "photo": "عکس", "bot": "ربات", "username": "منشن/یوزرنیم",
}
WARN_ACTIONS = {"mute": "سکوت", "ban": "بن", "kick": "اخراج"}

CAPTIONS = {
    "antilink": "🔗 لینک ممنوع است.",
    "antiforward": "↪️ فوروارد ممنوع است.",
    "antibot": "🤖 ربات‌ها مجاز نیستند.",
    "afk": "💤 مدیر در دسترس نیست؛ بعداً جواب می‌دهد.",
}


@dataclass
class Action:
    kind: ActionKind
    reason: str = ""
    text: str = ""
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass
class MsgMeta:
    """هر چیزی که برای تصمیم‌گیری لازم است (از رویداد تلگرام پر می‌شود)."""
    text: str = ""
    kind: str = "text"            # text|photo|video|voice|sticker|gif|document
    is_forward: bool = False
    is_bot: bool = False
    has_link: bool = False
    has_username: bool = False
    sender_id: int = 0
    sender_username: str = ""
    sender_name: str = ""
    is_admin: bool = False
    is_service: bool = False


def cfg_with_defaults(raw: dict[str, Any] | None) -> dict[str, Any]:
    out = dict(DEFAULTS)
    if raw:
        out.update({k: v for k, v in raw.items() if k in DEFAULTS})
        if not isinstance(out.get("locks"), list):
            out["locks"] = []
    return out


class RateTracker:
    """شمارش پیام در پنجره‌ی زمانی (برای antiflood) — ساعت تزریق‌شدنی برای تست."""

    def __init__(self) -> None:
        self.hits: dict[tuple[int, int], list[float]] = {}

    def hit(self, chat_id: int, user_id: int, now: float | None = None) -> int:
        now = time.time() if now is None else now
        key = (chat_id, user_id)
        arr = [t for t in self.hits.get(key, []) if now - t <= 60]
        arr.append(now)
        self.hits[key] = arr
        return len(arr)

    def count(self, chat_id: int, user_id: int, window: float,
              now: float | None = None) -> int:
        now = time.time() if now is None else now
        return len([t for t in self.hits.get((chat_id, user_id), []) if now - t <= window])

    def clear(self, chat_id: int, user_id: int) -> None:
        self.hits.pop((chat_id, user_id), None)


def in_night(cfg: dict[str, Any], hour: int) -> bool:
    s, e = int(cfg.get("night_start", 0)), int(cfg.get("night_end", 0))
    if not s and not e:
        return False
    if s == e:
        return False
    if s < e:
        return s <= hour < e
    return hour >= s or hour < e          # پنجره‌ی شبانه که از نیمه‌شب می‌گذرد


def render_welcome(template: str, meta: MsgMeta, chat_title: str = "") -> str:
    name = meta.sender_name or meta.sender_username or "دوست عزیز"
    return (template.replace("{name}", name)
                    .replace("{username}", meta.sender_username)
                    .replace("{id}", str(meta.sender_id))
                    .replace("{chat}", chat_title)
                    .replace("{mention}", f"[{name}](tg://user?id={meta.sender_id})"))


def check(cfg: dict[str, Any], meta: MsgMeta, rate: RateTracker | None = None,
          chat_id: int = 0, now: float | None = None) -> list[Action]:
    """تصمیم می‌گیرد چه کاری با این پیام بکنیم."""
    if not cfg.get("enabled", True) or meta.is_service:
        return [Action("allow")]
    if meta.is_admin:                      # مدیران همیشه معاف
        return [Action("allow")]

    actions: list[Action] = []
    locks = set(cfg.get("locks") or [])

    if meta.is_bot and (cfg.get("antibot") or "bot" in locks):
        actions.append(Action("delete", "antibot", CAPTIONS["antibot"]))
        actions.append(Action("kick", "antibot"))
        return actions

    if meta.has_link and (cfg.get("antilink") or "link" in locks):
        actions.append(Action("delete", "antilink", CAPTIONS["antilink"]))
        actions.append(Action("warn", "antilink"))

    if meta.is_forward and (cfg.get("antiforward") or "forward" in locks):
        actions.append(Action("delete", "antiforward", CAPTIONS["antiforward"]))

    kind = meta.kind
    if kind in ("photo", "video", "voice", "sticker", "gif", "document"):
        generic = "media"
        if generic in locks or kind in locks:
            actions.append(Action("delete", f"lock:{kind}",
                                  f"🔒 ارسال {LOCK_LABELS.get(kind, kind)} ممنوع است."))

    if meta.has_username and "username" in locks:
        actions.append(Action("delete", "lock:username", "🔒 منشن ممنوع است."))

    limit = int(cfg.get("antiflood") or 0)
    if limit and rate is not None:
        n = rate.count(chat_id, meta.sender_id, float(cfg.get("flood_window", 10)), now)
        if n >= limit:
            actions.append(Action("delete", "antiflood", "🌊 آرام‌تر! زیاد پیام می‌دهی."))
            actions.append(Action("warn", "antiflood"))

    if not actions:
        actions.append(Action("allow"))
    if cfg.get("log_chat"):
        actions.append(Action("log", "event", extra={"chat": cfg["log_chat"]}))
    return actions


def warn_outcome(cfg: dict[str, Any], new_count: int) -> Action | None:
    """وقتی تعداد اخطارها به سقف رسید چه کنیم؟"""
    if new_count < int(cfg.get("warn_limit", 3)):
        return None
    act = cfg.get("warn_action", "mute")
    label = WARN_ACTIONS.get(act, act)
    return Action(act, "warn_limit", f"⛔ به سقف اخطار رسیدی → {label}")


def toggle_lock(cfg: dict[str, Any], name: str) -> dict[str, Any]:
    locks = list(cfg.get("locks") or [])
    if name in locks:
        locks.remove(name)
    else:
        if name not in LOCK_LABELS:
            raise KeyError(name)
        locks.append(name)
    out = dict(cfg)
    out["locks"] = locks
    return out
