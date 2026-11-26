# -*- coding: utf-8 -*-
"""ابزارهای تصویری: استیکر، متن روی عکس، فیلترها، پروفایل با ساعت."""
from __future__ import annotations

import io
import os
from datetime import datetime
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps, features

from config import cfg

# ── فونت فارسی ───────────────────────────────────────────────────────────────
_ROOT = Path(__file__).resolve().parent.parent
FONT_CANDIDATES = [
    str(_ROOT / "assets" / "fonts" / "Vazirmatn-Regular.ttf"),
    "/usr/share/fonts/truetype/vazirmatn/Vazirmatn-Regular.ttf",
    "/usr/share/fonts/truetype/Vazirmatn/Vazirmatn-Regular.ttf",
    "/usr/share/fonts/opentype/vazirmatn/Vazirmatn-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]

try:                       # شکل‌دهی حروف فارسی (اختیاری)
    import arabic_reshaper
    from bidi.algorithm import get_display
    _RTL = True
except Exception:          # pragma: no cover
    _RTL = False


def _supports_arabic(path: str) -> bool:
    """آیا فونت واقعاً حروف فارسی دارد؟ (DejaVu ندارد و متن را مربع نشان می‌دهد)"""
    try:
        from fontTools.ttLib import TTFont
        cmap = TTFont(path, fontNumber=0).getBestCmap()
        return 0x0633 in cmap and 0x06CC in cmap
    except Exception:                                             # noqa: BLE001
        return True          # اگر fontTools نبود، خوش‌بین باش


_font_cache: dict[str, str | None] = {}


def font_path() -> str | None:
    """اولویت: فونت فارسی معتبر → هر فونت موجود (با هشدار)."""
    if "p" in _font_cache:
        return _font_cache["p"]
    cands = ([cfg.font_path] if cfg.font_path else []) + FONT_CANDIDATES
    existing = [c for c in cands if c and Path(c).exists()]
    chosen = next((c for c in existing if _supports_arabic(c)), None)
    if chosen is None and existing:
        chosen = existing[0]
    _font_cache["p"] = chosen
    return chosen


def font_ok() -> bool:
    """آیا فونت فعلی فارسی را درست نشان می‌دهد؟"""
    fp = font_path()
    return bool(fp and _supports_arabic(fp))


# Pillow اگر با raqm کامپایل شده باشد، خودش bidi و شکل‌دهی را انجام می‌دهد؛
# در آن حالت اعمال get_display یک‌بارِ اضافه است و متن را آینه می‌کند.
HAS_RAQM = bool(features.check("raqm"))


def shape(text: str) -> str:
    """شکل‌دهی حروف فارسی برای رندر در Pillow.

    • raqm موجود  → فقط reshape (چسباندن حروف)؛ ترتیب را Pillow می‌چیند.
    • raqm نبود   → reshape + get_display تا ترتیب دیداری درست شود.
    """
    if not _RTL:
        return text
    reshaped = arabic_reshaper.reshape(text)
    return reshaped if HAS_RAQM else get_display(reshaped)


def _font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    fp = font_path()
    if fp:
        try:
            return ImageFont.truetype(fp, size)
        except Exception:
            pass
    return ImageFont.load_default()


def _open(data: bytes | str) -> Image.Image:
    src = io.BytesIO(data) if isinstance(data, (bytes, bytearray)) else data
    img = Image.open(src)
    return img.convert("RGBA")


def _save(img: Image.Image, fmt: str = "PNG", quality: int = 92) -> bytes:
    out = io.BytesIO()
    if fmt.upper() == "JPEG":
        img.convert("RGB").save(out, "JPEG", quality=quality)
    else:
        img.save(out, fmt)
    return out.getvalue()


# ── استیکر ───────────────────────────────────────────────────────────────────
def to_sticker(data: bytes, size: int = 512) -> bytes:
    img = _open(data)
    img.thumbnail((size, size), Image.LANCZOS)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.paste(img, ((size - img.width) // 2, (size - img.height) // 2), img)
    return _save(canvas, "WEBP")


def square(data: bytes, size: int = 512, bg=(255, 255, 255, 255)) -> bytes:
    img = _open(data)
    img = ImageOps.pad(img, (size, size), color=bg, method=Image.LANCZOS)
    return _save(img)


# ── متن روی عکس (میم) ────────────────────────────────────────────────────────
def text_on_image(data: bytes, text: str, *, top: bool = False,
                  size_ratio: float = 0.09) -> bytes:
    img = _open(data)
    w, h = img.size
    font = _font(max(14, int(h * size_ratio)))
    draw = ImageDraw.Draw(img)
    lines = _wrap(shape(text), draw, font, int(w * 0.92))
    line_h = int(font.size * 1.25) if hasattr(font, "size") else 24
    total_h = line_h * len(lines) + 20
    box_y = 0 if top else h - total_h
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.rectangle([0, box_y, w, box_y + total_h], fill=(0, 0, 0, 120))
    img = Image.alpha_composite(img, overlay)
    draw = ImageDraw.Draw(img)
    y = box_y + 10
    for line in lines:
        tw = draw.textlength(line, font=font)
        draw.text(((w - tw) / 2, y), line, font=font, fill=(255, 255, 255, 255),
                  stroke_width=2, stroke_fill=(0, 0, 0, 255))
        y += line_h
    return _save(img, "PNG")


def _wrap(text: str, draw: ImageDraw.ImageDraw, font, max_w: int) -> list[str]:
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines[:6] or [""]


# ── فیلترها ──────────────────────────────────────────────────────────────────
def _glitch(img: Image.Image, strength: int = 4) -> Image.Image:
    w, h = img.size
    out = img.copy()
    for _ in range(strength * 6):
        y = int.from_bytes(os.urandom(2), "big") % max(1, h - 8)
        band = img.crop((0, y, w, min(h, y + 6)))
        dx = (int.from_bytes(os.urandom(1), "big") % 40) - 20
        out.paste(band, (dx, y))
    return out


def _fry(img: Image.Image) -> Image.Image:
    img = ImageEnhance.Color(img).enhance(2.4)
    img = ImageEnhance.Contrast(img).enhance(1.9)
    img = ImageEnhance.Sharpness(img).enhance(3.0)
    return _glitch(img, 2)


FILTERS: dict[str, Callable[[Image.Image], Image.Image]] = {
    "gray": lambda i: ImageOps.grayscale(i).convert("RGBA"),
    "invert": lambda i: ImageOps.invert(i.convert("RGB")).convert("RGBA"),
    "mirror": lambda i: ImageOps.mirror(i),
    "flip": lambda i: ImageOps.flip(i),
    "zoom": lambda i: i.crop((int(i.width * .15), int(i.height * .15),
                              int(i.width * .85), int(i.height * .85)))
                       .resize(i.size, Image.LANCZOS),
    "frame": lambda i: ImageOps.expand(i, border=max(4, i.width // 25), fill=(255, 255, 255, 255)),
    "glitch": _glitch,
    "fry": _fry,
    "sun": lambda i: ImageEnhance.Brightness(i).enhance(1.4),
}


def apply_filter(data: bytes, name: str) -> bytes:
    fn = FILTERS.get(name)
    if not fn:
        raise KeyError(name)
    return _save(fn(_open(data)), "PNG")


# ── پروفایل با ساعت زنده ─────────────────────────────────────────────────────
def clock_pfp(base: bytes | None, now: datetime | None = None,
              size: int = 640) -> bytes:
    """عکس پروفایل با ساعت و تاریخ روی آن (برای F-C03)."""
    now = now or datetime.now()
    if base:
        img = _open(base)
        img = ImageOps.fit(img, (size, size), Image.LANCZOS)
    else:
        img = Image.new("RGBA", (size, size), (20, 26, 46, 255))
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.rectangle([0, size * 0.62, size, size], fill=(0, 0, 0, 135))
    img = Image.alpha_composite(img, overlay)
    draw = ImageDraw.Draw(img)
    clock = now.strftime("%H:%M")
    date = shape(now.strftime("%Y/%m/%d"))
    f1 = _font(int(size * 0.26))
    f2 = _font(int(size * 0.075))
    tw = draw.textlength(clock, font=f1)
    draw.text(((size - tw) / 2, size * 0.60), clock, font=f1,
              fill=(255, 255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0, 220))
    tw2 = draw.textlength(date, font=f2)
    draw.text(((size - tw2) / 2, size * 0.86), date, font=f2, fill=(220, 230, 255, 255))
    return _save(img, "PNG")


def thumbnail(data: bytes, size: int = 320) -> bytes:
    img = _open(data)
    img.thumbnail((size, size), Image.LANCZOS)
    return _save(img, "JPEG")


# ── حذف پس‌زمینه (بدون سرویس بیرونی) ────────────────────────────────────────
def remove_bg(data: bytes, tolerance: int = 34, size: int | None = 512) -> bytes:
    """حذف پس‌زمینه‌ی یکدست با flood-fill از لبه‌ها.

    برای عکس‌هایی که پس‌زمینه‌ی نسبتاً یکرنگ دارند (عکس محصول، اسکرین‌شات،
    کارتون) خیلی خوب کار می‌کند. برای عکس‌های شلوغ، سرویس/مدل لازم است.
    """
    from collections import Counter, deque

    img = _open(data).convert("RGBA")
    if size:
        img.thumbnail((size, size), Image.LANCZOS)
    w, h = img.size
    px = img.load()

    # رنگ غالب حاشیه
    border = [px[x, 0] for x in range(0, w, max(1, w // 40))]
    border += [px[x, h - 1] for x in range(0, w, max(1, w // 40))]
    border += [px[0, y] for y in range(0, h, max(1, h // 40))]
    border += [px[w - 1, y] for y in range(0, h, max(1, h // 40))]
    ref = Counter((r, g, b) for r, g, b, _a in border).most_common(1)[0][0]

    def near(c: tuple[int, int, int, int]) -> bool:
        return (abs(c[0] - ref[0]) + abs(c[1] - ref[1]) + abs(c[2] - ref[2])) <= tolerance * 3

    seen = bytearray(w * h)
    q: deque[tuple[int, int]] = deque()
    for x in range(w):
        for y in (0, h - 1):
            if not seen[y * w + x] and near(px[x, y]):
                seen[y * w + x] = 1
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if not seen[y * w + x] and near(px[x, y]):
                seen[y * w + x] = 1
                q.append((x, y))

    while q:
        x, y = q.popleft()
        px[x, y] = (0, 0, 0, 0)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and not seen[ny * w + nx] and near(px[nx, ny]):
                seen[ny * w + nx] = 1
                q.append((nx, ny))
    return _save(img, "PNG")


def alpha_ratio(data: bytes) -> float:
    """درصد پیکسل‌های شفاف (برای نمایش «چقدر پس‌زمینه رفت»)."""
    img = _open(data).convert("RGBA")
    hist = img.getchannel("A").histogram()
    total = sum(hist)
    if not total:
        return 0.0
    return round(hist[0] / total, 3)


# ── F8: میم‌ساز (متن بالا/پایین به سبک impact) ─────────────────────────────
def meme(data: bytes, top: str = "", bottom: str = "",
         size: int = 1024) -> bytes:
    """متن سفید با حاشیه‌ی مشکی، بالا و پایین عکس — کلاسیک میم."""
    img = _open(data).convert("RGB")
    img.thumbnail((size, size), Image.LANCZOS)
    d = ImageDraw.Draw(img)
    w, h = img.size
    fs = max(18, int(w / max(10, min(len(top or "x"), len(bottom or "x")) * 0.9)))
    fs = min(fs, int(h / 6))
    font = _font(fs)
    stroke = max(2, fs // 14)

    def draw_block(text: str, y: int) -> None:
        if not text.strip():
            return
        lines = _wrap(shape(text.upper() if text.isascii() else text), d, font, w - 20)
        total = len(lines) * (fs + 6)
        yy = y if y == 10 else y - total
        for line in lines:
            tw = d.textlength(line, font=font)
            d.text(((w - tw) / 2, yy), line, font=font, fill=(255, 255, 255),
                   stroke_width=stroke, stroke_fill=(0, 0, 0))
            yy += fs + 6

    draw_block(top, 10)
    draw_block(bottom, h - 10)
    return _save(img, "PNG")


# ── E9: پوستر پروفایل (رنگ/شمارنده/متن) — بدون هیچ API ────────────────────
POSTER_COLORS: dict[str, tuple[int, int, int]] = {
    "شب": (16, 20, 38), "اقیانوس": (12, 46, 84), "جنگل": (18, 52, 40),
    "غروب": (86, 34, 52), "زغال": (28, 28, 30), "طلایی": (96, 74, 24),
}


def poster_pfp(big: str, small: str = "", bg: str | tuple[int, int, int] = "شب",
               size: int = 640, accent: tuple[int, int, int] = (255, 255, 255)) -> bytes:
    """عکس پروفایل ساده و تمیز: یک متن بزرگ در مرکز و یک زیرنویس.

    کاربردها: شمارنده (۱۲ روز)، نقل‌قول، اسم، حالت روحی. آفلاین و بدون سرویس.
    """
    color = POSTER_COLORS.get(bg, bg) if isinstance(bg, str) else bg
    img = Image.new("RGB", (size, size), color)
    d = ImageDraw.Draw(img)
    # گرادیان ملایم برای اینکه تخت نباشد
    for y in range(size):
        k = y / size
        d.line([(0, y), (size, y)],
               fill=(int(color[0] * (1 - 0.35 * k)), int(color[1] * (1 - 0.35 * k)),
                     int(color[2] * (1 - 0.35 * k))))

    big = (big or "").strip()
    if len(big) <= 4:
        fs = int(size * 0.42)
    elif len(big) <= 12:
        fs = int(size * 0.20)
    else:
        fs = int(size * 0.11)
    font_big = _font(fs)
    lines = _wrap(shape(big), d, font_big, int(size * 0.9))
    yy = (size - len(lines) * (fs + 8)) // 2
    for line in lines:
        tw = d.textlength(line, font=font_big)
        d.text(((size - tw) / 2, yy), line, font=font_big, fill=accent)
        yy += fs + 8

    if small.strip():
        fs2 = max(16, int(size * 0.055))
        font_small = _font(fs2)
        tw = d.textlength(shape(small), font=font_small)
        d.text(((size - tw) / 2, yy + 10), shape(small), font=font_small,
               fill=(210, 214, 230))
    return _save(img, "PNG")
