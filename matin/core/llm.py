# -*- coding: utf-8 -*-
"""پل اتصال به سرویس هوش مصنوعی/ترجمه (اختیاری).

بدون کلید هم ربات کار می‌کند: امکانات قاعده‌محور (ایموجی، غلط‌گیری ساده، سبک‌های
آماده) آفلاین اجرا می‌شوند؛ فقط ترجمه‌ی واقعی و بازنویسی هوشمند به کلید نیاز دارند.
"""
from __future__ import annotations

import json
from typing import Any

import aiohttp

from config import cfg


class NotConfigured(RuntimeError):
    """سرویس بیرونی تنظیم نشده است."""


FA_HINT = ("🔌 این قابلیت به سرویس بیرونی نیاز دارد.\n"
           "کلید `OPENAI_API_KEY` (برای بازنویسی/خلاصه) یا `TRANSLATE_URL` "
           "(مثلاً LibreTranslate) را در `.env` بگذار.")


async def _post(url: str, payload: dict[str, Any], headers: dict[str, str],
                timeout: int = 45) -> dict[str, Any]:
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=timeout)) as s:
        async with s.post(url, json=payload, headers=headers) as r:
            if r.status != 200:
                raise NotConfigured(f"سرویس خطا داد: HTTP {r.status}")
            return await r.json()


async def chat(prompt: str, system: str = "", temperature: float = 0.7,
               max_tokens: int = 700) -> str:
    """فراخوانی مدل سازگار با OpenAI."""
    if not cfg.llm_key:
        raise NotConfigured(FA_HINT)
    msgs = ([{"role": "system", "content": system}] if system else []) + \
           [{"role": "user", "content": prompt}]
    data = await _post(
        f"{cfg.llm_base.rstrip('/')}/chat/completions",
        {"model": cfg.llm_model, "messages": msgs,
         "temperature": temperature, "max_tokens": max_tokens},
        {"Authorization": f"Bearer {cfg.llm_key}"},
    )
    try:
        return data["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError) as e:
        raise NotConfigured("پاسخ نامعتبر از مدل") from e


def translate_sync_free(text: str, target: str = "en", source: str = "auto",
                        timeout: float = 12.0) -> str:
    """ترجمه‌ی بدون کلید با نقطه‌ی عمومی translate.googleapis.com (gtx).

    این مسیر به کلید نیاز ندارد و به‌عنوان «حداقل کارکرد» استفاده می‌شود؛ اگر
    شبکه بسته باشد استثنا می‌دهد و لایه‌ی بالا پیام روشن نشان می‌دهد.
    """
    import urllib.parse
    import urllib.request
    q = urllib.parse.quote(text[:4000])
    url = ("https://translate.googleapis.com/translate_a/single"
           f"?client=gtx&sl={source}&tl={target}&dt=t&q={q}")
    req = urllib.request.Request(url, headers={"User-Agent": "matin-bot/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:      # noqa: S310
        data = json.loads(r.read().decode("utf-8", "replace"))
    parts = [seg[0] for seg in (data[0] or []) if seg and seg[0]]
    out = "".join(parts).strip()
    if not out:
        raise NotConfigured("سرویس ترجمه پاسخ خالی داد")
    return out


async def translate(text: str, target: str = "fa", source: str = "auto") -> str:
    """ترجمه: LibreTranslate → مدل → مسیر بدون کلید (gtx) → پیشنهاد کلید."""
    if cfg.translate_url:
        data = await _post(cfg.translate_url,
                           {"q": text, "source": source, "target": target, "format": "text"},
                           {"Content-Type": "application/json"})
        if "translatedText" in data:
            return data["translatedText"]
    if cfg.llm_key:
        try:
            return await chat(
                f"این متن را به زبان «{target}» ترجمه کن، فقط ترجمه را بنویس:\n\n{text}",
                "تو یک مترجم حرفه‌ای هستی.")
        except NotConfigured:
            pass
    try:
        import asyncio
        return await asyncio.to_thread(translate_sync_free, text, target, source)
    except Exception:                                          # noqa: BLE001
        raise NotConfigured(FA_HINT)


async def rewrite(text: str, style: str) -> str:
    if not cfg.llm_key:
        raise NotConfigured(FA_HINT)
    return await chat(
        f"متن زیر را به سبک «{style}» بازنویسی کن، فقط متن نهایی را بنویس:\n\n{text}",
        "تو نویسنده‌ی خلاق فارسی هستی.")


async def correct(text: str) -> str:
    if not cfg.llm_key:
        raise NotConfigured(FA_HINT)
    return await chat(
        f"متن زیر را از نظر املا، نیم‌فاصله و نقطه‌گذاری تصحیح کن و فقط نسخه‌ی "
        f"درست را بنویس:\n\n{text}",
        "تو ویراستار فارسی هستی.")


async def summarize(text: str, max_words: int = 120) -> str:
    if not cfg.llm_key:
        raise NotConfigured(FA_HINT)
    return await chat(
        f"این گفتگو را در حداکثر {max_words} کلمه خلاصه کن؛ تصمیم‌ها و کارهای "
        f"معلوم را جدا بنویس:\n\n{text}",
        "تو دستیار تحلیل گفتگو هستی.")


def available() -> dict[str, bool]:
    return {"llm": bool(cfg.llm_key),
            "translate": True,          # مسیر بدون کلید همیشه هست (اگر شبکه باز باشد)
            "translate_keyed": bool(cfg.translate_url or cfg.llm_key)}
