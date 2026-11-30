# -*- coding: utf-8 -*-
"""موتور گیمیک فرانسوی — قلب پروژه.

سه چیز اینجا درست پیاده شده و تست دارد:
 1) تایپینگ جعلی / اکشن‌های جعلی (۱۸ اکشن MTProto) با مدت دلخواه
 2) «تایپ‌کن»: متن آرام‌آرام با ویرایش همان پیام (بدون اسپم، بدون FloodWait)
 3) «کلمه‌به‌کلمه»: هر کلمه یک پیام جدا با مکث قابل تنظیم

نکته کلیدی که در نسخه‌های بد رعایت نمی‌شود:
 تلگرام برای هر پیام فقط چند ویرایش در ثانیه اجازه می‌دهد؛ اگر کاراکتر‌به‌کاراکتر
 ادیت کنی، بعد از ۲۰ ادیت FloodWait می‌گیری. راه‌حل: interval >= 0.8s و در هر ادیت
 به اندازه‌ی «cps × interval» کاراکتر جلو برو. نتیجه: همان حس تایپ آرام، بدون بن.
"""
from __future__ import annotations

import asyncio
import math
import random
import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Callable, Iterable, Sequence

from telethon.errors import FloodWaitError
from telethon.tl.functions.messages import SetTypingRequest
from telethon.tl.types import (
    SendMessageCancelAction,
    SendMessageChooseContactAction,
    SendMessageChooseStickerAction,
    SendMessageGamePlayAction,
    SendMessageGeoLocationAction,
    SendMessageHistoryImportAction,
    SendMessageRecordAudioAction,
    SendMessageRecordRoundAction,
    SendMessageRecordVideoAction,
    SendMessageTypingAction,
    SendMessageUploadDocumentAction,
    SendMessageUploadPhotoAction,
    SendMessageUploadVideoAction,
    SpeakingInGroupCallAction,
)

# ── نگاشت نام فارسی/انگلیسی اکشن‌ها ───────────────────────────────────────────
ACTION_FACTORY: dict[str, Callable[[], Any]] = {
    "typing": SendMessageTypingAction,
    "voice": SendMessageRecordAudioAction,
    "record-audio": SendMessageRecordAudioAction,
    "video": SendMessageRecordVideoAction,
    "round": SendMessageRecordRoundAction,
    "photo": SendMessageUploadPhotoAction,
    "upload-photo": SendMessageUploadPhotoAction,
    "video-upload": SendMessageUploadVideoAction,
    "document": SendMessageUploadDocumentAction,
    "sticker": SendMessageChooseStickerAction,
    "location": SendMessageGeoLocationAction,
    "contact": SendMessageChooseContactAction,
    "game": SendMessageGamePlayAction,
    "speaking": SpeakingInGroupCallAction,
    "import": SendMessageHistoryImportAction,
    "cancel": SendMessageCancelAction,
}

ACTION_LABELS: dict[str, str] = {
    "typing": "در حال نوشتن…", "voice": "در حال ضبط صدا…", "video": "در حال ضبط ویدیو…",
    "round": "در حال ضبط ویدیو گرد…", "photo": "در حال ارسال عکس…",
    "video-upload": "در حال ارسال ویدیو…", "document": "در حال ارسال فایل…",
    "sticker": "در حال انتخاب استیکر…", "location": "در حال انتخاب موقعیت…",
    "contact": "در حال انتخاب مخاطب…", "game": "در حال بازی…",
    "speaking": "در حال صحبت در ویس‌چت…", "import": "در حال ایمپورت تاریخچه…",
}

MIN_EDIT_INTERVAL = 0.8      # سقف تلگرام: ~۱ ویرایش در ثانیه برای هر پیام
MAX_SECONDS = 1800           # سقف ۳۰ دقیقه برای هر گیمیک


class GimmickBusy(RuntimeError):
    """در این چت یک گیمیک فعال است یا سقف اکانت پر شده."""


@dataclass
class Job:
    id: str
    chat_id: int
    name: str
    started: float
    task: asyncio.Task | None = None
    cancelled: bool = False
    meta: dict[str, Any] = field(default_factory=dict)

    def cancel(self) -> None:
        self.cancelled = True
        if self.task and not self.task.done():
            self.task.cancel()


@dataclass
class Trace:
    """برای تست: زمان‌بندی واقعی هر عملیات را ثبت می‌کند."""
    t0: float = field(default_factory=time.monotonic)
    events: list[tuple[float, str, str]] = field(default_factory=list)

    def add(self, kind: str, payload: str = "") -> None:
        self.events.append((round(time.monotonic() - self.t0, 3), kind, payload))


class GimmickEngine:
    """یک نمونه برای هر اکانت متصل."""

    MAX_PER_CHAT = 1
    MAX_PER_ACCOUNT = 3

    def __init__(self, client: Any, account_id: int, settings: dict[str, Any] | None = None,
                 trace: Trace | None = None) -> None:
        self.client = client
        self.account_id = account_id
        self.s = settings or {}
        self.jobs: dict[str, Job] = {}
        self.trace = trace

    # ── لایه انتقال (در تست‌ها override می‌شود) ──────────────────────────────
    async def _send(self, chat: Any, text: str, **kw: Any) -> Any:
        return await self.client.send_message(chat, text, **kw)

    async def _edit(self, msg: Any, text: str) -> Any:
        return await msg.edit(text)

    async def _delete(self, msg: Any) -> None:
        await msg.delete()

    async def _action(self, chat: Any, action: Any) -> None:
        await self.client(SetTypingRequest(peer=chat, action=action))

    # ── مدیریت جاب‌ها ────────────────────────────────────────────────────────
    def _guard(self, chat_id: int, name: str) -> None:
        active = [j for j in self.jobs.values()
                  if j.chat_id == chat_id and j.task and not j.task.done()]
        if len(active) >= self.MAX_PER_CHAT:
            raise GimmickBusy("در این چت یک گیمیک فعال است؛ اول `.خاموش` بزن.")
        if len([j for j in self.jobs.values() if j.task and not j.task.done()]) >= self.MAX_PER_ACCOUNT:
            raise GimmickBusy("سقف گیمیک‌های هم‌زمان اکانت پر است.")

    def _spawn(self, chat_id: int, name: str, coro: Any) -> Job:
        job = Job(id=uuid.uuid4().hex[:8], chat_id=chat_id, name=name, started=time.time())
        job.task = asyncio.create_task(coro, name=f"gimmick:{name}:{job.id}")
        self.jobs[job.id] = job
        job.task.add_done_callback(lambda _t: self.jobs.pop(job.id, None))
        return job

    def stop(self, chat_id: int | None = None) -> int:
        """لغو گیمیک یک چت یا همه. تعداد لغوشده‌ها را برمی‌گرداند."""
        n = 0
        for job in list(self.jobs.values()):
            if chat_id is None or job.chat_id == chat_id:
                job.cancel()
                n += 1
        return n

    def status(self) -> list[dict[str, Any]]:
        return [
            {"id": j.id, "name": j.name, "chat_id": j.chat_id,
             "elapsed": round(time.time() - j.started)}
            for j in self.jobs.values() if j.task and not j.task.done()
        ]

    # ── ۱) اکشن جعلی ─────────────────────────────────────────────────────────
    async def fake_action(self, chat: Any, action: str = "typing",
                          seconds: int | None = None, tick_ms: int | None = None,
                          chat_id: int | None = None) -> Job:
        """نمایش «در حال …» برای مدت دلخواه، بدون ارسال هیچ پیامی."""
        seconds = min(int(seconds or self.s.get("fake.duration", 60)), MAX_SECONDS)
        tick = max(3.0, (tick_ms or self.s.get("fake.tick_ms", 4500)) / 1000)
        cid = chat_id if chat_id is not None else self._chat_id(chat)
        self._guard(cid, "fake_action")
        if action not in ACTION_FACTORY:
            action = "typing"

        async def runner() -> None:
            end = time.monotonic() + seconds
            p = 0
            try:
                while time.monotonic() < end:
                    if action == "import":
                        p = min(100, p + 7)
                        act = SendMessageHistoryImportAction(progress=p)
                    else:
                        act = ACTION_FACTORY[action]()
                    await self._action(chat, act)
                    self._log("action", action)
                    if action == "cancel":
                        return
                    await asyncio.sleep(tick * random.uniform(0.9, 1.1))
            except FloodWaitError as e:
                await asyncio.sleep(min(e.seconds, 60))
            except asyncio.CancelledError:
                pass
            finally:
                try:
                    await self._action(chat, SendMessageCancelAction())
                except Exception:
                    pass

        return self._spawn(cid, f"fake:{action}", runner())

    # ── ۲) تایپینگ آرام (ماشین‌تحریر) ──────────────────────────────────────────
    async def typewriter(self, chat: Any, text: str, cps: int | None = None,
                         interval_ms: int | None = None, cursor: str | None = None,
                         jitter: float | None = None, chat_id: int | None = None,
                         keep_cursor: bool | None = None) -> Job:
        """متن را «آرام‌آرام» با ویرایش همان پیام می‌نویسد.

        سرعت هدف: cps حرف در ثانیه. فاصله ادیت هرگز < 0.8s نمی‌شود تا FloodWait نگیریم،
        پس در هر ادیت چند کاراکتر جلو می‌رویم.
        """
        cps = int(cps or self.s.get("typing.cps", 12))
        interval = max(MIN_EDIT_INTERVAL, (interval_ms or self.s.get("typing.interval_ms", 900)) / 1000)
        cursor = self.s.get("typing.cursor", "▌") if cursor is None else cursor
        jitter = self.s.get("typing.jitter", 0.3) if jitter is None else jitter
        keep_cursor = self.s.get("typing.keep_cursor", False) if keep_cursor is None else keep_cursor
        cid = chat_id if chat_id is not None else self._chat_id(chat)
        self._guard(cid, "typewriter")

        async def runner() -> None:
            msg = None
            try:
                await self._action(chat, SendMessageTypingAction())
                msg = await self._send(chat, cursor or "…")
                step = max(1, math.ceil(cps * interval))
                idx = 0
                while idx < len(text):
                    idx = min(len(text), idx + step)
                    shown = text[:idx] + (cursor or "")
                    await self._edit_safe(msg, shown)
                    self._log("edit", text[:idx])
                    if idx < len(text):
                        await asyncio.sleep(interval * (1 + random.uniform(-jitter, jitter)))
                final = text + (cursor if keep_cursor else "")
                await self._edit_safe(msg, final)
                self._log("done", text)
            except asyncio.CancelledError:
                if msg is not None:
                    # در لغو، متن کامل را بگذار تا نیمه‌کاره نماند
                    with_exc = getattr(runner, "_last", None)
                    try:
                        await self._edit_safe(msg, "❌ لغو شد")
                    except Exception:
                        pass
                raise
            finally:
                try:
                    await self._action(chat, SendMessageCancelAction())
                except Exception:
                    pass

        return self._spawn(cid, "typewriter", runner())

    # ── ۳) کلمه‌به‌کلمه ───────────────────────────────────────────────────────
    async def word_by_word(self, chat: Any, text: str, delay_ms: int | None = None,
                           typing: bool | None = None, chat_id: int | None = None) -> Job:
        """هر کلمه یک پیام جدا، با مکث قابل تنظیم (پیش‌فرض ۱.۸ ثانیه)."""
        delay = max(0.6, (delay_ms or self.s.get("words.delay_ms", 1800)) / 1000)
        typing = self.s.get("words.typing", True) if typing is None else typing
        words = [w for w in text.split() if w]
        cid = chat_id if chat_id is not None else self._chat_id(chat)
        self._guard(cid, "word_by_word")

        async def runner() -> None:
            try:
                for i, word in enumerate(words):
                    if typing:
                        await self._action(chat, SendMessageTypingAction())
                        await asyncio.sleep(min(0.7, delay * 0.4))
                    await self._send(chat, word)
                    self._log("word", word)
                    if i < len(words) - 1:
                        await asyncio.sleep(delay * random.uniform(0.9, 1.15))
            finally:
                try:
                    await self._action(chat, SendMessageCancelAction())
                except Exception:
                    pass

        return self._spawn(cid, "word_by_word", runner())

    # ── ۴) چند چت هم‌زمان ─────────────────────────────────────────────────────
    async def multitype(self, chats: Sequence[Any], seconds: int = 60,
                        action: str = "typing") -> list[Job]:
        jobs = []
        for chat in chats:
            try:
                jobs.append(await self.fake_action(chat, action, seconds))
            except GimmickBusy:
                continue
        return jobs

    # ── ۵) پیام خودتخریب ──────────────────────────────────────────────────────
    async def selfdestruct(self, chat: Any, text: str, seconds: int = 15,
                           chat_id: int | None = None) -> Job:
        cid = chat_id if chat_id is not None else self._chat_id(chat)
        self._guard(cid, "selfdestruct")

        async def runner() -> None:
            msg = await self._send(chat, f"{text}\n\n🔥 {seconds}s")
            await asyncio.sleep(max(1, seconds))
            try:
                await self._delete(msg)
            except Exception:
                pass

        return self._spawn(cid, "selfdestruct", runner())

    # ── کمکی‌ها ───────────────────────────────────────────────────────────────
    async def _edit_safe(self, msg: Any, text: str) -> None:
        for attempt in range(3):
            try:
                await self._edit(msg, text)
                return
            except FloodWaitError as e:
                self._log("floodwait", str(e.seconds))
                await asyncio.sleep(min(e.seconds, 30))
            except asyncio.CancelledError:
                raise
            except Exception:
                if attempt == 2:
                    raise
                await asyncio.sleep(0.5)

    @staticmethod
    def _chat_id(chat: Any) -> int:
        if isinstance(chat, int):
            return chat
        cid = getattr(chat, "id", None)
        if cid is None:
            cid = getattr(chat, "chat_id", None)
        return int(cid or 0)

    def _log(self, kind: str, payload: str) -> None:
        if self.trace is not None:
            self.trace.add(kind, payload)
