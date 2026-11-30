# -*- coding: utf-8 -*-
"""تنظیمات سراسری ربات فرانسوی — از متغیرهای محیطی خوانده می‌شود."""
from __future__ import annotations

import os
from dataclasses import dataclass, field


def _id_set(raw: str) -> set[int]:
    return {int(x) for x in raw.replace(" ", "").split(",") if x.lstrip("-").isdigit()}


@dataclass
class Config:
    bot_token: str = os.getenv("BOT_TOKEN", "")
    api_id: int = int(os.getenv("API_ID", "0") or 0)
    api_hash: str = os.getenv("API_HASH", "")
    db_path: str = os.getenv("DB_PATH", "matin.db")
    vault_secret: str = os.getenv("VAULT_SECRET", "change-me-in-production")
    admin_ids: set[int] = field(default_factory=lambda: _id_set(os.getenv("ADMIN_IDS", "")))
    # اختیاری‌ها
    llm_key: str = os.getenv("OPENAI_API_KEY", "")
    llm_base: str = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    llm_model: str = os.getenv("LLM_MODEL", "gpt-4o-mini")
    translate_url: str = os.getenv("TRANSLATE_URL", "")   # مثلا http://localhost:5000/translate
    font_path: str = os.getenv("FONT_PATH", "")           # فونت فارسی برای متن روی عکس

    def check(self) -> list[str]:
        """فهرست چیزهای گم‌شده را برمی‌گرداند (برای پیام خطای واضح)."""
        miss = []
        if not self.bot_token:
            miss.append("BOT_TOKEN")
        if not self.api_id:
            miss.append("API_ID")
        if not self.api_hash:
            miss.append("API_HASH")
        return miss


cfg = Config()
