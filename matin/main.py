# -*- coding: utf-8 -*-
"""نقطه ورود ربات متین."""
from __future__ import annotations

import asyncio
import logging
import sys

from aiogram import Bot
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from bot.app import build_dispatcher
from config import cfg
from core.accounts import manager
from core.db import db, init_db

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
)
log = logging.getLogger("matin")


async def main() -> None:
    missing = cfg.check()
    if missing:
        print("❌ این مقادیر در .env تنظیم نشده‌اند: " + ", ".join(missing))
        print("   نمونه: cp .env.example .env  و بعد پر کن.")
        sys.exit(1)

    await init_db(cfg.db_path)          # دیتابیس
    bot = Bot(cfg.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = build_dispatcher()

    n = await manager.start_all()        # بالا آوردن اکانت‌های متصل
    me = await bot.get_me()
    log.info("ربات @%s آماده است | اکانت‌های فعال: %d", me.username, n)

    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        for uid in list(manager.workers):
            await manager.stop(uid)
        await db.close()
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        log.info("خداحافظ 👋")
