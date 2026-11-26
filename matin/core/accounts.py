# -*- coding: utf-8 -*-
"""مدیریت اتصال اکانت‌ها: شماره → کد → رمز دومرحله‌ای → session رمزنگاری‌شده."""
from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any

from telethon import TelegramClient
from telethon.errors import (AuthKeyUnregisteredError, FloodWaitError,
                             PhoneCodeInvalidError, SessionPasswordNeededError)
from telethon.sessions import StringSession

from config import cfg
from core.crypto import seal, unseal
from core.db import db

log = logging.getLogger("matin.accounts")


def mask_phone(phone: str) -> str:
    p = phone.strip()
    if len(p) <= 7:
        return p
    return f"{p[:5]}{'•' * (len(p) - 7)}{p[-2:]}"


@dataclass
class Pending:
    client: TelegramClient
    phone: str
    code_hash: str = ""
    need_password: bool = False
    extra: dict[str, Any] = field(default_factory=dict)


class AccountManager:
    """هر کاربر حداکثر یک اکانت متصل دارد (قابل توسعه به چند اکانت)."""

    def __init__(self) -> None:
        self.pending: dict[int, Pending] = {}
        self.workers: dict[int, Any] = {}

    # ── مرحله ۱: شماره ───────────────────────────────────────────────────────
    async def begin(self, uid: int, phone: str) -> tuple[bool, str]:
        if not (cfg.api_id and cfg.api_hash):
            return False, "❌ API_ID / API_HASH تنظیم نشده است."
        client = TelegramClient(StringSession(), cfg.api_id, cfg.api_hash)
        try:
            await client.connect()
            sent = await client.send_code_request(phone)
        except FloodWaitError as e:
            await client.disconnect()
            return False, f"⏳ تلگرام محدودم کرد؛ {e.seconds} ثانیه صبر کن."
        except Exception as e:                                   # noqa: BLE001
            await client.disconnect()
            return False, f"❌ خطا در ارسال کد: {type(e).__name__}"
        self.pending[uid] = Pending(client=client, phone=phone,
                                    code_hash=sent.phone_code_hash)
        return True, "📩 کد ورود به تلگرام همان شماره فرستاده شد.\nکد را با عدد انگلیسی بفرست:"

    # ── مرحله ۲: کد ─────────────────────────────────────────────────────────
    async def submit_code(self, uid: int, code: str) -> tuple[bool, str, str]:
        """برمی‌گرداند: (موفق, پیام, وضعیت) — وضعیت: ok | password | error"""
        p = self.pending.get(uid)
        if not p:
            return False, "جلسه‌ی ورود پیدا نشد. دوباره /start را بزن.", "error"
        code = code.strip().replace(" ", "").translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789"))
        try:
            await p.client.sign_in(phone=p.phone, code=code, phone_code_hash=p.code_hash)
        except SessionPasswordNeededError:
            p.need_password = True
            return True, "🔐 رمز دومرحله‌ای (Two-Step) را بفرست:", "password"
        except PhoneCodeInvalidError:
            return False, "❌ کد اشتباه است. دوباره بفرست.", "error"
        except FloodWaitError as e:
            return False, f"⏳ {e.seconds} ثانیه صبر کن.", "error"
        except Exception as e:                                    # noqa: BLE001
            return False, f"❌ خطا: {type(e).__name__}", "error"
        return await self._finish(uid)

    # ── مرحله ۳: رمز دو مرحله‌ای ────────────────────────────────────────────
    async def submit_password(self, uid: int, password: str) -> tuple[bool, str, str]:
        p = self.pending.get(uid)
        if not p:
            return False, "جلسه‌ی ورود پیدا نشد.", "error"
        try:
            await p.client.sign_in(password=password)
        except Exception as e:                                    # noqa: BLE001
            return False, f"❌ رمز پذیرفته نشد ({type(e).__name__})", "error"
        return await self._finish(uid)

    # ── ذخیره و راه‌اندازی ──────────────────────────────────────────────────
    async def _finish(self, uid: int) -> tuple[bool, str, str]:
        p = self.pending.pop(uid, None)
        if not p:
            return False, "جلسه پیدا نشد.", "error"
        client = p.client
        try:
            me = await client.get_me()
            session_str = client.session.save()
            await db.save_account(uid, me.id, me.username or "",
                                  mask_phone(p.phone), seal(session_str, uid, cfg.vault_secret))
            await db.audit(uid, "account.connect", f"@{me.username}")
            await client.disconnect()
        except Exception as e:                                    # noqa: BLE001
            log.exception("finish failed")
            return False, f"❌ خطا در ذخیره: {type(e).__name__}", "error"
        started, msg = await self.load(uid)
        return True, (f"✅ اکانت @{me.username or me.id} وصل شد!\n" + msg), "ok"

    async def load(self, uid: int) -> tuple[bool, str]:
        """session را باز می‌کند و ورکر اکانت را بالا می‌آورد."""
        row = await db.get_account(uid)
        if not row or not row.get("session_enc"):
            return False, "اکانتی ذخیره نشده."
        if uid in self.workers:
            return True, "از قبل فعال است."
        try:
            session_str = unseal(row["session_enc"], uid, cfg.vault_secret)
        except Exception:                                          # noqa: BLE001
            await db.set_account_status(uid, "revoked")
            return False, "🔒 session قابل بازگشایی نیست (کلید عوض شده؟)."
        from userbot.worker import AccountWorker
        worker = AccountWorker(uid=uid, session_str=session_str)
        ok, msg = await worker.start()
        if not ok:
            await db.set_account_status(uid, "banned")
            return False, msg
        self.workers[uid] = worker
        return True, "🤖 ابزارها روی اکانتت فعال شد."

    async def stop(self, uid: int) -> bool:
        w = self.workers.pop(uid, None)
        if w:
            await w.stop()
            return True
        return False

    async def disconnect(self, uid: int) -> None:
        await self.stop(uid)
        await db.drop_account(uid)

    def worker(self, uid: int) -> Any | None:
        return self.workers.get(uid)

    async def start_all(self) -> int:
        """در استارتاپ، اکانت‌های فعال همه‌ی کاربران را بالا می‌آورد."""
        n = 0
        if not db._conn:
            return 0
        cur = await db._conn.execute(
            "SELECT uid FROM accounts WHERE status='active' AND session_enc IS NOT NULL")
        for row in await cur.fetchall():
            ok, _ = await self.load(int(row["uid"]))
            n += 1 if ok else 0
        return n


manager = AccountManager()
