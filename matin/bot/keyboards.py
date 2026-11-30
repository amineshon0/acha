# -*- coding: utf-8 -*-
"""همه‌ی کیبوردهای ربات فرانسوی — یک‌جا و دسته‌بندی‌شده."""
from __future__ import annotations

from typing import Iterable

from aiogram.types import InlineKeyboardButton as B
from aiogram.types import InlineKeyboardMarkup as KB

from core import settings as S

Row = list[tuple[str, str]]


def kb(rows: Iterable[Row]) -> KB:
    return KB(inline_keyboard=[[B(text=t, callback_data=d) for t, d in row] for row in rows])


HOME: Row = [("🏠 منوی اصلی", "home")]

CATEGORIES: list[tuple[str, str, str]] = [
    ("A", "⌨️ تایپینگ و اکشن جعلی", "cat:A"),
    ("B", "✍️ نوشتن آرام", "cat:B"),
    ("C", "🎭 متن: ایموجی، تصحیح، ترجمه، سبک", "cat:C"),
    ("D", "🎮 بازی", "cat:D"),
    ("E", "👤 پروفایل", "cat:E"),
    ("F", "🖼 عکس و استیکر", "cat:F"),
    ("G", "🛡 گروه", "cat:G"),
    ("H", "🧠 آرشیو و جستجو", "cat:H"),
    ("I", "🧰 ابزار", "cat:I"),
    ("J", "🔒 حریم خصوصی", "cat:J"),
    ("K", "⚙️ تنظیمات و شخصی‌سازی", "cat:K"),
    ("L", "🎁 قابلیت‌های تازه", "cat:L"),
]


def home(connected: bool, username: str = "") -> KB:
    rows: list[Row] = []
    for _code, label, data in CATEGORIES:
        rows.append([(label, data)])
    if connected:
        rows.append([("🔌 قطع اتصال", "acc:disconnect"), ("♻️ وضعیت", "acc:info")])
    else:
        rows.append([("🔗 اتصال اکانت", "acc:connect")])
    rows.append([("📊 امتیازهای من", "scores")])
    return kb(rows)


def no_account() -> KB:
    return kb([[("🔗 اتصال اکانت", "acc:connect")], [("🏠 منو", "home")]])


# ── A: اکشن‌های جعلی ────────────────────────────────────────────────────────
ACTIONS: list[tuple[str, str, str]] = [
    ("در حال نوشتن ⌨️", "typing", "۶۰ ثانیه"),
    ("ضبط ویس 🎙", "voice", "۶۰ ثانیه"),
    ("ضبط ویدیو 🎥", "video", "۳۰ ثانیه"),
    ("ویدیو گرد ⭕", "round", "۳۰ ثانیه"),
    ("ارسال عکس 🖼", "photo", "۳۰ ثانیه"),
    ("ارسال فایل 📎", "document", "۳۰ ثانیه"),
    ("انتخاب استیکر 😀", "sticker", "۳۰ ثانیه"),
    ("انتخاب موقعیت 📍", "location", "۳۰ ثانیه"),
    ("انتخاب مخاطب 👤", "contact", "۳۰ ثانیه"),
    ("در حال بازی 🎮", "game", "۳۰ ثانیه"),
    ("صحبت در ویس‌چت 🎤", "speaking", "۶۰ ثانیه"),
    ("ایمپورت تاریخچه 📊", "import", "۳۰ ثانیه"),
]


def fake_menu() -> KB:
    rows: list[Row] = []
    for i in range(0, len(ACTIONS), 2):
        rows.append([(ACTIONS[i][0], f"fake:{ACTIONS[i][1]}")] +
                    ([(ACTIONS[i + 1][0], f"fake:{ACTIONS[i + 1][1]}")] if i + 1 < len(ACTIONS) else []))
    rows.append([("⏱ مدت پیش‌فرض", "set:fake.duration:+1")])
    rows.append([("🛑 توقف همه", "gimmick:stop")] + HOME)
    return kb(rows)


# ── D: بازی ────────────────────────────────────────────────────────────────
def games_menu() -> KB:
    return kb([
        [("❌⭕ دوز با ربات", "game:ttt:ai"), ("❌⭕ دوز دو نفره", "game:ttt:duo")],
        [("🟩 وردل فارسی", "game:wordle"), ("🎯 حدس عدد", "game:guess")],
        [("🏰 دانجن‌کرالر", "game:dungeon"), ("🐺 مافیا", "game:mafia")],
        HOME,
    ])


# ── K: تنظیمات ─────────────────────────────────────────────────────────────
GROUP_TITLES = {
    "typing": "⌨️ تایپینگ",
    "words": "✍️ کلمه‌به‌کلمه",
    "fake": "🎭 اکشن جعلی",
    "text": "🎭 متن",
    "profile": "👤 پروفایل",
    "general": "⚙️ عمومی",
}


def settings_menu(prefix: str | None = None) -> KB:
    rows: list[Row] = []
    if prefix is None:
        for grp, title in GROUP_TITLES.items():
            rows.append([(title, f"setg:{grp}")])
        rows.append([("🔄 بازگشت به پیش‌فرض", "setg:reset")])
        rows.append(HOME)
        return kb(rows)

    rows.append([(f"— {GROUP_TITLES.get(prefix, prefix)} —", "setg:none")])
    for key, spec in S.FIELDS.items():
        if not key.startswith(prefix + "."):
            continue
        default = spec[0]
        if isinstance(default, str):
            if key == "text.emoji_mode":
                rows.append([(f"🔄 حالت ایموجی", f"set:{key}:cycle")])
            else:
                rows.append([(f"ℹ️ {key.split('.')[1]}", "setg:none")])
            continue
        if isinstance(default, bool):
            rows.append([(f"{key.split('.')[1]}", f"set:{key}:toggle")])
        else:
            rows.append([(f"➖ {key.split('.')[1]}", f"set:{key}:-1"),
                         (f"➕ {key.split('.')[1]}", f"set:{key}:+1")])
    rows.append([("⬅️ دسته‌ها", "setg:")] + HOME)
    return kb(rows)


# ── لیست چت‌ها (بدون آی‌دی زدن) ────────────────────────────────────────────
def chat_picker(items: list[dict], action: str) -> KB:
    rows: list[Row] = []
    for it in items[:10]:
        icon = "👥" if it["is_group"] else ("📢" if not it["is_user"] else "👤")
        name = (it["name"] or "")[:28]
        rows.append([(f"{icon} {name}", f"pick:{action}:{it['id']}")])
    rows.append([("⬅️ بازگشت", "cat:A")])
    return kb(rows)


def back(cat: str = "home") -> KB:
    return kb([[("⬅️ بازگشت", cat)]])


# ── G: مدیریت گروه ─────────────────────────────────────────────────────────
def group_menu(chat_title: str = "", on: dict | None = None, locks: list | None = None) -> KB:
    on = on or {}
    locks = locks or []

    def mark(k: str) -> str:
        return "✅" if on.get(k) else "❌"

    rows: list[Row] = [
        [(f"{mark('antilink')} ضدلینک", "gset:antilink"),
         (f"{mark('antiforward')} ضدفوروارد", "gset:antiforward")],
        [(f"{mark('antibot')} ضدر بات", "gset:antibot"),
         (f"{mark('welcome')} خوش‌آمد", "gset:welcome")],
        [("🌊 ضدفلود", "setgflood:-1"), ("⏱ پنجره", "setgflood:+1")],
        [("✍️ سقف اخطار", "setgwarn:-1"), ("⚖️ نوع مجازات", "gset:warn_action")],
        [(f"{mark('captcha')} 🧩 کپچای ورودی", "gset:captcha"),
         ("🌐 بن فدرالی", "fed:list")],
        [("👀 گزارش تایپ‌کننده‌ها", "gset:typing_watch"),
         ("⛔ اجرای بن فدرالی", "gset:fed_enforce")],
    ]
    lock_rows: list[Row] = []
    for i in range(0, len(GROUP_LOCKS), 3):
        row: Row = []
        for name, label in GROUP_LOCKS[i:i + 3]:
            row.append((("🔒 " if name in locks else "🔓 ") + label, f"glock:{name}"))
        lock_rows.append(row)
    rows.extend(lock_rows)
    rows.append([("⬅️ انتخاب گروه دیگر", "grp:pick"), ("🏠 منو", "home")])
    return kb(rows)


GROUP_LOCKS = [("media", "رسانه"), ("sticker", "استیکر"), ("gif", "گیف"),
               ("link", "لینک"), ("forward", "فوروارد"), ("voice", "ویس"),
               ("video", "ویدیو"), ("photo", "عکس"), ("bot", "ربات")]


# ── L: قابلیت‌های تازه ─────────────────────────────────────────────────────
EFFECT_EMOJIS = ["🎉", "🔥", "❤️", "👍", "💩", "🎊", "🎈", "🎆"]


def effects_menu() -> KB:
    row: Row = [(e, f"eff:{e}") for e in EFFECT_EMOJIS[:4]]
    row2: Row = [(e, f"eff:{e}") for e in EFFECT_EMOJIS[4:]]
    return kb([row, row2,
               [("🙈 اسپویلر", "spoil"), ("🖋 درافت زنده", "draft")],
               [("📸 استوری", "story"), ("ℹ️ ری‌اکشن", "react_info")],
               [("💫 استارز و گیفت", "stars:show")],
               [("✨ انیمیشن تمام‌صفحه‌ی ایموجی", "anim:info")],
               HOME])


# ── I: ابزارها ─────────────────────────────────────────────────────────────
def tools_menu() -> KB:
    return kb([
        [("🧮 ماشین‌حساب", "tool:calc"), ("🔳 ساخت QR", "tool:qr")],
        [("📄 اطلاعات PDF", "tool:pdf"), ("🔤 OCR عکس", "tool:ocr")],
        [("🤖 پرسش از AI", "tool:ask"), ("🧾 خلاصه‌سازی متن", "tool:sum")],
        [("🏓 پینگ", "tool:ping"), ("🕐 ساعت", "tool:time")],
        [("🔗 کوتاه‌کردن لینک", "tool:short"), ("📋 پیست‌بین", "tool:paste")],
        HOME])


# ── J: حریم خصوصی ──────────────────────────────────────────────────────────
def privacy_menu() -> KB:
    return kb([
        [("🚫 مدیریت چت‌های مسدود", "bl:list")],
        [("🌐 لیست بن فدرالی", "fed:list")],
        [("🗑 حذف کامل داده‌های من", "purge:ask")],
        [("🚨 Panic — توقف همه", "panic")],
        [("🔌 قطع اتصال اکانت", "acc:disconnect")],
        HOME])


# ── E: پروفایل ─────────────────────────────────────────────────────────────
POSTER_COLORS_FA = ["شب", "اقیانوس", "جنگل", "غروب", "زغال", "طلایی"]


def profile_menu(clock: bool = False) -> KB:
    return kb([
        [("🕒 ساخت عکس با ساعت", "prof:clock")],
        [(("✅" if clock else "❌") + " ساعت روی پروفایل", "prof:toggle_clock")],
        [("📝 قالب بیو", "prof:bio"), ("🔁 چرخش عکس", "prof:rotate")],
        [("🔢 عکس شمارنده", "prof:poster"), ("🎨 عکس رنگی", "prof:color")],
        [("🎭 کلون پروفایل", "prof:clone"), ("↩️ بازگشت", "prof:revert")],
        HOME])
