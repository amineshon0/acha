# -*- coding: utf-8 -*-
"""ورکر اکانت کاربر — اینجاست که قابلیت‌ها «روی اکانت خودش» اجرا می‌شوند.

تصمیم طراحی مهم (طبق درخواست: بدون آی‌دی زدن):
 هر دستور در همان چتی زده می‌شود که اثر باید آنجا ظاهر شود،
 یا روی پیام طرف ریپلای می‌شود. هیچ‌جا لازم نیست chat_id بنویسی.
"""
from __future__ import annotations

import asyncio
import logging
import time
from typing import Any

from telethon import Button, TelegramClient, events
from telethon.errors import FloodWaitError, MessageNotModifiedError
from telethon.sessions import StringSession
from telethon.tl.functions.account import UpdateProfileRequest

from config import cfg
from core import games, settings as S, texttools
from core.db import db
from core.gimmicks import ACTION_FACTORY, ACTION_LABELS, GimmickBusy, GimmickEngine
from core import backup, extras, gifts, grouptools, llm, media, profile
from core.moderation import CaptchaManager
from core.grouptools import (MsgMeta, RateTracker, cfg_with_defaults, check,
                             in_night, render_welcome, toggle_lock, warn_outcome)

log = logging.getLogger("matin.userbot")

P = "."          # پیشوند دستور

HELP = """🤖 <b>متین روی اکانت تو</b>

<b>تایپینگ و اکشن جعلی</b> (در همین چت، یا با ریپلای روی پیام طرف)
<code>.تایپ 60</code> · <code>.ویس</code> · <code>.ویدیو</code> · <code>.عکس</code>
<code>.فایل</code> · <code>.استیکر</code> · <code>.لوکیشن</code> · <code>.بازی</code>
<code>.صحبت</code> (ویس‌چت) · <code>.ایمپورت</code> (نوار پیشرفت)

<b>نوشتن آرام</b>
<code>.بنویس متن دلخواه</code> → حرف‌به‌حرف با ویرایش
<code>.کلمه متن دلخواه</code> → هر کلمه یک پیام
<code>.خاموش</code> → توقف همه‌ی گیمیک‌های این چت

<b>متن</b> (روی پیام ریپلای کن)
<code>.ایموجی</code> · <code>.تصحیح</code> · <code>.ترجمه en</code>
<code>.سبک formal|casual|poetic|news|meme|child</code> · <code>.آمار</code>

<b>بازی</b>
<code>.دوز</code> (با ربات) · <code>.دوز 2</code> (دو نفره) · <code>.وردل</code> · <code>.عدد</code>

<b>گروه</b> (در گروه، ادمین باش)
<code>.قفل استیکر</code> · <code>.ضدلینک</code> · <code>.ضدفلود 5</code>
<code>.اخطار</code> (ریپلای) · <code>.حذف 20</code> · <code>.خوشامد روشن</code>
<code>.شب 23-7</code> · <code>.قفل‌ها</code>

<b>قابلیت‌های تازه</b>
<code>.افکت 🎉 متن</code> · <code>.اسپویلر متن</code> · <code>.ری‌اکشن 🔥</code> (ریپلای)
<code>.درافت متن</code> (تایپ بی‌ارسال) · <code>.استوری</code> (ریپلای روی عکس)

<b>ضد ربات / فدرال</b>
<code>.کپچا</code> (تازه‌وارد باید سؤال را حل کند) · <code>.فدرال بن دلیل</code> (ریپلای)
<code>.فدرال لیست</code> · <code>.فدرال آزاد</code>

<b>انیمیشن، میم، لینک</b>
<code>.انیمیشن 🎉</code> (ریپلای) · <code>.میم بالا | پایین</code> (ریپلای عکس)
<code>.کوتاه https://…</code> · <code>.پیست متن</code> · <code>.تایپ‌بین</code>
<code>.پوستر ۱۲ | روز تا کنکور</code> · <code>.خلاصه</code> (ریپلای، آفلاین)

<b>آرشیو، معنا، استارز</b>
<code>.معنا کلمه</code> (با غلط املایی هم می‌گیرد) · <code>.آرشیو</code> (HTML)
<code>.استارز</code> · <code>.پس‌زمینه</code> (ریپلای روی عکس)

<b>ابزار</b>
<code>.منو</code> · <code>.پاک 15</code> · <code>.جستجو کلمه</code>
<code>.محاسبه 2^10</code> · <code>.کیوآر متن</code> · <code>.کلون</code> (ریپلای)
<code>.بازگشت</code> · <code>.ساعت‌روشن</code> · <code>.دوز 2</code> · <code>.دانجن</code>
<code>.یادآور 10 جلسه</code> · <code>.پروفایل</code> · <code>.عکسساعت</code>
"""


class AccountWorker:
    def __init__(self, uid: int, session_str: str) -> None:
        self.uid = uid
        self.session_str = session_str
        self.client: TelegramClient | None = None
        self.settings: dict[str, Any] = {}
        self.engine: GimmickEngine | None = None
        self.games: dict[int, games.Game] = {}      # chat_id → بازی فعال
        self.running = False
        self._reminder_task: asyncio.Task | None = None
        self._rotate_task: asyncio.Task | None = None
        self.group_cache: dict[int, dict[str, Any]] = {}
        self._admin_cache: dict[int, tuple[float, bool]] = {}
        self._fed_cache: dict[int, tuple[float, bool]] = {}
        self._typing_seen: dict[tuple[int, int], float] = {}
        self.captcha = CaptchaManager()
        self._captcha_task: asyncio.Task | None = None
        self.rate = RateTracker()
        self.rot_state = profile.RotateState()

    # ── چرخه عمر ─────────────────────────────────────────────────────────────
    async def start(self) -> tuple[bool, str]:
        try:
            self.client = TelegramClient(StringSession(self.session_str),
                                         cfg.api_id, cfg.api_hash)
            await self.client.connect()
            if not await self.client.is_user_authorized():
                return False, "session منقضی شده؛ دوباره وصل کن."
            me = await self.client.get_me()
            self.settings = await S.load(self.uid)
            self.engine = GimmickEngine(self.client, self.uid, self.settings)
            self._register()
            self.running = True
            self._reminder_task = asyncio.create_task(self._reminder_loop())
            self._rotate_task = asyncio.create_task(self._rotate_loop())
            self._captcha_task = asyncio.create_task(self._captcha_loop())
            log.info("worker up for %s (@%s)", self.uid, me.username)
            return True, "ok"
        except Exception as e:                                     # noqa: BLE001
            log.exception("worker start failed")
            return False, f"اتصال ناموفق: {type(e).__name__}"

    async def stop(self) -> None:
        self.running = False
        if self.engine:
            self.engine.stop()
        for t in (self._reminder_task, self._rotate_task, self._captcha_task):
            if t:
                t.cancel()
        if self.client:
            try:
                await self.client.disconnect()
            except Exception:                                      # noqa: BLE001
                pass

    async def reload_settings(self) -> None:
        self.settings = await S.load(self.uid)
        if self.engine:
            self.engine.s = self.settings

    # ── ثبت هندلرها ──────────────────────────────────────────────────────────
    def _register(self) -> None:
        assert self.client

        @self.client.on(events.NewMessage(outgoing=True))
        async def on_outgoing(event: events.NewMessage.Event) -> None:
            text = (event.raw_text or "").strip()
            if not text.startswith(P):
                await self._maybe_save(event)
                return
            try:
                await self.handle_command(event, text[len(P):].strip())
            except FloodWaitError as e:
                await event.reply(f"⏳ تلگرام {e.seconds} ثانیه محدودم کرد.")
            except Exception as e:                                 # noqa: BLE001
                log.exception("command failed")
                await event.reply(f"❌ خطا: {type(e).__name__}")

        @self.client.on(events.NewMessage(incoming=True))
        async def on_incoming(event: events.NewMessage.Event) -> None:
            await self._maybe_save(event)
            await self._maybe_game_input(event)
            await self._maybe_group_guard(event)

        @self.client.on(events.ChatAction())
        async def on_action(event: events.ChatAction.Event) -> None:
            await self._maybe_welcome(event)
            await self._maybe_captcha(event)

        @self.client.on(events.CallbackQuery())
        async def on_button(event: events.CallbackQuery.Event) -> None:
            await self.handle_button(event)

        @self.client.on(events.Raw())
        async def on_raw(update: Any) -> None:
            await self._maybe_typing_watch(update)

    # ── ذخیره خودکار برای جستجو ─────────────────────────────────────────────
    async def _maybe_save(self, event: Any) -> None:
        if not self.settings.get("general.autosave", True):
            return
        try:
            sender = ""
            if event.sender:
                sender = getattr(event.sender, "username", "") or str(event.sender_id)
            await db.save_msg(self.uid, event.chat_id, event.id, sender,
                              event.raw_text or "", "text")
        except Exception:                                          # noqa: BLE001
            pass

    # ── پردازش دستور ────────────────────────────────────────────────────────
    async def handle_command(self, event: Any, body: str) -> None:
        assert self.engine
        chat = await event.get_chat()
        chat_id = event.chat_id
        parts = body.split(" ", 1)
        cmd = parts[0].strip()
        arg = parts[1].strip() if len(parts) > 1 else ""
        reply = await event.get_reply_message()

        # ── راهنما و منو
        if cmd in ("راهنما", "help", "start"):
            await event.respond(HELP)
            return
        if cmd in ("منو", "menu"):
            await event.respond("🤖 منوی متین:", buttons=self._main_menu())
            return

        # ── اکشن‌های جعلی
        action_map = {
            "تایپ": "typing", "تایپینگ": "typing", "ویس": "voice", "ویدیو": "video",
            "ویدیوگرد": "round", "عکس": "photo", "فایل": "document", "استیکر": "sticker",
            "لوکیشن": "location", "مخاطب": "contact", "بازی": "game",
            "صحبت": "speaking", "ایمپورت": "import",
        }
        if cmd in action_map:
            seconds = int(arg) if arg.isdigit() else int(self.settings.get("fake.duration", 60))
            try:
                await self.engine.fake_action(chat, action_map[cmd], seconds, chat_id=chat_id)
            except GimmickBusy as e:
                await event.reply(f"⛔ {e}")
                return
            await event.delete()
            return

        # ── نوشتن آرام
        if cmd in ("بنویس", "تایپ‌کن", "tw"):
            text = arg or (reply.raw_text if reply and reply.raw_text else "")
            if not text:
                await event.reply("متن را بعد از دستور بنویس: `.بنویس سلام`")
                return
            await event.delete()
            try:
                await self.engine.typewriter(chat, text, chat_id=chat_id)
            except GimmickBusy as e:
                await event.reply(f"⛔ {e}")
            return

        if cmd in ("کلمه", "کلمه‌به‌کلمه", "wbw"):
            text = arg or (reply.raw_text if reply and reply.raw_text else "")
            if not text:
                await event.reply("متن را بده: `.کلمه سلام چطوری`")
                return
            await event.delete()
            try:
                await self.engine.word_by_word(chat, text, chat_id=chat_id)
            except GimmickBusy as e:
                await event.reply(f"⛔ {e}")
            return

        if cmd in ("خاموش", "stop"):
            n = self.engine.stop(chat_id)
            await event.reply(f"🛑 {n} گیمیک متوقف شد." if n else "چیزی فعال نبود.")
            return

        # ── متن (روی ریپلای)
        if cmd in ("ایموجی", "emoji"):
            src = reply.raw_text if reply else arg
            if not src:
                await event.reply("روی یک پیام ریپلای کن یا متن بده.")
                return
            density = float(arg) if arg.replace(".", "").isdigit() else self.settings.get("text.emoji_density", 0.35)
            await event.respond(texttools.emojify(src, density, self.settings.get("text.emoji_mode", "both")))
            await event.delete()
            return

        if cmd in ("تصحیح", "correct"):
            src = reply.raw_text if reply else arg
            if not src:
                await event.reply("روی پیام ریپلای کن.")
                return
            fixed, fixes = texttools.autocorrect(src)
            body_txt = f"✅ {fixed}"
            if fixes:
                body_txt += "\n\n" + "\n".join(f"• {f}" for f in fixes[:6])
            await event.respond(body_txt)
            await event.delete()
            return

        if cmd in ("ترجمه", "translate"):
            src = reply.raw_text if reply else arg
            if not src:
                await event.reply("روی پیام ریپلای کن.")
                return
            target = arg if arg and arg != src else self.settings.get("text.lang", "fa")
            try:
                out = await llm.translate(src, target)
                await event.respond(f"🌐 {out}")
            except llm.NotConfigured as e:
                await event.reply(str(e))
            await event.delete()
            return

        if cmd in ("سبک", "style", "بازنویسی"):
            src = reply.raw_text if reply else arg
            style = arg if arg in texttools.STYLE_LABELS else self.settings.get("text.style", "formal")
            if reply is None and arg in texttools.STYLE_LABELS:
                src = reply.raw_text if reply else ""
            if not src:
                await event.reply("روی پیام ریپلای کن؛ مثال: `.سبک poetic`")
                return
            await event.respond(texttools.restyle(src, style))
            await event.delete()
            return

        if cmd in ("آمار", "stats"):
            src = reply.raw_text if reply else arg
            st = texttools.stats(src or "")
            await event.reply("📊 " + " · ".join(f"{k}: {v}" for k, v in st.items()))
            return

        # ── خودتخریب
        if cmd in ("پاک", "sdm"):
            seconds = int(arg) if arg.isdigit() else 15
            text = reply.raw_text if reply and reply.raw_text else "این پیام پاک می‌شود"
            await self.engine.selfdestruct(chat, text, seconds, chat_id=chat_id)
            await event.delete()
            return

        # ── بازی‌ها
        if cmd in ("دوز", "ttt"):
            two = arg in ("2", "دو", "دو‌نفره", "دونفره")
            g = games.create("ttt", f"acc{self.uid}:{chat_id}", self.uid,
                             vs_ai=not two, difficulty="hard")
            self.games[chat_id] = g
            await self._render_game(event, g)
            return

        if cmd in ("وردل", "wordle"):
            g = games.create("wordle", f"acc{self.uid}:{chat_id}", self.uid)
            self.games[chat_id] = g
            await self._render_game(event, g)
            return

        if cmd in ("عدد", "guess"):
            g = games.create("guess", f"acc{self.uid}:{chat_id}", self.uid)
            self.games[chat_id] = g
            await self._render_game(event, g)
            return

        # ── ابزارها
        if cmd == "جستجو":
            if not arg:
                await event.reply("مثال: `.جستجو قرارداد`")
                return
            rows = await db.search(self.uid, arg, 8)
            if not rows:
                await event.reply("چیزی پیدا نشد.")
                return
            body_txt = "\n\n".join(f"• {r['text'][:90]}" for r in rows)
            await event.reply(f"🔎 {len(rows)} نتیجه:\n\n{body_txt}")
            return

        if cmd == "یادآور":
            bits = arg.split(" ", 1)
            if len(bits) < 2 or not bits[0].isdigit():
                await event.reply("مثال: `.یادآور 10 جلسه ساعت ۵`")
                return
            run_at = time.time() + int(bits[0]) * 60
            await db.add_reminder(self.uid, chat_id, bits[1], run_at)
            await event.reply(f"⏰ {bits[0]} دقیقه دیگر یادت می‌اندازم.")
            return

        if cmd == "پروفایل":
            me = await self.client.get_me()
            await event.reply(f"👤 @{me.username} · {me.first_name}\n"
                              f"بیو: {me.about if hasattr(me, 'about') else '-'}")
            return

        if cmd in ("عکس‌ساعت", "عکسساعت"):
            await event.reply("این قابلیت از داخل خود ربات (بخش پروفایل) با دکمه اجرا می‌شود.")
            return

        # ── مدیریت گروه ─────────────────────────────────────────────────────
        if cmd in ("قفل", "lock"):
            if not event.is_group:
                await event.reply("این دستور مخصوص گروه است.")
                return
            if not await self._is_admin(event):
                await event.reply("👮 فقط ادمین‌ها.")
                return
            cfg = await self._group_cfg(chat_id)
            if not arg:
                await event.reply("🔒 قفل‌های فعلی: " +
                                  (", ".join(cfg["locks"]) or "هیچ") + "\n" +
                                  "مثال: `.قفل استیکر`")
                return
            try:
                cfg = toggle_lock(cfg, arg)
            except KeyError:
                await event.reply("گزینه‌های مجاز: " + ", ".join(grouptools.LOCK_LABELS))
                return
            await db.set_group_cfg(self.uid, chat_id, "locks", cfg["locks"])
            self.group_cache[chat_id] = cfg
            state = "بسته 🔒" if arg in cfg["locks"] else "باز 🔓"
            await event.reply(f"{grouptools.LOCK_LABELS.get(arg, arg)}: {state}")

        if cmd in ("ضدلینک", "antilink"):
            await self._toggle_group(chat_id, "antilink", event)
            return
        if cmd in ("ضدفوروارد", "antiforward"):
            await self._toggle_group(chat_id, "antiforward", event)
            return
        if cmd == "ضدفلود":
            n = int(arg) if arg.isdigit() else 5
            if not await self._require_admin(event):
                return
            await db.set_group_cfg(self.uid, chat_id, "antiflood", n)
            self.group_cache.pop(chat_id, None)
            await event.reply(f"🌊 ضدفلود: {n} پیام در ۱۰ ثانیه" if n else "🌊 ضدفلود خاموش شد.")

        if cmd == "خوشامد":
            if not await self._require_admin(event):
                return
            on = arg not in ("خاموش", "off", "0")
            await db.set_group_cfg(self.uid, chat_id, "welcome", on)
            self.group_cache.pop(chat_id, None)
            await event.reply("👋 خوش‌آمدگویی روشن شد." if on else "خوش‌آمدگویی خاموش شد.")

        if cmd == "شب":
            if not await self._require_admin(event):
                return
            if "-" not in arg:
                await event.reply("مثال: `.شب 23-7` (برای خاموش‌کردن: `.شب 0-0`)")
                return
            a, b = arg.split("-")[:2]
            await db.set_group_cfg(self.uid, chat_id, "night_start", int(a))
            await db.set_group_cfg(self.uid, chat_id, "night_end", int(b))
            self.group_cache.pop(chat_id, None)
            await event.reply(f"🌙 حالت شب: {a} تا {b}")

        if cmd == "اخطار":
            if not await self._require_admin(event) or not reply:
                if not reply:
                    await event.reply("روی پیام طرف ریپلای کن.")
                return
            cfg = await self._group_cfg(chat_id)
            n = await db.add_warn(chat_id, reply.sender_id)
            out = warn_outcome(cfg, n)
            text = f"⚠️ اخطار {n}/{cfg['warn_limit']}"
            if out:
                text += f"\n{out.text}"
                try:
                    if out.kind in ("mute", "ban"):
                        await self.client.edit_permissions(chat, reply.sender_id,
                                                           send_messages=False)
                except Exception:                              # noqa: BLE001
                    pass
            await event.reply(text)

        if cmd == "حذف":
            if not await self._require_admin(event):
                return
            n = min(int(arg) if arg.isdigit() else 10, 200)
            ids = [m.id async for m in self.client.iter_messages(chat_id, limit=n + 1)]
            await self.client.delete_messages(chat_id, ids)
            try:
                await event.delete()
            except Exception:                                  # noqa: BLE001
                pass
            return

        # ── قابلیت‌های تازه تلگرام ─────────────────────────────────────────
        if cmd == "افکت":
            emoji, _, body = arg.partition(" ")
            if not body:
                await event.reply("مثال: `.افکت 🎉 تبریک!`")
                return
            ok = await extras.send_with_effect(self.client, chat, body, emoji or "🎉")
            await event.reply("🎆 با افکت رفت." if ok else "ارسال شد (کلاینت افکت را نپذیرفت).")
            return

        if cmd == "اسپویلر":
            if not arg:
                await event.reply("متن را بده: `.اسپویلر راز`")
                return
            await self.client.send_message(chat, extras.spoiler(arg), parse_mode="html")
            return

        if cmd == "ری‌اکشن":
            if not reply:
                await event.reply("روی پیام مورد نظر ریپلای کن.")
                return
            await extras.react(self.client, chat, reply.id, arg or "🔥", big=True)
            await event.delete()
            return

        if cmd in ("درافت", "draft"):
            if not arg:
                await event.reply("متن را بده: `.درافت سلام`")
                return
            ok = await extras.ghost_draft(self.client, chat, arg, 6)
            await event.reply("🖋 درافت زنده اجرا شد (پیامی ارسال نشد)." if ok
                              else "کلاینت این قابلیت را نپذیرفت.")
            return

        if cmd == "استوری":
            if not reply or not (reply.photo or reply.video):
                await event.reply("روی یک عکس ریپلای کن.")
                return
            raw = await self.client.download_media(reply, bytes)
            ok = await extras.post_story(self.client, raw, arg or "")
            await event.reply("📸 استوری گذاشته شد." if ok else "❌ استوری نشد (پریمیوم لازم است؟).")

        # ── پروفایل ─────────────────────────────────────────────────────────
        if cmd == "ساعت‌روشن":
            on = not self.settings.get("profile.clock")
            await S.set_value(self.uid, "profile.clock", on)
            await self.reload_settings()
            await event.reply("🕒 عکس با ساعت روشن شد (هر "
                              f"{self.settings.get('profile.rotate_min')} دقیقه)." if on
                              else "🕒 خاموش شد.")
            return

        if cmd == "کلون":
            if not reply:
                await event.reply("روی پروفایل طرف ریپلای کن.")
                return
            ok, msg = await profile.clone(self.client, self.uid, reply.sender_id)
            await event.reply(msg)
            return

        if cmd == "بازگشت":
            ok, msg = await profile.revert(self.client, self.uid)
            await event.reply(msg)
            return

        # ── ابزار ───────────────────────────────────────────────────────────
        if cmd in ("محاسبه", "calc"):
            try:
                await event.reply(f"🧮 {extras.fmt_num(extras.calc(arg))}")
            except (ValueError, SyntaxError):
                await event.reply("❌ عبارت معتبر نیست.")
            return

        if cmd in ("کیوآر", "qr"):
            if not arg:
                await event.reply("متن یا لینک را بده.")
                return
            from io import BytesIO
            await event.reply(file=BytesIO(extras.qr_png(arg)), attributes=[])
            return

        if cmd == "دانجن":
            g = games.create("dungeon", f"acc{self.uid}:{chat_id}", self.uid)
            self.games[chat_id] = g
            await self._render_game(event, g)
            return

        # ── کپچا و فدرال ────────────────────────────────────────────────────
        if cmd in ("کپچا", "captcha"):
            if not await self._require_admin(event):
                return
            on = arg not in ("خاموش", "off", "0")
            await db.set_group_cfg(self.uid, chat_id, "captcha", on)
            self.group_cache.pop(chat_id, None)
            ttl = int(self.settings.get("general.captcha_ttl", 90))
            await event.reply(
                f"🧩 کپچای ورودی روشن شد — هر تازه‌وارد {ttl} ثانیه فرصت دارد."
                if on else "🧩 کپچای ورودی خاموش شد.")
            return

        if cmd in ("فدرال", "fed"):
            sub, _, why = arg.partition(" ")
            sub = sub.strip()
            if sub in ("بن", "ban", "اخراج"):
                if not reply:
                    await event.reply("روی پیام طرف ریپلای کن: `.فدرال بن دلیل`")
                    return
                target = reply.sender_id
                await db.fed_ban(self.uid, target, why)
                try:
                    await self.client.kick_participant(chat_id, target)
                except Exception:                              # noqa: BLE001
                    pass
                await event.reply(f"⛔ {target} در لیست فدرال ثبت و از گروه اخراج شد.")
                return
            if sub in ("آزاد", "unban"):
                if not reply:
                    await event.reply("روی پیام طرف ریپلای کن: `.فدرال آزاد`")
                    return
                await db.fed_unban(self.uid, reply.sender_id)
                await event.reply("♻️ از لیست فدرال آزاد شد.")
                return
            if sub in ("لیست", "list", ""):
                rows = await db.fed_list(self.uid, 30)
                if not rows:
                    await event.reply("🕊 لیست فدرال خالی است.\n"
                                      "افزودن: `.فدرال بن دلیل` (با ریپلای)")
                    return
                body = "\n".join(f"• {r['user_id']}"
                                 + (f" — {r['reason']}" if r.get("reason") else "")
                                 for r in rows)
                await event.reply(f"🌐 بن فدرالی ({len(rows)} نفر):\n{body}")
                return
            await event.reply("`.فدرال بن دلیل` · `.فدرال آزاد` · `.فدرال لیست`")
            return

        # ── عکس: حذف پس‌زمینه ───────────────────────────────────────────────
        if cmd in ("پس‌زمینه", "حذف‌پس‌زمینه", "bg"):
            if not reply or not reply.photo:
                await event.reply("روی یک عکس ریپلای کن: `.پس‌زمینه`")
                return
            raw = await self.client.download_media(reply, bytes)
            out = media.remove_bg(raw)
            pct = round(media.alpha_ratio(out) * 100)
            from io import BytesIO
            await event.reply(f"🪄 پس‌زمینه حذف شد ({pct}٪ شفاف).",
                              file=BytesIO(out), attributes=[])
            return

        # ── استارز و گیفت ───────────────────────────────────────────────────
        if cmd in ("استارز", "stars", "گیفت", "gift"):
            try:
                bal = await gifts.stars_balance(self.client)
                rows = await gifts.my_gifts(self.client)
                await event.reply(gifts.format_balance(bal) + "\n\n"
                                  + gifts.format_gifts(rows), parse_mode="html")
            except gifts.StarsUnavailable as e:
                await event.reply(str(e))
            return

        # ── جستجوی معنایی و آرشیو ───────────────────────────────────────────
        if cmd in ("معنا", "sem"):
            if not arg:
                await event.reply("`.معنا کلمه` — با غلط املایی هم پیدا می‌کند.")
                return
            rows = await db.recent_msgs(self.uid, 1000)
            hits = backup.search(arg, [r["text"] for r in rows], top_k=5)
            if not hits:
                await event.reply("چیزی نزدیک پیدا نشد.")
                return
            body = "\n\n".join(f"• {round(sc * 100)}٪ — {rows[i]['text'][:120]}"
                                for sc, i in hits)
            await event.reply(f"🧠 نزدیک‌ترین‌ها به «{arg}»:\n\n{body}")
            return

        if cmd in ("آرشیو", "backup"):
            rows = await db.recent_msgs(self.uid, 2000)
            if not rows:
                await event.reply("آرشیو خالی است.")
                return
            st = backup.stats(rows)
            from io import BytesIO
            page = backup.export_html(rows, "آرشیو متین").encode("utf-8")
            await event.reply(f"📦 {st['messages']} پیام از {st['chats']} چت — "
                              f"HTML آفلاین ضمیمه شد.",
                              file=BytesIO(page), force_document=True,
                              attributes=[])
            return

        # ── انیمیشن ایموجی (A16) ───────────────────────────────────────────
        if cmd in ("انیمیشن", "anim"):
            if not reply:
                await event.reply("روی پیام مورد نظر ریپلای کن: `.انیمیشن 🎉`")
                return
            emoji = (arg or "🎉").strip()
            ok = await extras.emoji_interaction(self.client, chat, reply.id, emoji)
            if ok:
                await event.delete()
            else:
                await event.reply("❌ کلاینت این انیمیشن را نپذیرفت.")
            return

        # ── گزارش تایپ (A17) ────────────────────────────────────────────────
        if cmd in ("تایپ‌بین", "typingwatch"):
            if not await self._require_admin(event):
                return
            on = arg not in ("خاموش", "off", "0")
            await db.set_group_cfg(self.uid, chat_id, "typing_watch", on)
            self.group_cache.pop(chat_id, None)
            await event.reply("👀 گزارش تایپ روشن شد." if on
                              else "👀 گزارش تایپ خاموش شد.")
            return

        # ── میم‌ساز (F8) ────────────────────────────────────────────────────
        if cmd in ("میم", "meme"):
            if not reply or not reply.photo:
                await event.reply("روی یک عکس ریپلای کن: `.میم بالا | پایین`")
                return
            top, _, bottom = arg.partition("|")
            raw = await self.client.download_media(reply, bytes)
            out = media.meme(raw, top.strip(), bottom.strip())
            from io import BytesIO
            await event.reply(file=BytesIO(out), attributes=[], force_document=False)
            return

        # ── خلاصه‌سازی آفلاین ───────────────────────────────────────────────
        if cmd in ("خلاصه", "sum"):
            src = arg or (reply.raw_text if reply and reply.raw_text else "")
            if not src:
                await event.reply("روی چند پیام ریپلای کن یا متن بده: `.خلاصه`")
                return
            out = texttools.summarize(src, 3)
            await event.reply(f"🧾 {out}")
            return

        # ── پوستر پروفایل (E9) ──────────────────────────────────────────────
        if cmd in ("پوستر", "poster"):
            if not arg:
                await event.reply("`.پوستر ۱۲ | روز تا کنکور`")
                return
            big, _, small = arg.partition("|")
            from io import BytesIO
            png = media.poster_pfp(big.strip(), small.strip())
            await event.reply(file=BytesIO(png), attributes=[])
            return

        # ── کوتاه‌کردن لینک و پیست (I8) ─────────────────────────────────────
        if cmd in ("کوتاه", "short"):
            if not arg:
                await event.reply("`.کوتاه https://…`")
                return
            try:
                short = await asyncio.to_thread(extras.shorten, arg)
                await event.reply(f"🔗 {short}")
            except ValueError as e:
                await event.reply(f"❌ {e}")
            except Exception as e:                             # noqa: BLE001
                await event.reply(f"❌ سرویس پاسخ نداد ({type(e).__name__}).")
            return

        if cmd in ("پیست", "paste"):
            if not arg:
                await event.reply("متن را بده: `.پیست متن طولانی`")
                return
            try:
                url = await asyncio.to_thread(extras.pastebin, arg)
                await event.reply(f"📋 {url}")
            except Exception as e:                             # noqa: BLE001
                await event.reply(f"❌ سرویس پاسخ نداد ({type(e).__name__}).")
            return

        await event.reply("دستور ناشناخته. `.راهنما` را بزن.")

    # ── ورودی بازی‌ها ───────────────────────────────────────────────────────
    async def _maybe_game_input(self, event: Any) -> None:
        g = self.games.get(event.chat_id)
        if not g or g.finished:
            return
        text = (event.raw_text or "").strip()
        if not text:
            return
        if g.kind == "wordle":
            ok, msg = games.handle("wordle", g, self.uid, "", text)
            if ok:
                await self._render_game(event, g, msg)
        elif g.kind == "guess":
            ok, msg = games.handle("guess", g, self.uid, "", text)
            if ok:
                await self._render_game(event, g, msg)
        elif g.kind == "ttt" and g.state.get("vs_ai") and text.isdigit():
            idx = int(text)
            if 0 <= idx <= 8:
                games.handle("ttt", g, self.uid, f"ttt:{idx}")
                await self._render_game(event, g)

    async def _render_game(self, event: Any, g: games.Game, note: str = "") -> None:
        text, rows = games.render(g.kind, g)
        if note:
            text = f"{note}\n\n{text}"
        buttons = [[Button.inline(lbl, data.encode()) for lbl, data in row] for row in rows]
        try:
            if getattr(event, "edit", None) and not isinstance(event, events.NewMessage.Event):
                await event.edit(text, buttons=buttons)
            else:
                await event.respond(text, buttons=buttons)
        except MessageNotModifiedError:
            pass

    # ── دکمه‌ها و منو ───────────────────────────────────────────────────────
    def _main_menu(self) -> list[list[Any]]:
        return [
            [Button.inline("⌨️ تایپینگ جعلی", b"m:fake"), Button.inline("✍️ نوشتن آرام", b"m:slow")],
            [Button.inline("🎭 متن و سبک", b"m:text"), Button.inline("🎮 بازی", b"m:games")],
            [Button.inline("👤 پروفایل", b"m:profile"), Button.inline("⚙️ تنظیمات", b"m:settings")],
            [Button.inline("❓ راهنما", b"m:help")],
        ]

    async def handle_button(self, event: Any) -> None:
        data = event.data.decode()
        if data.startswith("cap:"):
            await self._on_captcha_button(event)
            return
        if data == "m:fake":
            await event.edit("⌨️ نوع اکشن را انتخاب کن:", buttons=[
                [Button.inline("در حال نوشتن", b"a:typing:60"), Button.inline("ضبط ویس", b"a:voice:60")],
                [Button.inline("صحبت در ویس‌چت", b"a:speaking:60"), Button.inline("ارسال عکس", b"a:photo:30")],
                [Button.inline("بازگشت", b"m:main")]])
        elif data == "m:slow":
            await event.edit("✍️ روش نوشتن آرام:\n"
                             "برای متن دلخواه بنویس: `.بنویس متن`\n"
                             "کلمه‌به‌کلمه: `.کلمه متن`", buttons=[[Button.inline("بازگشت", b"m:main")]])
        elif data == "m:text":
            await event.edit("🎭 روی پیام طرف ریپلای کن و بزن:\n"
                             "`.ایموجی` · `.تصحیح` · `.ترجمه` · `.سبک poetic`",
                             buttons=[[Button.inline("بازگشت", b"m:main")]])
        elif data == "m:games":
            await event.edit("🎮 بازی‌ها:", buttons=[
                [Button.inline("دوز با ربات", b"g:ttt"), Button.inline("وردل", b"g:wordle")],
                [Button.inline("حدس عدد", b"g:guess")],
                [Button.inline("بازگشت", b"m:main")]])
        elif data == "m:profile":
            await event.edit("👤 `پروفایل` را در چت بزن یا از ربات استفاده کن.",
                             buttons=[[Button.inline("بازگشت", b"m:main")]])
        elif data == "m:settings":
            s = self.settings
            await event.edit(
                f"⚙️ تنظیمات فعلی:\nسرعت تایپ: {s.get('typing.cps')} حرف/ثانیه\n"
                f"فاصله کلمه: {s.get('words.delay_ms')}ms\n"
                f"مدت اکشن: {s.get('fake.duration')}s\n\n"
                f"برای تغییر، از بخش «تنظیمات» در خود ربات استفاده کن.",
                buttons=[[Button.inline("بازگشت", b"m:main")]])
        elif data == "m:help":
            await event.edit(HELP, buttons=[[Button.inline("بازگشت", b"m:main")]])
        elif data == "m:main":
            await event.edit("🤖 منوی متین:", buttons=self._main_menu())
        elif data.startswith("a:"):
            _, action, secs = data.split(":")
            try:
                await self.engine.fake_action(event.chat_id, action, int(secs),
                                              chat_id=event.chat_id)      # type: ignore[union-attr]
                await event.answer(f"شروع شد: {ACTION_LABELS.get(action, action)}")
                await event.delete()
            except GimmickBusy as e:
                await event.answer(str(e), alert=True)
        elif data.startswith("g:"):
            kind = data.split(":")[1]
            g = games.create(kind, f"acc{self.uid}:{event.chat_id}", self.uid)
            self.games[event.chat_id] = g
            await self._render_game(event, g)
        elif data.startswith(("ttt:", "wordle:", "guess:")):
            kind = data.split(":")[0]
            g = self.games.get(event.chat_id)
            if not g or g.kind != kind:
                await event.answer("بازی فعال نیست.", alert=True)
                return
            if data.endswith(":new"):
                g = games.create(kind, f"acc{self.uid}:{event.chat_id}", self.uid)
                self.games[event.chat_id] = g
                await self._render_game(event, g)
                return
            ok, msg = games.handle(kind, g, event.sender_id, data)
            if not ok:
                await event.answer(msg, alert=True)
                return
            await self._render_game(event, g, msg)

    # ── یادآورها ────────────────────────────────────────────────────────────
    async def _reminder_loop(self) -> None:
        while self.running:
            try:
                for r in await db.due_reminders():
                    if r["uid"] != self.uid:
                        continue
                    try:
                        await self.client.send_message(r["chat_id"] or "me",
                                                       f"⏰ یادآور: {r['text']}")
                    except Exception:                              # noqa: BLE001
                        pass
                    await db.mark_reminder_done(r["id"])
            except asyncio.CancelledError:
                return
            except Exception:                                      # noqa: BLE001
                log.exception("reminder loop")
            await asyncio.sleep(30)

    # ── کمکی‌های گروه ───────────────────────────────────────────────────────
    async def _group_cfg(self, chat_id: int) -> dict[str, Any]:
        if chat_id not in self.group_cache:
            raw = await db.group_cfg(self.uid, chat_id)
            self.group_cache[chat_id] = cfg_with_defaults(raw)
        return self.group_cache[chat_id]

    @staticmethod
    async def _del_later(msg: Any, delay: float) -> None:
        """پیام موقت را بعد از چند ثانیه پاک کن (بدون بلاک‌کردن هندلر)."""
        try:
            await asyncio.sleep(delay)
            if hasattr(msg, "delete"):
                await msg.delete()
        except Exception:                                  # noqa: BLE001
            pass

    async def _is_fed_banned(self, user_id: int) -> bool:
        """با کش ۶۰ ثانیه‌ای تا هر پیام یک کوئری دیتابیس نزند."""
        now = time.time()
        hit = self._fed_cache.get(user_id)
        if hit and now - hit[0] < 60:
            return hit[1]
        try:
            banned = await db.fed_is_banned(self.uid, user_id)
        except Exception:                                  # noqa: BLE001
            banned = False
        self._fed_cache[user_id] = (now, banned)
        return banned

    async def _is_admin(self, event: Any) -> bool:
        """نتیجه ۶۰ ثانیه کش می‌شود تا در گروه شلوغ، درخواست تکراری نرود."""
        key = event.chat_id
        cached = self._admin_cache.get(key)
        now = time.time()
        if cached and now - cached[0] < 60:
            return cached[1]
        try:
            perms = await self.client.get_permissions(key, "me")
            is_admin = bool(perms.is_admin or perms.is_creator)
        except Exception:                                      # noqa: BLE001
            is_admin = False
        self._admin_cache[key] = (now, is_admin)
        return is_admin

    async def _require_admin(self, event: Any) -> bool:
        if not event.is_group:
            await event.reply("این دستور مخصوص گروه است.")
            return False
        if not await self._is_admin(event):
            await event.reply("👮 فقط ادمین‌ها.")
            return False
        return True

    async def _toggle_group(self, chat_id: int, key: str, event: Any) -> None:
        if not await self._require_admin(event):
            return
        cfg = await self._group_cfg(chat_id)
        new = not cfg.get(key, False)
        await db.set_group_cfg(self.uid, chat_id, key, new)
        self.group_cache.pop(chat_id, None)
        await event.reply(("✅ " if new else "❌ ") + key)

    # ── نگهبان گروه (اجرای واقعی تصمیم‌ها) ─────────────────────────────────
    async def _maybe_group_guard(self, event: Any) -> None:
        if not (event.is_group or event.is_channel):
            return
        if await db.is_blacklisted(self.uid, event.chat_id):
            return
        cfg = await self._group_cfg(event.chat_id)
        if not cfg.get("enabled", True):
            return

        # بن فدرالی: عضو بن‌شده در هر گروه تو اخراج می‌شود
        if cfg.get("fed_enforce") and event.sender_id:
            if await self._is_fed_banned(event.sender_id):
                try:
                    await self.client.kick_participant(event.chat_id, event.sender_id)
                    await event.respond("⛔ این کاربر در لیست فدرال است.")
                except Exception:                              # noqa: BLE001
                    pass
                return
        # اگر هیچ نگهبانی روشن نیست، هزینه‌ی شبکه نکن
        guard_on = (cfg.get("antilink") or cfg.get("antiforward")
                    or cfg.get("antibot") or int(cfg.get("antiflood") or 0)
                    or cfg.get("locks") or cfg.get("log_chat"))
        if not guard_on:
            return

        text = event.raw_text or ""
        media_type = "text"
        if getattr(event, "photo", None):
            media_type = "photo"
        elif getattr(event, "video", None):
            media_type = "video"
        elif getattr(event, "voice", None):
            media_type = "voice"
        elif getattr(event, "sticker", None):
            media_type = "sticker"
        elif getattr(event, "gif", None):
            media_type = "gif"
        elif getattr(event, "document", None):
            media_type = "document"

        sender = event.sender
        meta = MsgMeta(
            text=text, kind=media_type,
            is_forward=bool(getattr(event.message, "fwd_from", None)),
            is_bot=bool(getattr(sender, "bot", False)),
            has_link="t.me/" in text or "http://" in text or "https://" in text,
            has_username="@" in text,
            sender_id=event.sender_id or 0,
            sender_username=getattr(sender, "username", "") or "",
            sender_name=getattr(sender, "first_name", "") or "",
            is_service=bool(getattr(event.message, "action", None)),
        )
        if meta.is_bot or meta.is_admin:
            return
        meta.is_admin = await self._is_admin(event) if event.is_group else False

        self.rate.hit(event.chat_id, meta.sender_id)
        actions = check(cfg, meta, self.rate, event.chat_id)
        await self._apply_actions(event, actions, cfg)

    async def _apply_actions(self, event: Any, actions: list[Any],
                             cfg: dict[str, Any]) -> None:
        delete = any(a.kind == "delete" for a in actions)
        reason_caption = next((a.text for a in actions if a.text), "")
        if delete:
            try:
                await event.delete()
            except Exception:                                  # noqa: BLE001
                pass
        for a in actions:
            if a.kind == "warn":
                n = await db.add_warn(event.chat_id, event.sender_id)
                out = warn_outcome(cfg, n)
                msg = f"⚠️ {n}/{cfg['warn_limit']}" + (f" — {out.text}" if out else "")
                try:
                    await event.respond(msg)
                except Exception:                              # noqa: BLE001
                    pass
                if out and out.kind in ("mute", "ban", "kick"):
                    try:
                        if out.kind == "kick":
                            await self.client.kick_participant(event.chat_id, event.sender_id)
                        else:
                            await self.client.edit_permissions(
                                event.chat_id, event.sender_id, send_messages=False,
                                until_date=None if out.kind == "ban" else 3600)
                    except Exception:                          # noqa: BLE001
                        pass
            elif a.kind == "kick":
                try:
                    await self.client.kick_participant(event.chat_id, event.sender_id)
                except Exception:                              # noqa: BLE001
                    pass
            elif a.kind == "log" and cfg.get("log_chat"):
                try:
                    await self.client.send_message(
                        int(cfg["log_chat"]),
                        f"🗒 {a.reason}: {reason_caption or event.raw_text[:60]}")
                except Exception:                              # noqa: BLE001
                    pass

    async def _maybe_welcome(self, event: Any) -> None:
        if not event.user_joined:
            return
        cfg = await self._group_cfg(event.chat_id)
        if not cfg.get("welcome"):
            return
        user = await event.get_user()
        meta = MsgMeta(sender_id=getattr(user, "id", 0),
                       sender_name=getattr(user, "first_name", "") or "",
                       sender_username=getattr(user, "username", "") or "")
        chat = await event.get_chat()
        text = render_welcome(cfg.get("welcome_text", ""), meta,
                             getattr(chat, "title", "") or "")
        try:
            await self.client.send_message(event.chat_id, text)
        except Exception:                                      # noqa: BLE001
            pass


    # ═══════════════════════════════════════════════════════════════════════
    #  کپچای ورودی (ضد ربات/ضد اسپم)
    # ═══════════════════════════════════════════════════════════════════════
    async def _maybe_captcha(self, event: Any) -> None:
        """عضو تازه‌وارد باید تا N ثانیه یک سؤال ساده را جواب بدهد."""
        if not event.user_joined:
            return
        cfg = await self._group_cfg(event.chat_id)
        if not cfg.get("captcha"):
            return
        user = await event.get_user()
        uid = getattr(user, "id", 0)
        if not uid or getattr(user, "bot", False) or getattr(user, "is_self", False):
            return
        if await self._is_admin_user(event.chat_id, uid):
            return                      # ادمین‌ها معاف‌اند
        ttl = int(self.settings.get("general.captcha_ttl", 90))
        cap = self.captcha.new(event.chat_id, uid, ttl=ttl)
        name = getattr(user, "first_name", "") or ""
        buttons = [[Button.inline(label, payload.encode())]
                   for label, payload in cap.options]
        try:
            msg = await self.client.send_message(
                event.chat_id, self.captcha.prompt(cap, name), buttons=buttons)
            cap.msg_id = msg.id
        except Exception:                                  # noqa: BLE001
            log.exception("captcha send")

    async def _on_captcha_button(self, event: Any) -> bool:
        """کلیک روی دکمه‌ی کپچا. True یعنی همین‌جا تمام شد."""
        data = (event.data or b"").decode(errors="ignore")
        if not data.startswith("cap:"):
            return False
        chat_id = getattr(event, "chat_id", 0) or 0
        result, cap = self.captcha.check(chat_id, event.sender_id, data)
        if result == "ok":
            await event.answer("✅ تأیید شد، خوش آمدی!")
            try:
                await event.delete()
            except Exception:                              # noqa: BLE001
                pass
            return True
        if result == "wrong":
            left = 3 - (cap.attempts if cap else 0)
            await event.answer(f"❌ اشتباه است — {max(0, left)} فرصت مانده.", alert=True)
            return True
        if result == "expired":
            await event.answer("⌛ زمان تمام شد.", alert=True)
            await self._captcha_kick(chat_id, event.sender_id, cap)
            return True
        await event.answer("این کپچا مال تو نیست یا منقضی شده.", alert=True)
        return True

    async def _captcha_loop(self) -> None:
        while self.running:
            try:
                for cap in self.captcha.expired_now():
                    await self._captcha_kick(cap.chat_id, cap.user_id, cap,
                                             note="⌛ کپچا را حل نکرد.")
            except asyncio.CancelledError:
                return
            except Exception:                              # noqa: BLE001
                log.exception("captcha loop")
            await asyncio.sleep(15)

    async def _captcha_kick(self, chat_id: int, user_id: int, cap: Any,
                            note: str = "") -> None:
        try:
            await self.client.kick_participant(chat_id, user_id)
        except Exception:                                  # noqa: BLE001
            log.info("captcha kick failed for %s", user_id)
        try:
            if cap is not None and getattr(cap, "msg_id", 0):
                await self.client.delete_messages(chat_id, cap.msg_id)
            await self.client.send_message(
                chat_id, f"🚪 {user_id} اخراج شد — {note or 'کپچا حل نشد.'}")
        except Exception:                                  # noqa: BLE001
            pass

    async def _is_admin_user(self, chat_id: int, user_id: int) -> bool:
        try:
            res = await self.client.get_permissions(chat_id, user_id)
            return bool(getattr(res, "is_admin", False))
        except Exception:                                  # noqa: BLE001
            return False


    # ═══════════════════════════════════════════════════════════════════════
    #  A17 — گزارش «چه کسی دارد تایپ می‌کند»
    # ═══════════════════════════════════════════════════════════════════════
    async def _maybe_typing_watch(self, update: Any) -> None:
        kind = type(update).__name__
        if kind not in ("UpdateUserTyping", "UpdateChatUserTyping"):
            return
        chat_id = getattr(update, "chat_id", None) or getattr(
            getattr(update, "peer", None), "user_id", 0)
        user_id = getattr(update, "user_id", None) or getattr(
            getattr(update, "from_id", None), "user_id", 0)
        if not chat_id or not user_id or user_id == self.uid:
            return
        try:
            cfg = await self._group_cfg(chat_id)
        except Exception:                                  # noqa: BLE001
            return
        if not cfg.get("typing_watch"):
            return
        now = time.time()
        key = (chat_id, user_id)
        if now - self._typing_seen.get(key, 0.0) < 12:      # ضدهرز
            return
        self._typing_seen[key] = now
        try:
            ent = await self.client.get_entity(user_id)
            name = getattr(ent, "first_name", "") or str(user_id)
        except Exception:                                  # noqa: BLE001
            name = str(user_id)
        try:
            msg = await self.client.send_message(chat_id, f"👀 {name} دارد تایپ می‌کند…")
            asyncio.create_task(self._del_later(msg, 6.0))
        except Exception:                                  # noqa: BLE001
            pass

    # ── چرخش خودکار پروفایل ─────────────────────────────────────────────────
    async def _rotate_loop(self) -> None:
        while self.running:
            try:
                if any(self.settings.get(k) for k in
                       ("profile.bio", "profile.name", "profile.clock")):
                    await profile.rotate_once(self.client, self.settings, self.uid,
                                              self.rot_state)
            except asyncio.CancelledError:
                return
            except Exception:                                  # noqa: BLE001
                log.exception("rotate loop")
            await asyncio.sleep(60)

    # ── کمکی برای ربات: لیست چت‌ها برای انتخاب با دکمه ──────────────────────
    async def recent_chats(self, limit: int = 15) -> list[dict[str, Any]]:
        out = []
        try:
            async for d in self.client.iter_dialogs(limit=limit):
                if d.is_user and d.entity and getattr(d.entity, "bot", False):
                    continue
                out.append({"id": d.id, "name": d.name or str(d.id),
                            "is_group": d.is_group, "is_user": d.is_user})
        except Exception:                                          # noqa: BLE001
            log.exception("recent chats")
        return out
