# -*- coding: utf-8 -*-
"""تنظیمات شخصی‌سازی‌پذیر برای هر کاربر (زمان، سرعت، شدت، ظاهر).

هر مقداری که «قابل تنظیم» است اینجا تعریف می‌شود تا هم در ربات دکمه داشته باشد
و هم در یوزربات با تنظیمات هر اکانت اجرا شود.
"""
from __future__ import annotations

from typing import Any

from core.db import db

# ساختار: کلید خام -> (مقدار پیش‌فرض، برچسب فارسی، حداقل، حداکثر، واحد، گام)
FIELDS: dict[str, tuple[Any, str, Any, Any, str, Any]] = {
    # ── تایپینگ (A) ───────────────────────────────
    "typing.cps": (12, "سرعت تایپ", 2, 40, "حرف/ثانیه", 2),
    "typing.interval_ms": (900, "فاصله ادیت", 800, 4000, "میلی‌ثانیه", 100),
    "typing.cursor": ("▌", "نشانگر مکان‌نما", None, None, "", None),
    "typing.jitter": (0.30, "تصادفی‌سازی (انسانی‌تر)", 0.0, 1.0, "", 0.1),
    "typing.keep_cursor": (False, "مکان‌نما بماند؟", None, None, "", None),
    # ── کلمه‌به‌کلمه ──────────────────────────────
    "words.delay_ms": (1800, "فاصله بین کلمه‌ها", 600, 10000, "میلی‌ثانیه", 200),
    "words.typing": (True, "نشان دادن «در حال نوشتن» قبل از هر کلمه", None, None, "", None),
    # ── اکشن‌های جعلی ─────────────────────────────
    "fake.duration": (60, "مدت پیش‌فرض اکشن جعلی", 5, 1800, "ثانیه", 5),
    "fake.tick_ms": (4500, "فاصله بازفرست اکشن", 3000, 8000, "میلی‌ثانیه", 500),
    # ── استایل/متن ────────────────────────────────
    "text.emoji_mode": ("both", "حالت ایموجی‌گذاری", None, None, "", None),
    "text.emoji_density": (0.35, "شدت ایموجی", 0.05, 1.0, "", 0.05),
    "text.lang": ("fa", "زبان مقصد ترجمه", None, None, "", None),
    "text.style": ("formal", "سبک بازنویسی", None, None, "", None),
    # ── پروفایل (C) ───────────────────────────────
    "profile.rotate_min": (60, "چرخش عکس پروفایل", 5, 1440, "دقیقه", 5),
    "profile.clock": (False, "ساعت روی عکس پروفایل", None, None, "", None),
    "profile.bio": ("🕒 {time} | {weekday} | فرانسوی", "قالب بیوی پویا", None, None, "", None),
    "profile.name": ("{name}", "قالب نام", None, None, "", None),
    "profile.story_daily": (False, "استوری خودکار روزانه", None, None, "", None),
    # ── عمومی ─────────────────────────────────────
    "general.autosave": (True, "ذخیره خودکار پیام‌ها برای جستجو", None, None, "", None),
    "general.blacklist_only": (False, "فقط چت‌های مجاز", None, None, "", None),
    "general.captcha_ttl": (90, "مهلت کپچای ورودی", 20, 300, "ثانیه", 10),
}

BOOL_KEYS = [k for k, v in FIELDS.items() if isinstance(v[0], bool)]


def defaults() -> dict[str, Any]:
    return {k: v[0] for k, v in FIELDS.items()}


async def load(uid: int) -> dict[str, Any]:
    """تنظیمات کاربر = پیش‌فرض + تغییرات ذخیره‌شده."""
    out = defaults()
    out.update(await db.get_settings(uid))
    return out


async def set_value(uid: int, key: str, value: Any) -> Any:
    """مقدار را با اعتبارسنجی ذخیره می‌کند و مقدار نهایی را برمی‌گرداند."""
    if key not in FIELDS:
        raise KeyError(key)
    default, _label, lo, hi, _unit, _step = FIELDS[key]
    if isinstance(default, bool):
        value = bool(value)
    elif isinstance(default, int):
        value = int(value)
        if lo is not None:
            value = max(int(lo), min(int(hi), value))
    elif isinstance(default, float):
        value = float(value)
        if lo is not None:
            value = max(float(lo), min(float(hi), value))
    await db.set_setting(uid, key, value)
    return value


async def bump(uid: int, key: str, direction: int = 1) -> Any:
    """برای دکمه‌های +/- : مقدار را یک گام جلو/عقب می‌برد."""
    cur = (await load(uid))[key]
    default, _l, lo, hi, _u, step = FIELDS[key]
    if isinstance(default, bool):
        return await set_value(uid, key, not cur)
    if isinstance(default, str):
        raise ValueError(f"«{key}» مقدار متنی است و با +/- تغییر نمی‌کند")
    step = step or 1
    return await set_value(uid, key, round(float(cur) + direction * float(step), 4))


def label(key: str, value: Any) -> str:
    """نمایش خوانا: «سرعت تایپ: ۱۲ حرف/ثانیه»."""
    _d, lbl, _lo, _hi, unit, _s = FIELDS[key]
    if isinstance(value, bool):
        return f"{'✅' if value else '❌'} {lbl}"
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return f"{lbl}: {value} {unit}".strip()
