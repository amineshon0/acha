# -*- coding: utf-8 -*-
"""گیفت و استارز (فقط‌خواندنی + ارتقا با تأیید).

تلگرام این بخش را مرتب تغییر می‌دهد؛ همه‌ی فراخوانی‌ها با try/except امن شده‌اند
و در صورت نبود قابلیت، پیام روشن برمی‌گردانند (نه کرش).
"""
from __future__ import annotations

from typing import Any


class StarsUnavailable(RuntimeError):
    pass


MSG_UNAVAILABLE = ("💫 این بخش روی این اکانت/نسخه‌ی تلگرام در دسترس نیست.\n"
                   "گیفت و استارز معمولاً به Telegram Premium و لایه‌ی جدید نیاز دارد.")


async def stars_balance(client) -> int:
    """موجودی استار اکانت."""
    from telethon.tl.functions.payments import GetStarsStatusRequest
    from telethon.tl.types import InputPeerSelf
    try:
        res = await client(GetStarsStatusRequest(peer=InputPeerSelf()))
        bal = getattr(res, "balance", None)
        if bal is None:
            raise StarsUnavailable(MSG_UNAVAILABLE)
        return int(getattr(bal, "amount", bal))
    except StarsUnavailable:
        raise
    except Exception as e:                                     # noqa: BLE001
        raise StarsUnavailable(MSG_UNAVAILABLE) from e


async def my_gifts(client, limit: int = 20) -> list[dict[str, Any]]:
    """فهرست گیفت‌های دریافتی."""
    from telethon.tl.functions.payments import GetSavedStarGiftsRequest
    from telethon.tl.types import InputPeerSelf
    try:
        res = await client(GetSavedStarGiftsRequest(peer=InputPeerSelf(), offset="",
                                                    limit=limit))
    except Exception as e:                                     # noqa: BLE001
        raise StarsUnavailable(MSG_UNAVAILABLE) from e
    out: list[dict[str, Any]] = []
    for g in getattr(res, "gifts", []) or []:
        gift = getattr(g, "gift", None)
        title = getattr(gift, "title", None) or getattr(gift, "id", "گیفت")
        stars = getattr(gift, "stars", None)
        out.append({"title": str(title), "stars": stars,
                    "unique": bool(getattr(gift, "limited", False))})
    return out


async def upgrade_gift(client, msg_id: int) -> bool:
    """ارتقای گیفت معمولی به یونیک (نیاز به استار)."""
    from telethon.tl.functions.payments import UpgradeStarGiftRequest
    from telethon.tl.types import InputSavedStarGiftUser
    try:
        await client(UpgradeStarGiftRequest(stargift=InputSavedStarGiftUser(msg_id=msg_id),
                                            keep_original_details=True))
        return True
    except Exception:                                          # noqa: BLE001
        return False


# ── نمایش ──────────────────────────────────────────────────────────────────
def format_balance(amount: int) -> str:
    return f"⭐ موجودی استار: <b>{amount:,}</b>".replace(",", "٬")


def format_gifts(rows: list[dict[str, Any]]) -> str:
    if not rows:
        return "🎁 هنوز گیفتی نگرفته‌ای."
    lines = []
    for r in rows[:15]:
        star = f" ({r['stars']}⭐)" if r.get("stars") else ""
        uniq = " 💎" if r.get("unique") else ""
        lines.append(f"• {r['title']}{star}{uniq}")
    return f"🎁 <b>گیفت‌های تو</b> ({len(rows)})\n" + "\n".join(lines)


def capabilities() -> dict[str, bool]:
    return {"stars": True, "gifts": True, "upgrade": True}
