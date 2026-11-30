# -*- coding: utf-8 -*-
"""پروفایل پویا: بیو با ساعت، نام چرخشی، عکس با ساعت، چرخش خودکار،
کلون کردن پروفایل یک نفر و بازگشت (revert).

همه‌ی توابع «خالص» (render_*) تست دارند و توابع اجرایی با client تزریقی کار می‌کنند.
"""
from __future__ import annotations

import io
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from core import media
from core.db import db

WEEKDAYS_FA = ["دوشنبه", "سه‌شنبه", "چهارشنبه", "پنجشنبه", "جمعه", "شنبه", "یکشنبه"]
MONTHS_FA = ["فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
             "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند"]


def _weekday(now: datetime) -> str:
    return WEEKDAYS_FA[now.weekday()]


def g2j(gy: int, gm: int, gd: int) -> tuple[int, int, int]:
    """تبدیل میلادی → شمسی (الگوریتم استاندارد، بدون وابستگی)."""
    g_d_m = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    if gy > 1600:
        jy, gy = 979, gy - 1600
    else:
        jy, gy = 0, gy - 621
    gy2 = gy + 1 if gm > 2 else gy
    days = (365 * gy + (gy2 + 3) // 4 - (gy2 + 99) // 100 + (gy2 + 399) // 400
            - 80 + gd + g_d_m[gm - 1])
    jy += 33 * (days // 12053)
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365
    if days < 186:
        return jy, 1 + days // 31, 1 + days % 31
    return jy, 7 + (days - 186) // 30, 1 + (days - 186) % 30


def jdate(now: datetime) -> str:
    """۱۴۰۵/۰۹/۰۱"""
    jy, jm, jd = g2j(now.year, now.month, now.day)
    return f"{jy}/{jm:02d}/{jd:02d}"


def render_bio(template: str, now: datetime | None = None, name: str = "",
               username: str = "") -> str:
    """{time} {date} {weekday} {name} {username} {month}"""
    now = now or datetime.now()
    _jy, jm, _jd = g2j(now.year, now.month, now.day)
    return (template
            .replace("{time}", now.strftime("%H:%M"))
            .replace("{date}", jdate(now))
            .replace("{weekday}", _weekday(now))
            .replace("{month}", MONTHS_FA[jm - 1])
            .replace("{name}", name)
            .replace("{username}", username))[:70]      # سقف بیوی تلگرام


def render_name(template: str, now: datetime | None = None, base_name: str = "") -> str:
    now = now or datetime.now()
    out = (template.replace("{time}", now.strftime("%H:%M"))
                   .replace("{hh}", now.strftime("%H"))
                   .replace("{name}", base_name)
                   .replace("{weekday}", _weekday(now))
                   .replace("{date}", jdate(now)))
    return out.strip()[:64]                            # سقف نام تلگرام


# ── اجرا روی اکانت ──────────────────────────────────────────────────────────
async def apply_bio(client, bio: str) -> bool:
    from telethon.tl.functions.account import UpdateProfileRequest
    await client(UpdateProfileRequest(about=bio[:70]))
    return True


async def apply_name(client, first_name: str, last_name: str = "") -> bool:
    from telethon.tl.functions.account import UpdateProfileRequest
    await client(UpdateProfileRequest(first_name=first_name[:64],
                                      last_name=last_name[:64]))
    return True


async def apply_photo(client, png: bytes) -> bool:
    from telethon.tl.functions.photos import UploadProfilePhotoRequest
    uploaded = await client.upload_file(io.BytesIO(png))
    await client(UploadProfilePhotoRequest(file=uploaded))
    return True


async def snapshot(client) -> dict[str, Any]:
    """از پروفایل فعلی عکس می‌گیرد تا revert ممکن باشد."""
    from telethon.tl.functions.users import GetFullUserRequest
    me = await client.get_me()
    about = ""
    try:
        full = await client(GetFullUserRequest(me.id))
        about = getattr(full.full_user, "about", "") or ""
    except Exception:                                          # noqa: BLE001
        pass
    photo = None
    try:
        raw = await client.download_profile_photo("me", file=bytes)
        photo = raw.hex() if raw else None            # برای ذخیره در JSON
    except Exception:                                          # noqa: BLE001
        pass
    snap = {"first_name": me.first_name or "", "last_name": me.last_name or "",
            "about": about, "photo_hex": photo}
    await db.save_profile_snap(int(me.id), snap)
    return snap


async def revert(client, uid: int) -> tuple[bool, str]:
    snap = await db.get_profile_snap(uid)
    if not snap:
        return False, "اسنپ‌شاتی از پروفایل قبلی ندارم."
    await apply_name(client, snap["first_name"], snap["last_name"])
    if snap.get("about"):
        await apply_bio(client, snap["about"])
    if snap.get("photo_hex"):
        await apply_photo(client, bytes.fromhex(snap["photo_hex"]))
    return True, "✅ پروفایل به حالت قبل برگشت."


async def clone(client, uid: int, target: Any) -> tuple[bool, str]:
    """نام/بیو/عکس یک نفر را روی اکانت خودت کپی می‌کند (اول اسنپ‌شات)."""
    from telethon.tl.functions.users import GetFullUserRequest
    await snapshot(client)
    try:
        full = await client(GetFullUserRequest(target))
        about = getattr(full.full_user, "about", "") or ""
        user = full.users[0]
    except Exception as e:                                     # noqa: BLE001
        return False, f"❌ اطلاعات طرف خوانده نشد ({type(e).__name__})"
    await apply_name(client, user.first_name or "", user.last_name or "")
    if about:
        await apply_bio(client, about)
    try:
        photo = await client.download_profile_photo(target, file=bytes)
        if photo:
            await apply_photo(client, media.square(photo, 640))
    except Exception:                                          # noqa: BLE001
        pass
    return True, "🎭 پروفایل کپی شد. با «revert» برمی‌گردی."


# ── چرخش خودکار ─────────────────────────────────────────────────────────────
@dataclass
class RotateState:
    last_minute: str = ""
    last_photo: float = 0.0
    last_story: str = ""        # تاریخ شمسی آخرین استوری خودکار


async def rotate_once(client, settings: dict[str, Any], uid: int,
                      state: RotateState, now: datetime | None = None) -> list[str]:
    """هر دقیقه صدا زده می‌شود؛ فقط وقتی لازم است تغییر می‌دهد.

    خروجی: فهرست کارهایی که انجام شد (برای لاگ/تست).
    """
    now = now or datetime.now()
    done: list[str] = []
    minute_key = now.strftime("%Y%m%d%H%M")

    bio_tpl = settings.get("profile.bio") or ""
    name_tpl = settings.get("profile.name") or "{name}"

    if bio_tpl and state.last_minute != minute_key:
        new_bio = render_bio(bio_tpl, now)
        try:
            await apply_bio(client, new_bio)
            done.append(f"bio={new_bio}")
        except Exception:                                      # noqa: BLE001
            pass

    if "{time}" in name_tpl or "{hh}" in name_tpl:
        me = await client.get_me()
        base = (me.first_name or "").split("|")[0].strip()
        new_name = render_name(name_tpl, now, base)
        if new_name and new_name != (me.first_name or ""):
            try:
                await apply_name(client, new_name, me.last_name or "")
                done.append(f"name={new_name}")
            except Exception:                                  # noqa: BLE001
                pass

    if settings.get("profile.story_daily"):
        from core import extras
        day_key = now.strftime("%Y%m%d")
        if state.last_story != day_key:
            try:
                ok = await extras.post_story(client, media.clock_pfp(None, now),
                                             "🤖 استوری روزانه‌ی فرانسوی")
                if ok:
                    state.last_story = day_key
                    done.append("story=daily")
            except Exception:                                  # noqa: BLE001
                pass

    if settings.get("profile.clock"):
        import time
        every = max(900, int(settings.get("profile.rotate_min", 60)) * 60)
        if time.time() - state.last_photo >= every:
            try:
                await apply_photo(client, media.clock_pfp(None, now))
                state.last_photo = time.time()
                done.append("photo=clock")
            except Exception:                                  # noqa: BLE001
                pass

    state.last_minute = minute_key
    return done
