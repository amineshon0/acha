# -*- coding: utf-8 -*-
"""لایه‌ی رابط کاربری مافیا در ربات (aiogram).

موتور بازی در `core/games/mafia.py` خالص است و فقط `Event` تولید می‌کند؛ اینجا
آن رویدادها به پیام واقعی تبدیل می‌شوند:

* پیام‌های عمومی (`uid=None`) در همان گروه/چت می‌روند.
* پیام‌های خصوصی با `bot.send_message(uid, …)` به بازیکن می‌روند.
* اگر بازیکن هنوز ربات را /start نکرده باشد، نقشش در صف `PENDING` می‌ماند و
  به‌محض /start شدن تحویل داده می‌شود (نقش هیچ‌وقت عمومی نمی‌شود).

دکمه‌های پیام خصوصی با پیشوند `mg:<key>:<act>:<target>` کار می‌کنند تا معلوم
باشد به کدام دسته‌ی بازی تعلق دارند (چت خصوصی chat_id گروه را ندارد).
"""
from __future__ import annotations

from typing import Any

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError
from aiogram.types import (CallbackQuery, InlineKeyboardButton,
                           InlineKeyboardMarkup)

from bot import keyboards as K
from core import games
from core.games import mafia as M

router = Router()
ENGINE = M.Mafia()

BY_CHAT: dict[int, games.Game] = {}
BY_KEY: dict[str, games.Game] = {}
PENDING: dict[int, list[tuple[str, list[list[tuple[str, str]]]]]] = {}


# ── کمکی‌ها ─────────────────────────────────────────────────────────────────
def _markup(rows: list[list[tuple[str, str]]] | None) -> InlineKeyboardMarkup | None:
    if not rows:
        return None
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t, callback_data=d) for t, d in row] for row in rows])


def _alive(g: games.Game) -> list[int]:
    return ENGINE._alive(g)


def _name(g: games.Game, uid: int) -> str:
    return ENGINE._name(g, uid)


async def _dm(bot: Any, g: games.Game, uid: int, text: str,
              rows: list[list[tuple[str, str]]] | None = None) -> bool:
    """پیام خصوصی به بازیکن؛ اگر نشد در صف می‌ماند."""
    if rows:
        rows = [[(t, d) for t, d in row] for row in rows]
    try:
        await bot.send_message(uid, text, reply_markup=_markup(rows))
        return True
    except (TelegramForbiddenError, TelegramBadRequest):
        PENDING.setdefault(uid, []).append((text, rows or []))
        return False


async def flush_pending(bot: Any, uid: int) -> int:
    """نقش‌های معطل‌مانده را بعد از /start تحویل بده."""
    items = PENDING.pop(uid, [])
    sent = 0
    for text, rows in items:
        try:
            await bot.send_message(uid, text, reply_markup=_markup(rows))
            sent += 1
        except (TelegramForbiddenError, TelegramBadRequest):
            PENDING.setdefault(uid, []).append((text, rows))
            break
    return sent


def _night_rows(g: games.Game, uid: int) -> list[list[tuple[str, str]]]:
    role = g.state["roles"].get(uid)
    rows: list[list[tuple[str, str]]] = []
    for target in _alive(g):
        if role == M.MAFIA and g.state["roles"].get(target) == M.MAFIA:
            continue
        rows.append([(_name(g, target)[:20], f"mg:{g.key}:night:{target}")])
    return rows


async def _start_night(bot: Any, g: games.Game, chat_id: int) -> None:
    st = g.state
    alive = _alive(g)
    hints = {
        M.MAFIA: "🕵️ یک نفر را برای حذف انتخاب کن.",
        M.DOCTOR: "🩺 یک نفر را نجات بده (خودت هم می‌شود).",
        M.DETECTIVE: "🔍 نقش یک نفر را تحقیق کن.",
    }
    for uid in alive:
        role = st["roles"].get(uid)
        if role in hints:
            await _dm(bot, g, uid, f"🌙 <b>شب {st['day']}</b>\n{hints[role]}",
                      _night_rows(g, uid))
        else:
            await _dm(bot, g, uid, f"🌙 شب {st['day']} — شهر در خواب است. 😴")


def _night_complete(g: games.Game) -> bool:
    st = g.state
    need = {"mafia"}
    if any(r == M.DOCTOR and st["alive"].get(u) for u, r in st["roles"].items()):
        need.add("doctor")
    if any(r == M.DETECTIVE and st["alive"].get(u) for u, r in st["roles"].items()):
        need.add("detective") if _detective_enabled(g) else None
    return all(k in st["night"] for k in need)


def _detective_enabled(g: games.Game) -> bool:
    st = g.state
    if st.get("day") != 1:
        return True
    # نتیجه‌ی کارآگاه فقط یک شب مصرف می‌شود؛ حضور نقش را از roles می‌فهمیم
    return any(r == M.DETECTIVE for r in st["roles"].values())


async def _broadcast(bot: Any, g: games.Game, chat_id: int,
                     events: list[M.Event], text: str = "") -> None:
    """رویدادها را پخش کن و پیام اصلی را تازه کن."""
    if text:
        await bot.send_message(chat_id, text)
    for ev in events:
        if ev.uid is None:
            await bot.send_message(chat_id, ev.text, reply_markup=_markup(ev.buttons))
        else:
            await _dm(bot, g, ev.uid, ev.text, ev.buttons)
    await _render(bot, g, chat_id)


async def _render(bot: Any, g: games.Game, chat_id: int, note: str = "") -> None:
    text, rows = ENGINE.render(g)
    if note:
        text = f"<i>{note}</i>\n\n{text}"
    if g.state.get("phase") == "night":
        rows = rows + [[("🌅 پایان شب", "mafia:resolve")]]
    elif g.state.get("phase") == "day":
        rows = rows + [[("🗳 پایان رأی‌گیری", "mafia:tally")]]
    # پیام اصلی را ویرایش کن (اگر ممکن بود)
    msg_id = g.state.get("ui_msg")
    if msg_id:
        try:
            await bot.edit_message_text(text, chat_id=chat_id, message_id=msg_id,
                                        reply_markup=_markup(rows))
            return
        except (TelegramBadRequest, TelegramForbiddenError):
            pass
    sent = await bot.send_message(chat_id, text, reply_markup=_markup(rows))
    g.state["ui_msg"] = sent.message_id


def _get_by_chat(cq: CallbackQuery) -> games.Game | None:
    return BY_CHAT.get(cq.message.chat.id) if cq.message else None


# ── هندلرها ────────────────────────────────────────────────────────────────
@router.callback_query(F.data == "game:mafia")
async def mafia_new(cq: CallbackQuery) -> None:
    chat_id = cq.message.chat.id
    name = cq.from_user.full_name
    g = games.create("mafia", f"bot:{chat_id}", cq.from_user.id)
    ENGINE.join(g, cq.from_user.id, name)
    BY_CHAT[chat_id] = g
    BY_KEY[g.key] = g
    await cq.answer("لابی ساخته شد — بقیه را دعوت کن!")
    text, rows = ENGINE.render(g)
    sent = await cq.message.answer(text, reply_markup=_markup(rows))
    g.state["ui_msg"] = sent.message_id


@router.callback_query(F.data.startswith("mafia:"))
async def mafia_click(cq: CallbackQuery) -> None:
    cmd = (cq.data or "").replace("mafia:", "")
    chat_id = cq.message.chat.id
    bot = cq.bot

    # «بازی جدید» حتی بعد از پایان دسته (وقتی وضعیت پاک شده) هم باید کار کند
    if cmd == "new":
        await mafia_new(cq)
        return

    g = _get_by_chat(cq)
    if not g or g.finished:
        await cq.answer("بازی فعالی نیست. با دکمه‌ی «مافیا» یکی بساز.", show_alert=True)
        return

    if cmd == "join":
        ok, msg, _ev = ENGINE.join(g, cq.from_user.id, cq.from_user.full_name)
        await cq.answer(msg, show_alert=not ok)
        await _render(bot, g, chat_id)
        return

    if cmd == "start":
        ok, msg, events = ENGINE.start(g, cq.from_user.id)
        if not ok:
            await cq.answer(msg, show_alert=True)
            return
        await cq.answer("شب اول شروع شد 🌙")
        await bot.send_message(chat_id, events[0].text)
        failed = []
        for ev in events[1:]:
            if ev.uid is not None and not await _dm(bot, g, ev.uid, ev.text, ev.buttons):
                failed.append(_name(g, ev.uid))
        if failed:
            await bot.send_message(
                chat_id, "⚠️ این بازیکن‌ها باید ربات را استارت کنند تا نقششان بیاید:\n"
                + "، ".join(failed) + "\n(نقش‌شان به‌محض /start تحویل می‌شود.)")
        await _start_night(bot, g, chat_id)
        await _render(bot, g, chat_id)
        return

    if cmd == "cancel":
        g.finished = True
        g.state["phase"] = "end"
        g.state["winner"] = g.state.get("winner")
        await cq.answer("لغو شد")
        await bot.send_message(chat_id, "❌ بازی مافیا لغو شد.")
        BY_CHAT.pop(chat_id, None)
        BY_KEY.pop(g.key, None)
        return

    if cmd.startswith("night:"):
        target = int(cmd.split(":")[1])
        ok, msg = ENGINE.night_action(g, cq.from_user.id, target)
        if not ok:
            await cq.answer(msg, show_alert=True)
            return
        await cq.answer(msg)
        if _night_complete(g):
            await _finish_night(bot, g, chat_id)
        return

    if cmd == "tally":
        if g.state["phase"] != "day":
            await cq.answer("الان روز نیست.", show_alert=True)
            return
        await cq.answer("رأی‌گیری بسته شد 🗳")
        await _finish_vote(bot, g, chat_id)
        return

    if cmd == "resolve":
        if cq.from_user.id not in (g.owner, *g.state["order"]):
            await cq.answer("فقط بازیکن‌ها.", show_alert=True)
            return
        await cq.answer("شب تمام شد 🌅")
        await _finish_night(bot, g, chat_id)
        return

    if cmd.startswith("vote:"):
        raw = cmd.split(":")[1]
        target = None if raw == "0" else int(raw)
        ok, msg = ENGINE.vote(g, cq.from_user.id, target)
        if not ok:
            await cq.answer(msg, show_alert=True)
            return
        await cq.answer(msg)
        if len(g.state["votes"]) >= len(_alive(g)):
            await _finish_vote(bot, g, chat_id)
        else:
            await _render(bot, g, chat_id)
        return

    await cq.answer("؟", show_alert=True)


@router.callback_query(F.data.startswith("mg:"))
async def mafia_dm_click(cq: CallbackQuery) -> None:
    parts = (cq.data or "").split(":")
    if len(parts) < 4:
        await cq.answer("دکمه‌ی نامعتبر.", show_alert=True)
        return
    _p, key, act, target = parts[0], parts[1], parts[2], parts[3]
    g = BY_KEY.get(key)
    if not g or g.finished:
        await cq.answer("این دسته تمام شده.", show_alert=True)
        return
    if act == "night":
        ok, msg = ENGINE.night_action(g, cq.from_user.id, int(target))
        await cq.answer(msg, show_alert=not ok)
        if ok and _night_complete(g):
            await cq.answer("همه انتخاب کردند؛ نتیجه در گروه.")
            await _finish_night(cq.bot, g, BY_KEY_CHAT(g))
        return
    if act == "vote":
        ok, msg = ENGINE.vote(g, cq.from_user.id, None if target == "0" else int(target))
        await cq.answer(msg, show_alert=not ok)
        if ok and len(g.state["votes"]) >= len(_alive(g)):
            await _finish_vote(cq.bot, g, BY_KEY_CHAT(g))
        return
    await cq.answer("؟", show_alert=True)


def BY_KEY_CHAT(g: games.Game) -> int:
    for chat_id, game in BY_CHAT.items():
        if game is g:
            return chat_id
    return g.owner


async def _finish_night(bot: Any, g: games.Game, chat_id: int) -> None:
    text, events = ENGINE.resolve_night(g)
    await _broadcast(bot, g, chat_id, events, text)
    if g.finished:
        BY_CHAT.pop(chat_id, None)
        BY_KEY.pop(g.key, None)
        return
    await _dm_votes(bot, g)


async def _finish_vote(bot: Any, g: games.Game, chat_id: int) -> None:
    text, finished = ENGINE.resolve_vote(g)
    await bot.send_message(chat_id, text)
    if finished:
        await _render(bot, g, chat_id)
        BY_CHAT.pop(chat_id, None)
        BY_KEY.pop(g.key, None)
        return
    await _start_night(bot, g, chat_id)
    await _render(bot, g, chat_id)


async def _dm_votes(bot: Any, g: games.Game) -> None:
    """در روز، هر بازیکن دکمه‌های رأی را در پیام خصوصی هم می‌گیرد."""
    for uid in _alive(g):
        rows = [[(_name(g, t)[:20], f"mg:{g.key}:vote:{t}")]
                for t in _alive(g) if t != uid]
        rows.append([("🤷 رأی نمی‌دهم", f"mg:{g.key}:vote:0")])
        await _dm(bot, g, uid, f"☀️ <b>روز {g.state['day']}</b>\nبه کی رأی می‌دهی؟", rows)


@router.callback_query(F.data == "menu:games")
async def menu_games(cq: CallbackQuery) -> None:
    await cq.message.edit_text("🎮 <b>بازی‌ها</b>\nیک بازی انتخاب کن:",
                               reply_markup=K.games_menu())
