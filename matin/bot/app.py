# -*- coding: utf-8 -*-
"""ربات فرانسوی — رابط دکمه‌ای کامل (aiogram 3).

اصل طراحی: هیچ‌جا کاربر آی‌دی نمی‌زند. یا دکمه می‌زند، یا از لیست چت‌های
خودش انتخاب می‌کند، یا متن را می‌فرستد.
"""
from __future__ import annotations

import asyncio
import io
import logging
from datetime import datetime

from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (BufferedInputFile, CallbackQuery, Message,
                           ReplyKeyboardRemove)

from bot import keyboards as K, mafia_ui
from config import cfg
from core import backup, extras, games, gifts, grouptools, llm, media, profile
from core import settings as S
from core import texttools
from core.accounts import manager
from core.db import db

log = logging.getLogger("matin.bot")
router = Router()


class Flow(StatesGroup):
    phone = State()
    code = State()
    password = State()
    text = State()          # ورودی متنی برای ابزارها
    game = State()          # ورودی بازی (وردل/حدس عدد)
    bio = State()


# ── متن دسته‌ها ─────────────────────────────────────────────────────────────
def cat_text(code: str) -> tuple[str, "K.KB | None"]:
    s_pick = "👉 اول اکشن را انتخاب کن، بعد چت مقصد را از لیست خودت."
    table = {
        "A": ("⌨️ <b>اکشن‌های جعلی</b>\n\nتلگرام ۱۸ نوع اکشن دارد؛ فرانسوی همه را بدون "
              "انجام کار واقعی نشان می‌دهد.\n" + s_pick, K.fake_menu()),
        "B": ("✍️ <b>نوشتن آرام</b>\n\n• <b>حرف‌به‌حرف</b>: یک پیام می‌فرستد و "
              "آرام‌آرام کاملش می‌کند (بدون اسپم).\n• <b>کلمه‌به‌کلمه</b>: هر کلمه "
              "یک پیام جدا با مکث دلخواه.\n\nسرعت در «تنظیمات» قابل تغییر است.",
              K.kb([[("✍️ حرف‌به‌حرف (تایپ‌کن)", "slow:tw")],
                    [("💬 کلمه‌به‌کلمه", "slow:wbw")],
                    [("⚙️ سرعت و مکث", "cat:K")], K.HOME])),
        "C": ("🎭 <b>متن</b>\n\nمتن را بفرست، بعد دکمه‌ی عمل را بزن.\n"
              "ایموجی‌گذاری و غلط‌گیری آفلاین کار می‌کنند؛ ترجمه و بازنویسی هوشمند "
              "به کلید سرویس نیاز دارند.",
              K.kb([[("😄 ایموجی‌گذاری", "tool:emoji"), ("✅ غلط‌گیری", "tool:correct")],
                    [("🌐 ترجمه", "tool:translate"), ("🎨 بازنویسی سبک", "tool:style")],
                    [("📊 آمار متن", "tool:stats")], K.HOME])),
        "D": ("🎮 <b>بازی</b>\n\nدوز با هوش مصنوعی (۳ سطح)، دوز دو نفره، وردل فارسی و "
              "حدس عدد. امتیازها ذخیره می‌شوند.", K.games_menu()),
        "E": ("👤 <b>پروفایل</b>\n\n• عکس با ساعت زنده\n• بیو پویا با {time} و {weekday}\n"
              "• چرخش خودکار (هر N دقیقه روی اکانت اجرا می‌شود)\n"
              "• کلون پروفایل یک نفر + بازگشت\n\n"
              "⚠️ تلگرام تعداد تغییر پروفایل را محدود می‌کند (FloodWait).",
              K.profile_menu()),
        "F": ("🖼 <b>عکس و استیکر</b>\n\nعکس را بفرست تا تبدیل شود.",
              K.kb([[("🗿 تبدیل به استیکر", "img:sticker"), ("🔤 متن روی عکس", "img:text")],
                    [("🎨 فیلترها", "img:filters")], K.HOME])),
        "G": ("🛡 <b>مدیریت گروه</b>\n\nاول گروه را انتخاب کن (از لیست خودت).\n"
              "بعد ضدلینک، ضدفوروارد، ضدفلود، خوش‌آمد، قفل‌ها و سقف اخطار را "
              "با دکمه روشن/خاموش کن.",
              K.kb([[("👥 انتخاب گروه", "grp:pick")], K.HOME])),
        "H": ("🧠 <b>آرشیو و جستجو</b>\n\nفرانسوی پیام‌های اکانتت را ذخیره می‌کند تا "
              "بعداً جستجو کنی.\n• <b>جستجوی ساده</b>: عین کلمه را پیدا می‌کند.\n"
              "• <b>جستجوی معنایی</b>: با غلط املایی و شکل‌های دیگر کلمه هم می‌گیرد "
              "(n-gram + TF-IDF، بدون اینترنت).",
              K.kb([[("🔎 جستجو در آرشیو", "arch:search")],
                    [("🧠 جستجوی معنایی", "arch:sem")],
                    [("📦 خروجی HTML از آرشیو", "arch:export")],
                    [("🧾 خلاصه‌ی گفتگو (آفلاین)", "arch:sum")], K.HOME])),
        "I": ("🧰 <b>ابزار</b>\n\nماشین‌حساب (بدون eval، امن)، QR، PDF، OCR، "
              "پرسش از AI و امتیازها.", K.tools_menu()),
        "J": ("🔒 <b>حریم خصوصی</b>\n\nچت‌های مسدود (هیچ کاری در آن‌ها انجام نشود)، "
              "توقف اضطراری و قطع اتصال.", K.privacy_menu()),
        "K": ("⚙️ <b>تنظیمات و شخصی‌سازی</b>\n\nهر چیزی که «زمان» یا «شدت» دارد "
              "از همین‌جا با دکمه تغییر می‌کند.", K.settings_menu()),
        "L": ("🎁 <b>قابلیت‌های تازه تلگرام</b>\n\nافکت پیام (🎉🔥❤️💩)، اسپویلر، "
              "درافت زنده، ری‌اکشن و استوری.", K.effects_menu()),
    }
    return table.get(code, ("؟", K.back()))


# ── شروع ────────────────────────────────────────────────────────────────────
@router.message(CommandStart())
async def cmd_start(msg: Message) -> None:
    await db.upsert_user(msg.from_user.id, msg.from_user.username)  # type: ignore[union-attr]
    acc = await db.get_account(msg.from_user.id)
    txt = (
        "سلام! من <b>فرانسوی</b> هستم 🤖\n\n"
        "اول اکانتت را وصل کن؛ بعد همه‌ی ابزارها روی اکانت خودت فعال می‌شوند و "
        "می‌توانی از همین‌جا یا از داخل چت‌هایت با دکمه و دستور استفاده کنی.\n\n"
        "<i>توصیه‌ی امنیتی: برای این کار از اکانت دوم استفاده کن.</i>"
        if not acc else
        f"سلام {msg.from_user.first_name}! 👋\nاکانت <b>@{acc['username'] or acc['tg_id']}</b> "
        "متصل است. یکی از دسته‌ها را انتخاب کن:"
    )
    await msg.answer(txt, reply_markup=K.home(bool(acc),
                                              acc["username"] if acc else ""),
                     parse_mode="HTML")
    if await mafia_ui.flush_pending(msg.bot, msg.from_user.id):
        await msg.answer("🎭 نقش معطل‌مانده‌ی مافیا برایت فرستاده شد (بالا 👆)")


@router.callback_query(F.data == "home")
async def cb_home(cq: CallbackQuery) -> None:
    acc = await db.get_account(cq.from_user.id)
    await show(cq, "🏠 <b>منوی فرانسوی</b>\nیک دسته را انتخاب کن:",
               K.home(bool(acc), acc["username"] if acc else ""))


async def show(cq: CallbackQuery, text: str, kb=None) -> None:
    await cq.answer()
    try:
        await cq.message.edit_text(text, reply_markup=kb, parse_mode="HTML")  # type: ignore[union-attr]
    except Exception:                                             # noqa: BLE001
        try:
            await cq.message.answer(text, reply_markup=kb, parse_mode="HTML")  # type: ignore[union-attr]
        except Exception:                                         # noqa: BLE001
            log.exception("show failed")


# ── اتصال اکانت ─────────────────────────────────────────────────────────────
@router.callback_query(F.data == "acc:connect")
async def acc_connect(cq: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(Flow.phone)
    await show(cq, "🔗 <b>اتصال اکانت</b>\n\nشماره را با کد کشور بفرست (مثال: "
                   "<code>+4915123456789</code>).\n\n"
                   "⚠️ کد ورود را هیچ‌جا جز خود تلگرام وارد نکن.", K.back())


@router.message(Flow.phone)
async def acc_phone(msg: Message, state: FSMContext) -> None:
    phone = (msg.text or "").strip()
    if not phone.startswith("+") or len(phone) < 8:
        await msg.answer("شماره باید با + شروع شود. دوباره بفرست:")
        return
    ok, text = await manager.begin(msg.from_user.id, phone)
    try:
        await msg.delete()
    except Exception:                                             # noqa: BLE001
        pass
    if not ok:
        await msg.answer(text)
        return
    await state.set_state(Flow.code)
    await msg.answer(text)


@router.message(Flow.code)
async def acc_code(msg: Message, state: FSMContext) -> None:
    ok, text, status = await manager.submit_code(msg.from_user.id, msg.text or "")
    try:
        await msg.delete()
    except Exception:                                             # noqa: BLE001
        pass
    if status == "password":
        await state.set_state(Flow.password)
        await msg.answer(text)
        return
    await state.clear()
    await msg.answer(text, reply_markup=K.home(ok))


@router.message(Flow.password)
async def acc_password(msg: Message, state: FSMContext) -> None:
    ok, text, _ = await manager.submit_password(msg.from_user.id, msg.text or "")
    try:
        await msg.delete()
    except Exception:                                             # noqa: BLE001
        pass
    await state.clear()
    await msg.answer(text, reply_markup=K.home(ok))


@router.callback_query(F.data == "acc:info")
async def acc_info(cq: CallbackQuery) -> None:
    acc = await db.get_account(cq.from_user.id)
    if not acc:
        await show(cq, "اکانتی وصل نیست.", K.no_account())
        return
    w = manager.worker(cq.from_user.id)
    alive = "🟢 فعال" if w and w.running else "🔴 خاموش"
    await show(cq, f"👤 اکانت: <b>@{acc['username'] or acc['tg_id']}</b>\n"
                   f"وضعیت: {alive}\nشماره: <code>{acc['phone_mask']}</code>",
               K.kb([[("🔌 قطع اتصال", "acc:disconnect")], K.HOME]))


@router.callback_query(F.data == "acc:disconnect")
async def acc_disconnect(cq: CallbackQuery) -> None:
    await manager.disconnect(cq.from_user.id)
    await show(cq, "🔌 اکانت قطع و session حذف شد.", K.home(False))


# ── منوی دسته‌ها ───────────────────────────────────────────────────────────
@router.callback_query(F.data.startswith("cat:"))
async def cb_cat(cq: CallbackQuery) -> None:
    code = (cq.data or "cat:A").split(":")[1]
    text, kb = cat_text(code)
    await show(cq, text, kb)


@router.callback_query(F.data.startswith("todo:"))
async def cb_todo(cq: CallbackQuery) -> None:
    code = (cq.data or "todo:A").split(":")[1]
    await show(cq, f"🧩 بخش <b>{code}</b> در این نسخه اسکلت آماده دارد و قابلیت‌های "
                   f"اصلی‌اش پیاده شده‌اند؛ بقیه در فاز بعد اضافه می‌شود "
                   f"(نقشه راه در <code>FEATURES.md</code>).", K.back(f"cat:{code}"))


# ── A: اکشن جعلی ────────────────────────────────────────────────────────────
@router.callback_query(F.data.startswith("fake:"))
async def fake_pick(cq: CallbackQuery, state: FSMContext) -> None:
    action = (cq.data or "fake:typing").split(":")[1]
    w = manager.worker(cq.from_user.id)
    if not w:
        await show(cq, "اول اکانتت را وصل کن.", K.no_account())
        return
    chats = await w.recent_chats(10)
    await state.update_data(action=action)
    await show(cq, f"👀 اکشن: <b>{action}</b>\nچت مقصد را انتخاب کن:",
               K.chat_picker(chats, f"fake:{action}"))


def parse_pick(data: str) -> tuple[str, int]:
    """«pick:fake:typing:-100123» → («fake:typing», -100123)

    نکته: action خودش می‌تواند «:» داشته باشد، پس فقط آخرین بخش chat_id است.
    """
    rest = data.split(":", 1)[1]
    action, chat_id = rest.rsplit(":", 1)
    return action, int(chat_id)


@router.callback_query(F.data.startswith("pick:"))
async def pick_chat(cq: CallbackQuery, state: FSMContext) -> None:
    action, cid = parse_pick(cq.data or "")
    w = manager.worker(cq.from_user.id)
    if not w:
        await show(cq, "اکانت وصل نیست.", K.no_account())
        return
    if action.startswith("fake:"):
        act = action.split(":")[1]
        dur = int(w.settings.get("fake.duration", 60))
        try:
            await w.engine.fake_action(cid, act, dur, chat_id=cid)
            await show(cq, f"✅ «{act}» برای {dur} ثانیه در آن چت فعال شد.\n"
                           f"برای توقف: دکمه‌ی توقف یا دستور <code>.خاموش</code>.",
                       K.kb([[("🛑 توقف همه", "gimmick:stop")], K.HOME]))
        except Exception as e:                                    # noqa: BLE001
            await show(cq, f"⛔ نشد: {type(e).__name__}", K.back("cat:A"))
        return
    if action == "grp":
        await state.update_data(group_chat=cid)
        await refresh_group(cq, cid)
        return
    if action.startswith("eff:") or action in ("spoil", "draft"):
        mode = "effect" if action.startswith("eff:") else action
        await state.update_data(chat=cid, mode=mode)
        await state.set_state(Flow.text)
        label = {"effect": "متن پیام (با افکت ارسال می‌شود)",
                 "spoil": "متن مخفی (اسپویلر)", "draft": "متنِ درافت زنده"}[mode]
        await show(cq, f"✍️ {label} را بفرست:", K.back("cat:L"))
        return
    if action.startswith("slow:"):
        action = action.split(":", 1)[1]
        await state.update_data(chat=cid, mode=action)
        await state.set_state(Flow.text)
        await show(cq, "✍️ متن را بفرست؛ آرام‌آرام نوشته می‌شود.", K.back("cat:B"))
        return
    await show(cq, "؟", K.HOME)


@router.callback_query(F.data == "gimmick:stop")
async def gimmick_stop(cq: CallbackQuery) -> None:
    w = manager.worker(cq.from_user.id)
    n = w.engine.stop() if w and w.engine else 0
    await show(cq, f"🛑 {n} گیمیک متوقف شد." if n else "چیزی فعال نبود.", K.HOME)


# ── B: نوشتن آرام ───────────────────────────────────────────────────────────
@router.callback_query(F.data.startswith("slow:"))
async def slow_pick(cq: CallbackQuery, state: FSMContext) -> None:
    mode = (cq.data or "slow:tw").split(":")[1]
    w = manager.worker(cq.from_user.id)
    if not w:
        await show(cq, "اول اکانتت را وصل کن.", K.no_account())
        return
    chats = await w.recent_chats(10)
    await state.update_data(mode=mode)
    label = "حرف‌به‌حرف" if mode == "tw" else "کلمه‌به‌کلمه"
    await show(cq, f"✍️ {label} — چت مقصد:", K.chat_picker(chats, f"slow:{mode}"))


@router.message(Flow.text)
async def flow_text(msg: Message, state: FSMContext) -> None:
    data = await state.get_data()
    text = (msg.text or "").strip()
    if not text:
        return
    mode = data.get("mode")

    # ورودی متنی ابزارهای متن
    if mode in ("emoji", "correct", "translate", "style", "stats"):
        await state.update_data(last=text)
        await run_text_tool(msg, mode, text)
        return

    # ابزارهای متنی جدید (یک‌بارمصرف → بعدش state پاک می‌شود)
    if mode in ("calc", "qr", "ask", "effect", "spoil", "draft"):
        await state.clear()
        await run_text_extras(msg, mode, text, data)
        return

    # تایپینگ روی اکانت
    if mode in ("tw", "wbw"):
        w = manager.worker(msg.from_user.id)
        if not w:
            await state.clear()
            await msg.answer("اکانت وصل نیست.", reply_markup=K.no_account())
            return
        cid = int(data.get("chat") or 0)
        try:
            if mode == "tw":
                await w.engine.typewriter(cid, text, chat_id=cid)
                await msg.answer("✅ شروع شد: حرف‌به‌حرف در حال نوشتن است "
                                 "(همان پیام آرام‌آرام کامل می‌شود).",
                                 reply_markup=K.kb([[("🛑 توقف", "gimmick:stop")], K.HOME]))
            else:
                await w.engine.word_by_word(cid, text, chat_id=cid)
                await msg.answer("✅ شروع شد: هر کلمه یک پیام، با مکث تنظیم‌شده.",
                                 reply_markup=K.kb([[("🛑 توقف", "gimmick:stop")], K.HOME]))
        except Exception as e:                                    # noqa: BLE001
            await msg.answer(f"⛔ نشد: {type(e).__name__}",
                             reply_markup=K.back("cat:B"))
        await state.clear()
        return

    if mode == "arch":
        rows = await db.search(msg.from_user.id, text, 8)
        await state.clear()
        if not rows:
            await msg.answer("چیزی پیدا نشد.", reply_markup=K.back("cat:H"))
            return
        body = "\n\n".join(f"• {r['text'][:90]}" for r in rows)
        await msg.answer(f"🔎 {len(rows)} نتیجه:\n\n{body}",
                         reply_markup=K.back("cat:H"))
        return

    if mode == "sum":
        await state.clear()
        out = texttools.summarize(text, 3)
        await msg.answer(f"🧾 <b>خلاصه</b>\n\n{out}\n\n"
                         f"<i>کلیدواژه‌ها: {'، '.join(texttools.keywords(text, 5))}</i>",
                         reply_markup=K.back("cat:I"))
        return

    if mode == "poster":
        await state.clear()
        big, _, small = text.partition("|")
        png = media.poster_pfp(big.strip(), small.strip())
        await msg.answer_photo(BufferedInputFile(png, filename="poster.png"),
                               caption="🔢 آماده شد. برای قالب رنگی دیگر: "
                                       "«🎨 عکس رنگی».",
                               reply_markup=K.back("cat:E"))
        return

    if mode in ("short", "paste"):
        await state.clear()
        try:
            if mode == "short":
                out = await asyncio.to_thread(extras.shorten, text)
                body = f"🔗 <code>{out}</code>\n<i>{len(text)} → {len(out)} کاراکتر</i>"
            else:
                out = await asyncio.to_thread(extras.pastebin, text)
                body = f"📋 {out}\n<i>{len(text)} کاراکتر آپلود شد</i>"
            await msg.answer(body, reply_markup=K.back("cat:I"))
        except ValueError as e:
            await msg.answer(f"❌ {e}", reply_markup=K.back("cat:I"))
        except Exception as e:                                   # noqa: BLE001
            await msg.answer(f"❌ سرویس پاسخ نداد ({type(e).__name__}).",
                             reply_markup=K.back("cat:I"))
        return

    if mode == "sem":
        rows = await db.recent_msgs(msg.from_user.id, 800)
        await state.clear()
        if not rows:
            await msg.answer("آرشیوی نیست. اول کمی چت کن 😉", reply_markup=K.back("cat:H"))
            return
        docs = [r["text"] for r in rows]
        hits = backup.search(text, docs, top_k=6)
        if not hits:
            await msg.answer("چیزی نزدیک به این پیدا نشد.", reply_markup=K.back("cat:H"))
            return
        body = "\n\n".join(f"• <b>{round(sc * 100)}%</b> — {docs[i][:110]}"
                            for sc, i in hits)
        await msg.answer(f"🧠 <b>نزدیک‌ترین‌ها</b> به «{text}»:\n\n{body}",
                         reply_markup=K.back("cat:H"))
        return

    if mode == "bio":
        await S.set_value(msg.from_user.id, "profile.bio", text)
        await state.clear()
        await msg.answer("✅ قالب بیو ذخیره شد. جاهای خالی: "
                         "<code>{time}</code> <code>{date}</code> <code>{weekday}</code> "
                         "<code>{name}</code>", reply_markup=K.back("cat:E"))
        return

    await state.clear()


# ── C: ابزارهای متن ────────────────────────────────────────────────────────
@router.callback_query(F.data.startswith("tool:"))
async def tool_router(cq: CallbackQuery, state: FSMContext) -> None:
    tool = (cq.data or "tool:ping").split(":")[1]
    uid = cq.from_user.id
    if tool == "ping":
        await show(cq, "🏓 پونگ! ربات سالم است.", K.HOME)
        return
    if tool == "sum":
        await state.update_data(mode="sum")
        await state.set_state(Flow.text)
        await show(cq, "🧾 متن (یا چند پیام) را بفرست تا خلاصه‌اش کنم.\n"
                       "<i>آفلاین و بدون کلید کار می‌کند.</i>", K.back("cat:I"))
        return
    if tool == "short":
        await state.update_data(mode="short")
        await state.set_state(Flow.text)
        await show(cq, "🔗 لینک را بفرست تا کوتاه شود.", K.back("cat:I"))
        return
    if tool == "paste":
        await state.update_data(mode="paste")
        await state.set_state(Flow.text)
        await show(cq, "📋 متنی که می‌خواهی پیست شود را بفرست.", K.back("cat:I"))
        return
    if tool == "id":
        await show(cq, f"🆔 آی‌دی تو: <code>{uid}</code>", K.HOME)
        return
    if tool == "time":
        await show(cq, f"🕐 {datetime.now():%Y-%m-%d %H:%M}", K.HOME)
        return
    if tool in ("emoji", "correct", "translate", "style", "stats"):
        await state.update_data(mode=tool)
        await state.set_state(Flow.text)
        await show(cq, "✍️ متن را بفرست:", K.back("cat:C"))
        return
    # ── ابزارهای تکمیلی ──
    if tool in ("calc", "qr", "ask"):
        await state.update_data(mode=tool)
        await state.set_state(Flow.text)
        prompts = {"calc": "🧮 عبارت را بفرست (مثال: <code>(2+3)*4^2</code>)",
                   "qr": "🔳 متن یا لینک را بفرست تا QR بسازم.",
                   "ask": "🤖 سوالت را بفرست (نیاز به OPENAI_API_KEY)."}
        await show(cq, prompts[tool], K.back("cat:I"))
        return
    if tool == "ocr":
        await state.update_data(mode="ocr_photo")
        await show(cq, "🔤 عکس حاوی متن را بفرست (OCR).", K.back("cat:I"))
        return
    if tool == "pdf":
        await state.update_data(mode="pdf")
        await show(cq, "📄 فایل PDF را بفرست تا اطلاعات و صفحه‌ی اولش را بدهم.",
                   K.back("cat:I"))
        return
    await show(cq, "؟", K.HOME)


async def run_text_tool(msg: Message, tool: str, text: str) -> None:
    uid = msg.from_user.id
    s = await S.load(uid)
    if tool == "emoji":
        out = texttools.emojify(text, s["text.emoji_density"], s["text.emoji_mode"])
        await msg.answer(f"😄 {out}", reply_markup=K.kb(
            [[("➕ شدت بیشتر", "set:text.emoji_density:+1"),
              ("➖ شدت کمتر", "set:text.emoji_density:-1")],
             [("✅ غلط‌گیری همین متن", "tool:correct")], K.HOME]))
    elif tool == "correct":
        fixed, fixes = texttools.autocorrect(text)
        body = f"✅ <b>نسخه درست:</b>\n{fixed}"
        if fixes:
            body += "\n\n<b>تغییرات:</b>\n" + "\n".join(f"• {f}" for f in fixes[:8])
        await msg.answer(body, reply_markup=K.kb([[("🎨 بازنویسی سبک", "tool:style")], K.HOME]))
    elif tool == "translate":
        try:
            out = await llm.translate(text, s["text.lang"])
            await msg.answer(f"🌐 {out}", reply_markup=K.HOME)
        except llm.NotConfigured as e:
            await msg.answer(str(e), reply_markup=K.HOME)
    elif tool == "style":
        rows = [[(label, f"style:{code}")] for code, label in texttools.STYLE_LABELS.items()]
        await msg.answer("🎨 سبک را انتخاب کن:", reply_markup=K.kb(rows + [K.HOME]))
    elif tool == "stats":
        st = texttools.stats(text)
        await msg.answer("📊 " + " · ".join(f"{k}: {v}" for k, v in st.items()),
                         reply_markup=K.HOME)
    await state_clear_if_any(msg)





@router.callback_query(F.data.startswith("style:"))
async def style_apply(cq: CallbackQuery, state: FSMContext) -> None:
    style = (cq.data or "style:formal").split(":")[1]
    data = await state.get_data()
    src = data.get("last")
    if not src:
        await show(cq, "اول یک متن بفرست (بخش متن).", K.back("cat:C"))
        return
    out = texttools.restyle(src, style)
    await show(cq, f"🎨 <b>{texttools.STYLE_LABELS.get(style, style)}</b>\n\n{out}",
               K.kb([[("🔁 سبک دیگر", "tool:style")], K.HOME]))


# ── D: بازی ────────────────────────────────────────────────────────────────
@router.callback_query(F.data.startswith("game:"))
async def game_new(cq: CallbackQuery, state: FSMContext) -> None:
    parts = (cq.data or "").split(":")
    kind = parts[1]
    chat_key = f"bot:{cq.message.chat.id}"                        # type: ignore[union-attr]
    uid = cq.from_user.id
    if kind == "ttt":
        vs_ai = (parts[2] if len(parts) > 2 else "ai") == "ai"
        g = games.create("ttt", chat_key, uid, vs_ai=vs_ai, difficulty="hard")
        if not vs_ai:
            games.GAMES["ttt"].join(g, uid)
        await draw_game(cq, g)
        return
    g = games.create(kind, chat_key, uid)
    if kind in ("wordle", "guess"):        # این‌ها ورودی متنی می‌خواهند
        await state.set_state(Flow.game)
        await state.update_data(kind=kind, chat_key=chat_key)
    text, kb = games.render(kind, g)
    await show(cq, text, K.kb(kb) if kb else None)


async def draw_game(cq: CallbackQuery, g: games.Game, note: str = "") -> None:
    text, rows = games.render(g.kind, g)
    if note:
        text = f"{note}\n\n{text}"
    await show(cq, text, K.kb(rows) if rows else None)


@router.callback_query(F.data.startswith(("ttt:", "wordle:", "guess:", "dungeon:")))
async def game_move(cq: CallbackQuery, state: FSMContext) -> None:
    kind = (cq.data or "").split(":")[0]
    chat_key = f"bot:{cq.message.chat.id}"                        # type: ignore[union-attr]
    g = games.get(kind, chat_key)
    if not g:
        await cq.answer("بازی فعال نیست.", show_alert=True)
        return
    if (cq.data or "").endswith(":new"):
        data = await state.get_data()
        g = games.create(kind, chat_key, cq.from_user.id)
        await state.set_state(Flow.game)
        await state.update_data(kind=kind, chat_key=chat_key)
        await draw_game(cq, g)
        return
    ok, msg = games.handle(kind, g, cq.from_user.id, cq.data or "")
    if not ok:
        await cq.answer(msg, show_alert=True)
        return
    if g.finished:
        res = {"win": "win", "loss": "loss", "draw": "draw"}.get(g.result, "draw")
        await db.record_score(cq.from_user.id, kind, res)
    await draw_game(cq, g, msg)


@router.message(Flow.game)
async def game_input(msg: Message, state: FSMContext) -> None:
    data = await state.get_data()
    kind = data.get("kind")
    chat_key = data.get("chat_key")
    g = games.get(kind, chat_key)
    if not g:
        await state.clear()
        return
    ok, note = games.handle(kind, g, msg.from_user.id, "", msg.text or "")
    if not ok:
        await msg.answer(f"❌ {note}")
        return
    text, rows = games.render(kind, g)
    await msg.answer(f"{note}\n\n{text}",
                     reply_markup=K.kb(rows) if rows else K.games_menu())
    if g.finished:
        await db.record_score(msg.from_user.id, kind, g.result or "draw")
        await state.clear()


@router.callback_query(F.data == "scores")
async def scores(cq: CallbackQuery) -> None:
    rows = await db.my_scores(cq.from_user.id)
    if not rows:
        await show(cq, "هنوز بازی‌ای ثبت نشده.", K.back("cat:D"))
        return
    body = "\n".join(f"🎮 {r['game']}: برد {r['wins']} · باخت {r['losses']} · "
                     f"مساوی {r['draws']}" for r in rows)
    await show(cq, f"📊 <b>امتیازهای تو</b>\n{body}", K.back("cat:D"))


# ── E: پروفایل ─────────────────────────────────────────────────────────────
@router.callback_query(F.data == "prof:clock")
async def prof_clock(cq: CallbackQuery) -> None:
    png = media.clock_pfp(None)
    await cq.answer()
    await cq.message.answer_photo(                                # type: ignore[union-attr]
        BufferedInputFile(png, filename="clock.png"),
        caption="🕒 عکس پروفایل با ساعت زنده ساخته شد.\n"
                "برای گذاشتن روی اکانت: اتصال اکانت لازم است.",
        reply_markup=K.kb([[("🔁 ساخت دوباره", "prof:clock")], K.HOME]))


@router.callback_query(F.data == "prof:bio")
async def prof_bio(cq: CallbackQuery, state: FSMContext) -> None:
    await state.update_data(mode="bio")
    await state.set_state(Flow.text)
    s = await S.load(cq.from_user.id)
    await show(cq, f"📝 قالب فعلی:\n<code>{s['profile.bio']}</code>\n\n"
                   "قالب جدید را بفرست. متغیرها: {time} {date} {weekday} {name}",
               K.back("cat:E"))


@router.callback_query(F.data == "prof:rotate")
async def prof_rotate(cq: CallbackQuery) -> None:
    s = await S.load(cq.from_user.id)
    await show(cq, f"🔁 چرخش عکس هر <b>{s['profile.rotate_min']}</b> دقیقه تنظیم شده.\n"
                   "برای تغییر از دکمه‌های زیر استفاده کن.",
               K.kb([[("➖ کمتر", "set:profile.rotate_min:-1"),
                      ("➕ بیشتر", "set:profile.rotate_min:+1")], K.HOME]))


# ── K: تنظیمات ─────────────────────────────────────────────────────────────
@router.callback_query(F.data.startswith("setg:"))
async def settings_group(cq: CallbackQuery) -> None:
    grp = (cq.data or "setg:").split(":", 1)[1]
    uid = cq.from_user.id
    if grp == "reset":
        await db.reset_settings(uid)
        w = manager.worker(uid)
        if w:
            await w.reload_settings()
        await show(cq, "🔄 همه‌ی تنظیمات به پیش‌فرض برگشت.", K.settings_menu())
        return
    s = await S.load(uid)
    grp = grp or None
    if grp is None:
        await show(cq, "⚙️ دسته‌ی تنظیمات:", K.settings_menu())
        return
    lines = [f"• {S.label(k, s[k])}" for k in S.FIELDS if k.startswith(grp + ".")]
    await show(cq, f"⚙️ <b>تنظیمات {K.GROUP_TITLES.get(grp, grp)}</b>\n"
                   + "\n".join(lines) + "\n\nبا ➕/➖ تغییر بده:",
               K.settings_menu(grp))


@router.callback_query(F.data.startswith("set:"))
async def settings_set(cq: CallbackQuery) -> None:
    _, key, what = (cq.data or "").split(":", 2)
    uid = cq.from_user.id
    try:
        if what == "cycle" and key == "text.emoji_mode":
            modes = ["both", "inline", "end"]
            cur = (await S.load(uid))[key]
            await S.set_value(uid, key, modes[(modes.index(cur) + 1) % len(modes)])
        else:
            await S.bump(uid, key, 1 if what == "+1" else -1)
    except (KeyError, ValueError, IndexError):
        await cq.answer("این کلید با دکمه تغییر نمی‌کند (مقدار متنی است).", show_alert=True)
        return
    w = manager.worker(uid)
    if w:
        await w.reload_settings()
    s = await S.load(uid)
    grp = key.split(".")[0]
    lines = [f"• {S.label(k, s[k])}" for k in S.FIELDS if k.startswith(grp + ".")]
    await show(cq, f"⚙️ <b>{K.GROUP_TITLES.get(grp, grp)}</b>\n" + "\n".join(lines),
               K.settings_menu(grp))


# ── H: آرشیو ───────────────────────────────────────────────────────────────
@router.callback_query(F.data == "arch:search")
async def arch_search(cq: CallbackQuery, state: FSMContext) -> None:
    await state.update_data(mode="arch")
    await state.set_state(Flow.text)
    await show(cq, "🔎 چه چیزی را جستجو کنم؟", K.back("cat:H"))


# ── J: Panic ───────────────────────────────────────────────────────────────
@router.callback_query(F.data == "panic")
async def panic(cq: CallbackQuery) -> None:
    w = manager.worker(cq.from_user.id)
    if w and w.engine:
        w.engine.stop()
    await db.audit(cq.from_user.id, "panic")
    await show(cq, "🚨 همه‌ی گیمیک‌ها متوقف شد.\nبرای قطع کامل اکانت دکمه‌ی زیر را بزن.",
               K.kb([[("🔌 قطع اتصال", "acc:disconnect")], K.HOME]))


# ── تصاویر ─────────────────────────────────────────────────────────────────
@router.message(F.photo | F.sticker)
async def on_image(msg: Message, state: FSMContext) -> None:
    data = await state.get_data()
    if data.get("mode") == "story":
        w = manager.worker(msg.from_user.id)
        buf = io.BytesIO()
        await msg.bot.download(msg.photo[-1] if msg.photo else msg.sticker, buf)  # type: ignore[arg-type]
        if not w:
            await msg.answer("اکانت وصل نیست.", reply_markup=K.no_account())
            return
        ok = await extras.post_story(w.client, buf.getvalue(), "")
        await msg.answer("📸 استوری گذاشته شد." if ok else "❌ استوری نشد (پریمیوم لازم است؟).",
                         reply_markup=K.back("cat:L"))
        await state.clear()
        return
    if data.get("mode") == "ocr_photo":
        buf = io.BytesIO()
        await msg.bot.download(msg.photo[-1] if msg.photo else msg.sticker, buf)  # type: ignore[arg-type]
        try:
            out = extras.ocr(buf.getvalue())
            await msg.answer(f"🔤 {out[:3500] or 'متنی پیدا نشد.'}", reply_markup=K.back("cat:I"))
        except RuntimeError as e:
            await msg.answer(f"❌ {e}", reply_markup=K.back("cat:I"))
        await state.clear()
        return
    mode = data.get("img")
    if not mode:
        await msg.answer("عکس را دریافت کردم. اول از منوی «عکس و استیکر» یک عمل "
                         "انتخاب کن.", reply_markup=K.back("cat:F"))
        return
    buf = io.BytesIO()
    await msg.bot.download(msg.photo[-1] if msg.photo else msg.sticker, buf)  # type: ignore[arg-type]
    raw = buf.getvalue()
    try:
        if mode == "sticker":
            out = media.to_sticker(raw)
            await msg.answer_sticker(BufferedInputFile(out, filename="s.webp"))
        elif mode == "text":
            out = media.text_on_image(raw, data.get("caption") or "فرانسوی")
            await msg.answer_photo(BufferedInputFile(out, filename="meme.png"))
        elif mode == "filt":
            out = media.apply_filter(raw, data.get("filt") or "grayscale")
            await msg.answer_photo(BufferedInputFile(out, filename="filter.png"))
        elif mode == "meme":
            cap = (msg.caption or "").strip()
            top, _, bottom = cap.partition("|")
            out = media.meme(raw, top.strip(), bottom.strip())
            await msg.answer_photo(BufferedInputFile(out, filename="meme.png"),
                                   caption="😂 میم ساخته شد. برای قالب دیگر: «بالا | پایین»",
                                   reply_markup=K.back("cat:F"))
        elif mode == "bg":
            out = media.remove_bg(raw)
            pct = round(media.alpha_ratio(out) * 100)
            await msg.answer_document(
                BufferedInputFile(out, filename="no-bg.png"),
                caption=f"🪄 پس‌زمینه حذف شد — {pct}٪ عکس شفاف شد.\n"
                        f"<i>PNG شفاف؛ در استیکر/عکس پروفایل استفاده کن.</i>",
                reply_markup=K.back("cat:F"))
    except Exception as e:                                       # noqa: BLE001
        await msg.answer(f"❌ نشد: {type(e).__name__}")


@router.callback_query(F.data.startswith("img:"))
async def img_menu(cq: CallbackQuery, state: FSMContext) -> None:
    what = (cq.data or "img:").split(":")[1]
    await state.update_data(img=what)
    if what == "meme":
        await show(cq, "😂 <b>میم‌ساز</b>\n\nعکس را با این کپشن بفرست:\n"
                       "<code>متن بالا | متن پایین</code>\n"
                       "اگر فقط یک متن بدهی، بالای عکس می‌نشیند.",
                   K.back("cat:F"))
        return
    if what == "filters":
        rows = [[(n, f"filt:{n}")] for n in media.FILTERS]
        await show(cq, "🎨 فیلتر:", K.kb(rows + [K.HOME]))
        return
    await show(cq, "📷 حالا عکس را بفرست:", K.back("cat:F"))


@router.callback_query(F.data.startswith("filt:"))
async def filt(cq: CallbackQuery, state: FSMContext) -> None:
    name = (cq.data or "").split(":")[1]
    await state.update_data(img="filt", filt=name)
    await show(cq, f"🎨 فیلتر «{name}» — عکس را بفرست.", K.back("cat:F"))


# ── سقوط آزاد ──────────────────────────────────────────────────────────────
@router.message(Command("cancel"))
async def cancel(msg: Message, state: FSMContext) -> None:
    await state.clear()
    await msg.answer("لغو شد.", reply_markup=K.home(True))



# ═══════════════════════════════════════════════════════════════════════════
#  G — مدیریت گروه (با انتخاب گروه از لیست خودِ کاربر)
# ═══════════════════════════════════════════════════════════════════════════
@router.callback_query(F.data == "grp:pick")
async def group_pick(cq: CallbackQuery) -> None:
    w = manager.worker(cq.from_user.id)
    if not w:
        await show(cq, "اول اکانتت را وصل کن.", K.no_account())
        return
    chats = [c for c in await w.recent_chats(20) if c["is_group"]]
    if not chats:
        await show(cq, "گروهی در لیست تو پیدا نشد.", K.back("cat:G"))
        return
    await show(cq, "👥 کدام گروه؟", K.chat_picker(chats, "grp"))


async def refresh_group(cq: CallbackQuery, chat_id: int) -> None:
    cfg = grouptools.cfg_with_defaults(await db.group_cfg(cq.from_user.id, chat_id))
    on = {k: bool(cfg.get(k)) for k in ("antilink", "antiforward", "antibot",
                                       "welcome", "captcha", "typing_watch",
                                       "fed_enforce")}
    text = (f"🛡 <b>مدیریت گروه</b> <code>{chat_id}</code>\n"
            f"ضدفلود: {cfg['antiflood']} پیام/۱۰ثانیه · سقف اخطار: {cfg['warn_limit']} "
            f"· مجازات: {grouptools.WARN_ACTIONS.get(cfg['warn_action'], cfg['warn_action'])}\n"
            f"قفل‌ها: {', '.join(cfg['locks']) or 'هیچ'}")
    await show(cq, text, K.group_menu(str(chat_id), on, cfg["locks"]))


@router.callback_query(F.data.startswith("gset:"))
async def group_set(cq: CallbackQuery, state: FSMContext) -> None:
    key = (cq.data or "").split(":", 1)[1]
    data = await state.get_data()
    chat_id = int(data.get("group_chat") or 0)
    if not chat_id:
        await show(cq, "اول گروه را انتخاب کن.", K.back("cat:G"))
        return
    cfg = grouptools.cfg_with_defaults(await db.group_cfg(cq.from_user.id, chat_id))
    if key == "warn_action":
        order = ["mute", "ban", "kick"]
        nxt = order[(order.index(cfg["warn_action"]) + 1) % 3] if cfg["warn_action"] in order else "mute"
        await db.set_group_cfg(cq.from_user.id, chat_id, "warn_action", nxt)
    else:
        await db.set_group_cfg(cq.from_user.id, chat_id, key, not cfg.get(key))
    await refresh_group(cq, chat_id)


@router.callback_query(F.data.startswith("glock:"))
async def group_lock(cq: CallbackQuery, state: FSMContext) -> None:
    name = (cq.data or "").split(":", 1)[1]
    data = await state.get_data()
    chat_id = int(data.get("group_chat") or 0)
    if not chat_id:
        await show(cq, "اول گروه را انتخاب کن.", K.back("cat:G"))
        return
    cfg = grouptools.cfg_with_defaults(await db.group_cfg(cq.from_user.id, chat_id))
    try:
        cfg = grouptools.toggle_lock(cfg, name)
    except KeyError:
        await cq.answer("قفل ناشناخته", show_alert=True)
        return
    await db.set_group_cfg(cq.from_user.id, chat_id, "locks", cfg["locks"])
    await refresh_group(cq, chat_id)


@router.callback_query(F.data.startswith("setgflood:"))
async def group_flood(cq: CallbackQuery, state: FSMContext) -> None:
    data = await state.get_data()
    chat_id = int(data.get("group_chat") or 0)
    if not chat_id:
        await show(cq, "اول گروه را انتخاب کن.", K.back("cat:G"))
        return
    cfg = grouptools.cfg_with_defaults(await db.group_cfg(cq.from_user.id, chat_id))
    d = 1 if (cq.data or "").endswith("+1") else -1
    val = max(0, min(20, int(cfg["antiflood"]) + d))
    await db.set_group_cfg(cq.from_user.id, chat_id, "antiflood", val)
    await refresh_group(cq, chat_id)


@router.callback_query(F.data.startswith("setgwarn:"))
async def group_warn(cq: CallbackQuery, state: FSMContext) -> None:
    data = await state.get_data()
    chat_id = int(data.get("group_chat") or 0)
    if not chat_id:
        await show(cq, "اول گروه را انتخاب کن.", K.back("cat:G"))
        return
    cfg = grouptools.cfg_with_defaults(await db.group_cfg(cq.from_user.id, chat_id))
    d = 1 if (cq.data or "").endswith("+1") else -1
    await db.set_group_cfg(cq.from_user.id, chat_id, "warn_limit",
                           max(1, min(10, int(cfg["warn_limit"]) + d)))
    await refresh_group(cq, chat_id)


# ═══════════════════════════════════════════════════════════════════════════
#  L — افکت، اسپویلر، درافت، استوری
# ═══════════════════════════════════════════════════════════════════════════
@router.callback_query(F.data.startswith("eff:"))
async def effect_pick(cq: CallbackQuery, state: FSMContext) -> None:
    emoji = (cq.data or "eff:🎉").split(":", 1)[1]
    w = manager.worker(cq.from_user.id)
    if not w:
        await show(cq, "اول اکانتت را وصل کن.", K.no_account())
        return
    await state.update_data(emoji=emoji)
    await show(cq, f"🎆 افکت {emoji} — چت مقصد:", 
               K.chat_picker(await w.recent_chats(10), f"eff:{emoji}"))


@router.callback_query(F.data.in_({"spoil", "draft"}))
async def spoil_draft_pick(cq: CallbackQuery, state: FSMContext) -> None:
    w = manager.worker(cq.from_user.id)
    if not w:
        await show(cq, "اول اکانتت را وصل کن.", K.no_account())
        return
    action = cq.data or "spoil"
    await show(cq, "چت مقصد:", K.chat_picker(await w.recent_chats(10), action))


@router.callback_query(F.data == "story")
async def story_info(cq: CallbackQuery, state: FSMContext) -> None:
    await state.update_data(mode="story")
    await show(cq, "📸 عکسی که می‌خواهی استوری شود را بفرست.", K.back("cat:L"))


@router.callback_query(F.data == "react_info")
async def react_info(cq: CallbackQuery) -> None:
    await show(cq, "🔥 ری‌اکشن روی یک پیام خاص فقط از داخل چت ممکن است:\n"
                   "روی پیام ریپلای کن و بزن <code>.ری‌اکشن 🔥</code>\n"
                   "در ربات امکان انتخاب پیام وجود ندارد (محدودیت Bot API نیست، "
                   "محدودیت انتخاب هدف است).", K.back("cat:L"))


# ═══════════════════════════════════════════════════════════════════════════
#  I — ابزارها
# ═══════════════════════════════════════════════════════════════════════════
async def run_text_extras(msg: Message, mode: str, text: str, data: dict) -> None:
    uid = msg.from_user.id
    if mode == "calc":
        try:
            await msg.answer(f"🧮 = <b>{extras.fmt_num(extras.calc(text))}</b>",
                             reply_markup=K.back("cat:I"))
        except (ValueError, SyntaxError):
            await msg.answer("❌ عبارت معتبر نیست.", reply_markup=K.back("cat:I"))
    elif mode == "qr":
        png = extras.qr_png(text)
        await msg.answer_photo(BufferedInputFile(png, filename="qr.png"),
                               reply_markup=K.back("cat:I"))
    elif mode == "ask":
        try:
            out = await llm.chat(text)
            await msg.answer(f"🤖 {out[:3500]}", reply_markup=K.back("cat:I"))
        except llm.NotConfigured as e:
            await msg.answer(str(e), reply_markup=K.back("cat:I"))
    elif mode == "ocr_text":
        await msg.answer("؟", reply_markup=K.back("cat:I"))
    elif mode in ("effect", "spoil", "draft"):
        w = manager.worker(uid)
        cid = int(data.get("chat") or 0)
        if not w or not cid:
            await msg.answer("اکانت یا چت انتخاب نشده.", reply_markup=K.back("cat:L"))
            return
        try:
            if mode == "effect":
                ok = await extras.send_with_effect(w.client, cid, text,
                                                   data.get("emoji") or "🎉")
                note = "🎆 با افکت ارسال شد." if ok else "ارسال شد (افکت پشتیبانی نشد)."
            elif mode == "spoil":
                await w.client.send_message(cid, extras.spoiler(text), parse_mode="html")
                note = "🙈 اسپویلر ارسال شد."
            else:
                ok = await extras.ghost_draft(w.client, cid, text, 6)
                note = "🖋 درافت زنده اجرا شد." if ok else "کلاینت درافت را نپذیرفت."
            await msg.answer(note, reply_markup=K.back("cat:L"))
        except Exception as e:                                  # noqa: BLE001
            await msg.answer(f"❌ {type(e).__name__}", reply_markup=K.back("cat:L"))


# ═══════════════════════════════════════════════════════════════════════════
#  J — بلک‌لیست چت‌ها
# ═══════════════════════════════════════════════════════════════════════════
@router.callback_query(F.data == "bl:list")
async def bl_list(cq: CallbackQuery) -> None:
    w = manager.worker(cq.from_user.id)
    if not w:
        await show(cq, "اول اکانتت را وصل کن.", K.no_account())
        return
    chats = await w.recent_chats(10)
    rows = []
    for c in chats:
        blocked = await db.is_blacklisted(cq.from_user.id, c["id"])
        rows.append([(("🚫 " if blocked else "✅ ") + (c["name"] or str(c["id"])),
                      f"bl:tog:{c['id']}")])
    rows.append([("⬅️ بازگشت", "cat:J"), ("🏠 منو", "home")])
    await show(cq, "🚫 هر چتی که علامت 🚫 دارد، فرانسوی در آن هیچ کاری نمی‌کند.", K.kb(rows))


@router.callback_query(F.data.startswith("bl:tog:"))
async def bl_toggle(cq: CallbackQuery) -> None:
    chat_id = int((cq.data or "").split(":")[2])
    on = await db.toggle_blacklist(cq.from_user.id, chat_id)
    await cq.answer("مسدود شد 🚫" if on else "آزاد شد ✅")
    await bl_list(cq)


# ═══════════════════════════════════════════════════════════════════════════
#  E — پروفایل: چرخش، کلون، بازگشت
# ═══════════════════════════════════════════════════════════════════════════
@router.callback_query(F.data == "prof:toggle_clock")
async def prof_toggle_clock(cq: CallbackQuery) -> None:
    s = await S.load(cq.from_user.id)
    await S.set_value(cq.from_user.id, "profile.clock", not s["profile.clock"])
    w = manager.worker(cq.from_user.id)
    if w:
        await w.reload_settings()
    s2 = await S.load(cq.from_user.id)
    await show(cq, "🕒 ساعت روی پروفایل " + ("روشن شد." if s2["profile.clock"] else "خاموش شد."),
               K.profile_menu(bool(s2["profile.clock"])))


@router.callback_query(F.data == "prof:poster")
async def prof_poster(cq: CallbackQuery, state: FSMContext) -> None:
    await state.update_data(mode="poster")
    await state.set_state(Flow.text)
    await show(cq, "🔢 <b>عکس شمارنده</b>\n\nیک خط بفرست؛ بخش اول بزرگ می‌شود:\n"
                   "<code>۱۲ | روز تا کنکور</code>\n"
                   "یا فقط <code>۴۲</code>.",
               K.back("cat:E"))


@router.callback_query(F.data == "prof:color")
async def prof_color(cq: CallbackQuery) -> None:
    rows = [[(n, f"pcol:{n}") for n in K.POSTER_COLORS_FA[:3]],
            [(n, f"pcol:{n}") for n in K.POSTER_COLORS_FA[3:]],
            [("⬅️ بازگشت", "cat:E")]]
    await show(cq, "🎨 یک رنگ انتخاب کن؛ عکس پروفایل با اسم فعلی‌ات ساخته می‌شود.",
               K.kb(rows))


@router.callback_query(F.data.startswith("pcol:"))
async def prof_color_pick(cq: CallbackQuery, state: FSMContext) -> None:
    color = (cq.data or "").split(":", 1)[1]
    data = await state.get_data()
    me_name = data.get("my_name") or "فرانسوی"
    png = media.poster_pfp(me_name, "فرانسوی", color)
    await cq.message.answer_photo(BufferedInputFile(png, filename="pfp.png"),
                                  caption=f"🎨 رنگ «{color}» — اگر پسندیدی، "
                                          "با `.پروفایل` روی اکانتت بگذار.",
                                  reply_markup=K.back("cat:E"))
    await cq.answer("ساخته شد")


@router.callback_query(F.data == "purge:ask")
async def purge_ask(cq: CallbackQuery) -> None:
    await show(cq, "🗑 <b>حذف کامل داده‌ها</b>\n\nاین کار همه‌ی پیام‌های ذخیره‌شده، "
                   "تنظیمات، امتیازها، لیست فدرال، اسنپ‌شات پروفایل و اتصال اکانت "
                   "را پاک می‌کند. <b>برگشت‌پذیر نیست.</b>",
               K.kb([[("⚠️ بله، همه‌چیز را پاک کن", "purge:go")],
                     [("⬅️ نه، برگرد", "cat:J")]]))


@router.callback_query(F.data == "purge:go")
async def purge_go(cq: CallbackQuery) -> None:
    uid = cq.from_user.id
    w = manager.worker(uid)
    if w:
        await manager.stop(uid)
    counts = await db.purge_user(uid)
    total = sum(counts.values())
    await show(cq, f"🧹 {total} ردیف پاک شد و اکانت قطع شد.\n"
                   "اگر دوباره خواستی، از اول اتصال بزن.",
               K.home(False))


@router.callback_query(F.data == "prof:clone")
async def prof_clone_info(cq: CallbackQuery) -> None:
    await show(cq, "🎭 کلون پروفایل: از داخل چت روی پروفایل طرف ریپلای کن و "
                   "<code>.کلون</code> را بزن. با <code>.بازگشت</code> به حالت قبل "
                   "برمی‌گردی (اسنپ‌شات خودکار گرفته می‌شود).", K.back("cat:E"))


@router.callback_query(F.data == "prof:revert")
async def prof_revert(cq: CallbackQuery) -> None:
    w = manager.worker(cq.from_user.id)
    if not w:
        await show(cq, "اکانت وصل نیست.", K.no_account())
        return
    ok, msg = await profile.revert(w.client, cq.from_user.id)
    await show(cq, msg, K.back("cat:E"))


# ═══════════════════════════════════════════════════════════════════════════
#  مستندات (PDF / OCR / استوری)
# ═══════════════════════════════════════════════════════════════════════════
@router.message(F.document)
async def on_document(msg: Message, state: FSMContext) -> None:
    data = await state.get_data()
    if data.get("mode") != "pdf":
        await msg.answer("فایل را گرفتم. اول از منوی 🧰 «اطلاعات PDF» را انتخاب کن.",
                         reply_markup=K.back("cat:I"))
        return
    buf = io.BytesIO()
    await msg.bot.download(msg.document, buf)                     # type: ignore[arg-type]
    raw = buf.getvalue()
    try:
        info = extras.pdf_info(raw)
        one = extras.pdf_split(raw, 1)
        await msg.answer(f"📄 {info['pages']} صفحه · {info['size']//1024}KB\n"
                         f"صفحه‌ی اول جدا شد 👇",
                         reply_markup=K.back("cat:I"))
        await msg.answer_document(BufferedInputFile(one, filename="page1.pdf"))
    except Exception as e:                                        # noqa: BLE001
        await msg.answer(f"❌ PDF خوانده نشد: {type(e).__name__}", reply_markup=K.back("cat:I"))
    await state.clear()


# ═══════════════════════════════════════════════════════════════════════════
#  جستجوی معنایی و خروجی آرشیو (H)
# ═══════════════════════════════════════════════════════════════════════════
@router.callback_query(F.data == "arch:sem")
async def arch_semantic(cq: CallbackQuery, state: FSMContext) -> None:
    await state.update_data(mode="sem")
    await state.set_state(Flow.text)
    await show(cq, "🧠 چه چیزی را (حتی با غلط املایی) پیدا کنم؟",
               K.back("cat:H"))


@router.callback_query(F.data == "arch:sum")
async def arch_summary(cq: CallbackQuery) -> None:
    rows = await db.recent_msgs(cq.from_user.id, 120)
    if len(rows) < 2:
        await show(cq, "برای خلاصه‌کردن حداقل چند پیام لازم است.", K.back("cat:H"))
        return
    texts = [r["text"] for r in reversed(rows)]
    out = texttools.summarize_chat(texts, 4)
    kw = "، ".join(texttools.keywords(" ".join(texts), 6))
    await show(cq, f"🧾 <b>خلاصه‌ی {len(rows)} پیام آخر</b>\n\n{out}\n\n"
                   f"<i>کلیدواژه‌ها: {kw}</i>", K.back("cat:H"))


@router.callback_query(F.data == "arch:export")
async def arch_export(cq: CallbackQuery, state: FSMContext) -> None:
    rows = await db.recent_msgs(cq.from_user.id, 2000)
    if not rows:
        await show(cq, "آرشیو خالی است؛ اول چند پیام رد و بدل کن.",
                   K.back("cat:H"))
        return
    st = backup.stats(rows)
    page = backup.export_html(rows, "آرشیو فرانسوی")
    data = backup.export_json(rows)
    await cq.message.answer_document(
        BufferedInputFile(page.encode("utf-8"), filename="matin-archive.html"),
        caption=(f"📦 <b>آرشیو HTML</b> — {st['messages']} پیام از "
                 f"{st['chats']} چت\n{st['chars']} کاراکتر\n"
                 f"فایل را در مرورگر باز کن؛ کامل آفلاین است."),
        parse_mode="HTML")
    await cq.message.answer_document(
        BufferedInputFile(data.encode("utf-8"), filename="matin-archive.json"),
        caption="🗂 همان آرشیو به شکل JSON (برای بکاپ/بازیابی).",
        reply_markup=K.back("cat:H"))
    await cq.answer("ساخته شد ✅")


@router.callback_query(F.data == "anim:info")
async def anim_info(cq: CallbackQuery) -> None:
    await show(cq, "✨ <b>انیمیشن تمام‌صفحه‌ی ایموجی</b>\n\n"
                   "همان چیزی که با زدن «❤» روی یک پیام ظاهر می‌شود.\n\n"
                   "از داخل چت روی پیام مورد نظر ریپلای کن و بزن:\n"
                   "<code>.انیمیشن 🎉</code>\n\n"
                   "ایموجی‌های پشتیبانی‌شده: " + " ".join(extras.EFFECTS.keys()),
               K.back("cat:L"))


# ═══════════════════════════════════════════════════════════════════════════
#  L — استارز و گیفت
# ═══════════════════════════════════════════════════════════════════════════
@router.callback_query(F.data == "stars:show")
async def stars_show(cq: CallbackQuery) -> None:
    w = manager.worker(cq.from_user.id)
    if not w:
        await show(cq, "اول اکانتت را وصل کن.", K.no_account())
        return
    await cq.answer("در حال خواندن از تلگرام…")
    try:
        bal = await gifts.stars_balance(w.client)
        rows = await gifts.my_gifts(w.client)
        body = gifts.format_balance(bal) + "\n\n" + gifts.format_gifts(rows)
    except gifts.StarsUnavailable as e:
        body = str(e)
    except Exception as e:                                       # noqa: BLE001
        body = f"❌ خواندن استارز نشد: {type(e).__name__}"
    await show(cq, "💫 <b>استارز و گیفت</b>\n\n" + body, K.back("cat:L"))


# ═══════════════════════════════════════════════════════════════════════════
#  G/J — بن فدرالی (فهرست و آزادسازی)
# ═══════════════════════════════════════════════════════════════════════════
@router.callback_query(F.data == "fed:list")
async def fed_list(cq: CallbackQuery) -> None:
    rows = await db.fed_list(cq.from_user.id, 40)
    kb_rows = [[(f"♻️ آزاد کردن {r['user_id']}", f"fed:unban:{r['user_id']}")]
               for r in rows[:15]]
    kb_rows.append([("⬅️ بازگشت", "cat:G"), K.HOME[0]])
    await show(cq, db_fed_text(rows),
               K.kb(kb_rows))


def db_fed_text(rows: list[dict]) -> str:
    head = ("🌐 <b>بن فدرالی</b>\n\nیک لیست مشترک بین همه‌ی گروه‌های تو: هر که "
            "اینجا باشد، در همه‌ی گروه‌ها اخراج می‌شود.\n\n"
            "برای افزودن: در چت روی پیام طرف ریپلای کن و بزن "
            "<code>.فدرال بن دلیل</code>\n\n")
    return head + ("🕊 لیست خالی است." if not rows else
                   f"⛔ {len(rows)} نفر:\n" + "\n".join(
                       f"• <code>{r['user_id']}</code>"
                       + (f" — {r['reason']}" if r.get("reason") else "")
                       for r in rows))


@router.callback_query(F.data.startswith("fed:unban:"))
async def fed_unban_click(cq: CallbackQuery) -> None:
    target = int((cq.data or "").split(":")[2])
    await db.fed_unban(cq.from_user.id, target)
    await cq.answer(f"{target} آزاد شد ✅")
    await fed_list(cq)


def build_dispatcher() -> Dispatcher:
    dp = Dispatcher()
    dp.include_router(mafia_ui.router)     # قبل از router: game:mafia و mafia:* را می‌گیرد
    dp.include_router(router)
    return dp
