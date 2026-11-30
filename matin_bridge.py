#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""🧩 پلِ «فرانسوی» — کدِ پروژهٔ فرانسوی را داخل همین ربات اجرا می‌کند.

ایده: به‌جای بازنویسی، همان ماژول‌های خالصِ پروژهٔ فرانسوی
(`core/texttools.py`, `core/games/*`, `core/media.py`, `core/extras.py`, `core/gifts.py`)
مستقیم import می‌شوند و از دکمه‌های ربات ما صدا زده می‌شوند.

قاعده: هیچ import ای ربات را نمی‌شکند. هر ماژول که نشد، در `STATUS` می‌نشیند و
دکمه‌اش صادقانه «نیاز به نصب X» می‌دهد.
"""
from __future__ import annotations

import asyncio
import os
import re
import sys
import time
from pathlib import Path

MATIN_DIR = Path(__file__).resolve().parent / "matin"
DOCS = ("README.md", "FEATURES.md", "HANDOFF-AI-PROMPT.md", "SOURCE-BUNDLE.md")
STATUS: dict[str, str] = {}          # نام ماژول → "ok" | "missing: <mod>"
_MODS: dict[str, object] = {}

# ── بارگذاری ──────────────────────────────────────────────────────────────
def _ensure_path():
    p = str(MATIN_DIR)
    if MATIN_DIR.is_dir() and p not in sys.path:
        sys.path.insert(0, p)


def _load(name: str, modpath: str):
    _ensure_path()
    try:
        import importlib
        m = importlib.import_module(modpath)
        STATUS[name] = "ok"
        _MODS[name] = m
        return m
    except Exception as ex:
        STATUS[name] = f"missing: {type(ex).__name__}: {str(ex)[:60]}"
        _MODS[name] = None
        return None


_loaded = False


def load():
    """یک‌بار همهٔ ماژول‌های قابل‌استفاده را می‌آورد."""
    global _loaded
    if _loaded:
        return STATUS
    _loaded = True
    _load("texttools", "core.texttools")
    _load("games", "core.games")
    _load("dungeon", "core.games.dungeon")
    _load("mafia", "core.games.mafia")
    _load("media", "core.media")
    _load("extras", "core.extras")
    _load("gifts", "core.gifts")
    _load("profile", "core.profile")
    return STATUS


def mod(name: str):
    load()
    return _MODS.get(name)


def ready(name: str) -> bool:
    load()
    return STATUS.get(name) == "ok"


def summary_line() -> str:
    load()
    ok = sum(1 for v in STATUS.values() if v == "ok")
    bad = [k for k, v in STATUS.items() if v != "ok"]
    out = f"🧩 فرانسوی: {ok}/{len(STATUS)} ماژول آماده"
    if bad:
        out += "\n⚠️ نصب‌نشده/ناقص: " + ", ".join(bad)
    return out


# ── متن (texttools) ───────────────────────────────────────────────────────
def txt_summarize(text: str, n: int = 3) -> str:
    t = mod("texttools")
    if not t:
        return "⛔ ماژول متنِ فرانسوی بارگذاری نشد."
    try:
        out = t.summarize(text or "", max_sentences=max(1, min(6, int(n))))
        return out or "چیزی برای خلاصه‌کردن پیدا نشد."
    except Exception as ex:
        return f"⚠️ خطای خلاصه‌سازی: {type(ex).__name__}: {str(ex)[:80]}"


def txt_keywords(text: str, n: int = 8) -> list[str]:
    t = mod("texttools")
    if not t:
        return []
    try:
        return list(t.keywords(text or "", n=int(n)) or [])
    except Exception:
        return []


def txt_fix(text: str):
    """(متن اصلاح‌شده, تعداد تغییرات) — ي/ك عربی، فاصله‌ها، تکرار حروف"""
    t = mod("texttools")
    if not t:
        return (text, 0)
    try:
        fixed, fixes = t.autocorrect(text or "")
        return (fixed, len(fixes or []))
    except Exception:
        return (text, 0)


def txt_norm(text: str) -> str:
    t = mod("texttools")
    if not t:
        return text
    try:
        return t.normalize_fa(text or "")
    except Exception:
        return text


def txt_style(text: str, style: str = "formal") -> str:
    t = mod("texttools")
    if not t:
        return text
    try:
        return t.restyle(text or "", style=style)
    except Exception:
        return text


def txt_emoji(text: str, density: float = 0.35) -> str:
    t = mod("texttools")
    if not t:
        return text
    try:
        return t.emojify(text or "", density=density)
    except Exception:
        return text


def txt_stats(text: str) -> dict:
    t = mod("texttools")
    if not t:
        return {}
    try:
        return dict(t.stats(text or ""))
    except Exception:
        return {}


def txt_lang(text: str) -> str:
    t = mod("texttools")
    if not t:
        return "?"
    try:
        return str(t.detect_lang(text or ""))
    except Exception:
        return "?"


# ── بازی‌ها (games) ───────────────────────────────────────────────────────
GAME_TITLES = {
    "dodge": "دوز", "dungeon": "دانجن‌کرالر", "wordle": "وردل",
    "guess": "حدس عدد", "mafia": "مافیا",
}


def _game_obj(kind: str):
    g = mod("games")
    if not g:
        return None
    table = {
        "dodge": getattr(g, "TicTacToe", None),
        "wordle": getattr(g, "Wordle", None),
        "guess": getattr(g, "GuessNumber", None),
    }
    if kind == "dungeon":
        d = mod("dungeon")
        cls = getattr(d, "Dungeon", None) if d else None
    elif kind == "mafia":
        m = mod("mafia")
        cls = getattr(m, "Mafia", None) if m else None
    else:
        cls = table.get(kind)
    if not cls:
        return None
    try:
        inst = cls()
        return inst
    except Exception:
        return None


def game_new(kind: str, chat_key: str, owner: int, seed=None):
    obj = _game_obj(kind)
    if not obj:
        return None
    try:
        if seed is None:
            return obj.new(chat_key, owner)
        return obj.new(chat_key, owner, seed=seed)
    except TypeError:
        try:
            return obj.new(chat_key, owner)
        except Exception:
            return None
    except Exception:
        return None


_TAG_RE = re.compile(r"</?(?:b|i|u|s|code|pre|a|strong|em|blockquote|tg-spoiler)[^>]*>")


def strip_html(t: str) -> str:
    """فرانسوی HTML تلگرام می‌دهد، ربات ما مارک‌داون — تگ‌ها حذف می‌شوند."""
    t = _TAG_RE.sub("", str(t or ""))
    return (t.replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")
             .replace("&quot;", '"').replace("&#39;", "'"))


def game_render(kind: str, g):
    obj = _game_obj(kind)
    if not obj or g is None:
        return ("⛔ این بازی بارگذاری نشد.", [])
    try:
        txt, kb = obj.render(g)
        return (strip_html(str(txt)), kb or [])
    except Exception as ex:
        return (f"⚠️ خطای بازی: {type(ex).__name__}: {str(ex)[:70]}", [])


def game_move(kind: str, g, uid: int, payload: str):
    obj = _game_obj(kind)
    if not obj or g is None:
        return (False, "⛔ این بازی بارگذاری نشد.")
    try:
        return obj.move(g, int(uid), str(payload))
    except Exception as ex:
        return (False, f"⚠️ حرکت نامعتبر: {type(ex).__name__}: {str(ex)[:70]}")


# ── فهرست قابلیت‌های فرانسوی (از FEATURES.md) ────────────────────────────────
_CAT_RE = re.compile(r"^##\s+([A-Z])\s+—\s+(.+?)\s*\((.+?)\)\s*$")
_ITEM_RE = re.compile(r"^\|\s*\**([A-Z]\d+)\**\s*\|\s*(.+?)\s*\|\s*(\S+)\s*")
_feat_cache = None


def features():
    """[{'code','title','cat','cat_title','status'}] — از فایل FEATURES.md خود فرانسوی"""
    global _feat_cache
    if _feat_cache is not None:
        return _feat_cache
    out = []
    p = MATIN_DIR / "FEATURES.md"
    try:
        cur, curtitle = "", ""
        for line in p.read_text(encoding="utf-8").splitlines():
            m = _CAT_RE.match(line.strip())
            if m:
                cur, curtitle = m.group(1), m.group(2).strip()
                continue
            m = _ITEM_RE.match(line.strip())
            if m and cur:
                out.append({"code": m.group(1), "title": m.group(2).replace("**", ""),
                            "cat": cur, "cat_title": curtitle, "status": m.group(3)})
    except Exception:
        pass
    _feat_cache = out
    return out


def features_stats() -> dict:
    f = features()
    ok = sum(1 for x in f if x["status"] == "✅")
    key = sum(1 for x in f if x["status"] == "🔑")
    part = sum(1 for x in f if x["status"] not in ("✅", "🔑"))
    return {"total": len(f), "ok": ok, "key": key, "part": part}


def features_page(page: int = 0, per: int = 10):
    f = features()
    pages = max((len(f) - 1) // per + 1, 1)
    page = max(0, min(int(page), pages - 1))
    return (f[page * per:(page + 1) * per], page, pages)


def feature_categories():
    seen = {}
    for x in features():
        seen.setdefault(x["cat"], x["cat_title"])
    return seen


# ── اسناد ────────────────────────────────────────────────────────────────
def doc(name: str, limit: int = 3200) -> str:
    if name not in DOCS:
        return "⛔ سند نامعتبر."
    try:
        t = (MATIN_DIR / name).read_text(encoding="utf-8")
    except Exception:
        return "⛔ این فایل پیدا نشد."
    return t[:limit]


# ── 🖼 ابزارهای عکس (core.media) — بخشی از خودِ ربات ──────────────────────
# key → (برچسب فارسی، نیاز به متنِ همراه؟)
IMG_TOOLS: dict[str, tuple[str, bool]] = {
    "sticker":  ("🧸 استیکر ۵۱۲×۵۱۲", False),
    "square":   ("⏹ مربع‌کردن عکس", False),
    "thumb":    ("🪶 بندانگشتی", False),
    "clock":    ("🕰 عکس با ساعت و تاریخ", False),
    "poster":   ("🖼 پوستر رنگی", False),
    "gray":     ("🌗 سیاه‌وسفید", False),
    "invert":   ("🔄 نگاتیو", False),
    "mirror":   ("🪞 آینه‌ای", False),
    "flip":     ("🙃 وارونه", False),
    "zoom":     ("🔍 زوم وسط", False),
    "frame":    ("🖼 قاب سفید", False),
    "sun":      ("☀️ روشن‌تر", False),
    "glitch":   ("📺 گلیچ", False),
    "fry":      ("🔥 دیپ‌فرای", False),
    "removebg": ("✂️ حذف پس‌زمینه", False),
    "text":     ("✍️ نوشتن متن روی عکس", True),
    "meme":     ("😂 میم (متن پایین)", True),
}

_FILTER_KEYS = {"gray", "invert", "mirror", "flip", "zoom", "frame", "sun", "glitch", "fry"}


def img_tools() -> list[tuple[str, str, bool]]:
    """[(key, label, ready)] — فقط ابزارهایی که واقعاً موتورشان آماده است."""
    ok = ready("media")
    return [(k, v[0], ok) for k, v in IMG_TOOLS.items()]


def img_apply(key: str, data: bytes, text: str = "") -> tuple[bytes, str, str]:
    """اجرای ابزار عکس. برمی‌گرداند: (بایت‌ها، نام فایل، توضیح)."""
    m = mod("media")
    if m is None:
        raise RuntimeError("ماژول عکسِ فرانسوی آماده نیست (Pillow؟)")
    if key in _FILTER_KEYS:
        return m.apply_filter(data, key), f"matin-{key}.png", f"فیلتر «{key}» اعمال شد"
    if key == "sticker":
        return m.to_sticker(data), "matin-sticker.webp", "استیکر ۵۱۲×۵۱۲"
    if key == "square":
        return m.square(data), "matin-square.png", "مربع شد"
    if key == "thumb":
        return m.thumbnail(data), "matin-thumb.jpg", "بندانگشتی ۳۲۰"
    if key == "clock":
        return m.clock_pfp(data), "matin-clock.png", "ساعت و تاریخ روی عکس"
    if key == "poster":
        return m.poster_pfp((text or "فرانسوی")[:40]), "matin-poster.png", "پوستر"
    if key == "removebg":
        return m.remove_bg(data), "matin-nobg.png", "پس‌زمینهٔ یکدست حذف شد"
    if key == "text":
        if not (text or "").strip():
            raise ValueError("برای این ابزار یک متن هم بفرست (کپشن عکس).")
        return m.text_on_image(data, text), "matin-text.png", "متن روی عکس"
    if key == "meme":
        return m.meme(data, "", text or ""), "matin-meme.png", "میم"
    raise KeyError(key)


# ── 🧮 ابزارهای دیگر (core.extras) ────────────────────────────────────────
def calc(expr: str) -> str:
    e = mod("extras")
    if e is None:
        raise RuntimeError("ماژول ابزارهای فرانسوی آماده نیست")
    try:
        return e.fmt_num(e.calc(expr))
    except Exception as ex:
        return "⛔ " + str(ex)[:80]


def pdf_info(raw: bytes) -> dict:
    e = mod("extras")
    if e is None:
        raise RuntimeError("ماژول فرانسوی آماده نیست")
    return e.pdf_info(raw)


def pdf_split(raw: bytes, page: int) -> bytes:
    e = mod("extras")
    if e is None:
        raise RuntimeError("ماژول فرانسوی آماده نیست")
    return e.pdf_split(raw, page)


def pdf_merge(files: list[bytes]) -> bytes:
    e = mod("extras")
    if e is None:
        raise RuntimeError("ماژول فرانسوی آماده نیست")
    return e.pdf_merge(files)


def spoiler(text: str) -> str:
    return f"<tg-spoiler>{text}</tg-spoiler>"


def info_line() -> str:
    st = features_stats()
    return (f"🧩 **فرانسوی** — {st['total']} قابلیت · ✅ {st['ok']} · 🔑 {st['key']} · "
            f"🟡 {st['part']}")
