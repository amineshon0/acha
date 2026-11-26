# -*- coding: utf-8 -*-
"""قابلیت‌های تازه تلگرام + ابزارهای تکمیلی.

• افکت پیام (🎉🔥❤️💩) با effect id
• ری‌اکشن (معمولی و پریمیوم) و ری‌اکشن بزرگ
• اسپویلر
• «درافت زنده» (تایپ با متن واقعی، بدون ارسال پیام)
• استوری
• ماشین‌حساب امن، QR، PDF، OCR
"""
from __future__ import annotations

import ast
import io
import math
import operator
import random
import shutil

# ── افکت‌های پیام (فقط در چت خصوصی) ────────────────────────────────────────
EFFECTS: dict[str, int] = {
    "🔥": 5104841245755180586, "👍": 5107584321108051014,
    "👎": 5104858069142078462, "❤️": 5159385139981059251,
    "🎉": 5046509860389126442, "💩": 5046589136895476101,
    "🎊": 5041819580008236993, "🎈": 5046284769743077765,
    "🎆": 5044101728060834560, "🙏": 5066712811023894584,
    "👌": 5066947642655769508, "🕊": 5095856784057303751,
    "🤡": 4988252812317033130, "🍾": 4961122255527478034,
    "💋": 4963232093787128618, "😈": 4960944078809203417,
    "🎂": 5055413967543861653, "🦄": 5089416218603946547,
}

REACTIONS = ["❤️", "👍", "🔥", "🎉", "😂", "😍", "🤯", "🙏", "👏", "💯",
             "🤔", "😢", "😡", "🕊", "🍾", "🤩", "😴", "💔"]


def effect_id(emoji: str) -> int | None:
    return EFFECTS.get(emoji)


async def send_with_effect(client, chat, text: str, emoji: str = "🎉",
                           silent: bool = False) -> bool:
    """پیام با افکت. اگر لایه/کلاینت پشتیبانی نکند، پیام معمولی می‌فرستد."""
    eid = effect_id(emoji)
    if eid:
        try:
            await client.send_message(chat, text, effect=eid, silent=silent)
            return True
        except TypeError:
            pass
        except Exception:                                      # noqa: BLE001
            pass
    await client.send_message(chat, text, silent=silent)
    return False


async def react(client, chat, msg_id: int, emoji: str = "🔥", big: bool = False,
                custom_doc_id: int | None = None) -> None:
    """ری‌اکشن روی پیام؛ با custom_doc_id ری‌اکشن پریمیوم (ایموجی سفارشی)."""
    from telethon.tl.functions.messages import SendReactionRequest
    from telethon.tl.types import ReactionCustomEmoji, ReactionEmoji

    reaction = ([ReactionCustomEmoji(document_id=custom_doc_id)] if custom_doc_id
                else [ReactionEmoji(emoticon=emoji)])
    await client(SendReactionRequest(peer=chat, msg_id=msg_id, reaction=reaction, big=big))


def spoiler(text: str) -> str:
    """متن مخفی تا کلیک (HTML)."""
    return f"<tg-spoiler>{text}</tg-spoiler>"


async def ghost_draft(client, chat, text: str, seconds: float = 6.0) -> bool:
    """«درافت زنده»: متن در چت مخاطب دیده می‌شود بدون ارسال پیام.

    در برخی نسخه‌های کلاینت فقط برای ربات‌ها فعال است؛ در صورت خطا False برمی‌گردد.
    """
    from telethon.tl.functions.messages import SetTypingRequest
    from telethon.tl.types import (SendMessageCancelAction,
                                   SendMessageTextDraftAction, TextWithEntities)
    try:
        act = SendMessageTextDraftAction(
            text=TextWithEntities(text=text, entities=[]),
            can_stop=True, keep_on_stop=False, random_id=random.getrandbits(63))
        await client(SetTypingRequest(peer=chat, action=act))
        import asyncio
        await asyncio.sleep(seconds)
        return True
    except Exception:                                          # noqa: BLE001
        return False
    finally:
        try:
            await client(SetTypingRequest(peer=chat, action=SendMessageCancelAction()))
        except Exception:                                      # noqa: BLE001
            pass


async def post_story(client, photo: bytes, caption: str = "", hours: int = 24) -> bool:
    """استوری عکس روی اکانت خودت."""
    from telethon.tl.functions.stories import SendStoryRequest
    from telethon.tl.types import InputMediaUploadedPhoto, InputPrivacyValueAllowAll
    try:
        uploaded = await client.upload_file(io.BytesIO(photo))
        await client(SendStoryRequest(
            peer="me",
            media=InputMediaUploadedPhoto(file=uploaded),
            privacy_rules=[InputPrivacyValueAllowAll()],
            caption=caption, period=hours * 3600))
        return True
    except Exception:                                          # noqa: BLE001
        return False


# ── ماشین‌حساب امن ─────────────────────────────────────────────────────────
_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod,
        ast.FloorDiv: operator.floordiv, ast.USub: operator.neg, ast.UAdd: operator.pos}
_FUNCS = {"sqrt": math.sqrt, "sin": math.sin, "cos": math.cos, "tan": math.tan,
          "log": math.log, "log10": math.log10, "abs": abs, "round": round,
          "floor": math.floor, "ceil": math.ceil, "pi": math.pi, "e": math.e}


def calc(expr: str) -> float:
    """ماشین‌حساب بدون eval — فقط عملیات ریاضی مجاز."""
    digits = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
    expr = (expr.translate(digits).replace("×", "*").replace("÷", "/")
                .replace("^", "**").replace("٫", ".").strip())
    if not expr or len(expr) > 200:
        raise ValueError("عبارت نامعتبر")
    tree = ast.parse(expr, mode="eval")

    def ev(node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
            return _OPS[type(node.op)](ev(node.left), ev(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
            return _OPS[type(node.op)](ev(node.operand))
        if isinstance(node, ast.Name) and node.id in _FUNCS:
            return float(_FUNCS[node.id])
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) \
                and node.func.id in _FUNCS:
            return float(_FUNCS[node.func.id](*[ev(a) for a in node.args]))
        raise ValueError("عملیات مجاز نیست")

    try:
        out = ev(tree)
    except OverflowError as e:
        raise ValueError("عدد خیلی بزرگ است") from e
    if abs(out) > 1e15:
        raise ValueError("عدد خیلی بزرگ است")
    return out


def fmt_num(x: float) -> str:
    return str(int(x)) if float(x).is_integer() else f"{x:,.6g}"


# ── QR ─────────────────────────────────────────────────────────────────────
def qr_png(text: str, box: int = 8) -> bytes:
    import qrcode
    qr = qrcode.QRCode(box_size=box, border=2)
    qr.add_data(text)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


# ── PDF ────────────────────────────────────────────────────────────────────
def pdf_merge(files: list[bytes]) -> bytes:
    from pypdf import PdfReader, PdfWriter
    writer = PdfWriter()
    for raw in files:
        reader = PdfReader(io.BytesIO(raw))
        for page in reader.pages:
            writer.add_page(page)
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


def pdf_split(raw: bytes, page: int) -> bytes:
    """صفحه‌ی n (از ۱) را جدا می‌کند."""
    from pypdf import PdfReader, PdfWriter
    reader = PdfReader(io.BytesIO(raw))
    if not 1 <= page <= len(reader.pages):
        raise IndexError(f"این PDF {len(reader.pages)} صفحه دارد")
    writer = PdfWriter()
    writer.add_page(reader.pages[page - 1])
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


def pdf_info(raw: bytes) -> dict[str, int]:
    from pypdf import PdfReader
    r = PdfReader(io.BytesIO(raw))
    return {"pages": len(r.pages), "size": len(raw)}


# ── OCR ────────────────────────────────────────────────────────────────────
def ocr_available() -> bool:
    return shutil.which("tesseract") is not None


def ocr(raw: bytes, lang: str = "fas+eng") -> str:
    if not ocr_available():
        raise RuntimeError("موتور OCR نصب نیست: sudo apt install tesseract-ocr tesseract-ocr-fas")
    import pytesseract
    from PIL import Image
    return pytesseract.image_to_string(Image.open(io.BytesIO(raw)), lang=lang).strip()


def capabilities() -> dict[str, bool]:
    return {
        "effects": True,
        "reactions": True,
        "spoiler": True,
        "draft": True,
        "story": True,
        "qr": True,
        "pdf": True,
        "ocr": ocr_available(),
    }


# ── A16: انیمیشن تمام‌صفحه‌ی ایموجی (SendMessageEmojiInteraction) ─────────────
def interaction_json(emoji: str = "🎉", count: int = 1) -> str:
    """ساخت payload انیمیشن؛ ساختار رسمی تلگرام: {"v":1,"a":[{"t":ms,"i":emoji}]}."""
    import json
    frames = [{"t": i * 250, "i": emoji} for i in range(count)]
    return json.dumps({"v": 1, "a": frames}, ensure_ascii=False)


async def emoji_interaction(client, chat, msg_id: int, emoji: str = "🎉",
                            count: int = 1) -> bool:
    """انیمیشن ایموجی روی یک پیام مشخص (همان چیزی که با «❤» توی چت می‌بینی).

    تلگرام این متد را بین لایه‌ها جابه‌جا/حذف کرده است، پس دو مسیر امتحان می‌شود:
    ۱) RPC  messages.sendMessageEmojiInteraction  (اگر لایه‌ی فعلی داشته باشد)
    ۲) فرستادن همان ساختار به‌عنوان «اکشن» چت (راه سازگار با لایه‌های تازه)
    """
    from telethon.tl import functions as F
    from telethon.tl.types import DataJSON, SendMessageEmojiInteraction as Action
    payload = DataJSON(data=interaction_json(emoji, count))

    rpc = getattr(getattr(F, "messages", None), "SendMessageEmojiInteractionRequest", None)
    if rpc is not None:
        try:
            await client(rpc(peer=chat, msg_id=msg_id, emoticon=emoji,
                             interaction=payload))
            return True
        except Exception:                                      # noqa: BLE001
            pass
    try:
        await client.action(chat, Action(emoticon=emoji, msg_id=msg_id,
                                         interaction=payload))
        return True
    except Exception:                                          # noqa: BLE001
        return False


# ── I8: کوتاه‌کننده لینک و پیست‌بین ────────────────────────────────────────
def is_url(text: str) -> bool:
    t = text.strip()
    return t.startswith(("http://", "https://")) and " " not in t


def _http(url: str, data: bytes | None = None, timeout: float = 12.0) -> str:
    import urllib.request
    req = urllib.request.Request(url, data=data,
                                 headers={"User-Agent": "matin-bot/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:   # noqa: S310
        return r.read().decode("utf-8", "replace")


def shorten(url: str) -> str:
    """کوتاه‌کردن لینک با is.gd (بدون کلید)."""
    if not is_url(url):
        raise ValueError("لینک باید با http:// یا https:// شروع شود")
    from urllib.parse import quote
    out = _http("https://is.gd/create.php?format=simple&url=" + quote(url, safe=""))
    out = out.strip()
    if not out.startswith("http"):
        raise RuntimeError("سرویس کوتاه‌کننده پاسخ نداد")
    return out


def pastebin(text: str) -> str:
    """گذاشتن متن روی paste.rs و برگرداندن لینک."""
    if not text.strip():
        raise ValueError("متن خالی است")
    out = _http("https://paste.rs", data=text.encode("utf-8")).strip()
    if not out.startswith("http"):
        raise RuntimeError("سرویس پیست پاسخ نداد")
    return out
