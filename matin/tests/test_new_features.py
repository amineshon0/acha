# -*- coding: utf-8 -*-
"""تست قابلیت‌های تکمیل‌شده: انیمیشن ایموجی، گزارش تایپ، میم‌ساز، کوتاه‌کننده لینک.

هیچ درخواست شبکه‌ای واقعی زده نمی‌شود (به‌جز مسیرهایی که با monkeypatch بسته شده‌اند).
"""
import io
import json
from types import SimpleNamespace

import pytest
from PIL import Image

from core import extras, llm, media
from core.db import db, init_db
from userbot.worker import AccountWorker

# ── A16: انیمیشن ایموجی ────────────────────────────────────────────────────
def test_interaction_json_shape():
    payload = json.loads(extras.interaction_json("🎉", 3))
    assert payload["v"] == 1
    assert len(payload["a"]) == 3
    assert payload["a"][0] == {"t": 0, "i": "🎉"}
    assert [f["t"] for f in payload["a"]] == [0, 250, 500]


class BadClient:
    async def __call__(self, *a, **k):
        raise RuntimeError("nope")

    async def action(self, *a, **k):
        raise RuntimeError("nope")


class ActionClient:
    """کلاینتی که RPC را ندارد ولی اکشن را می‌پذیرد (لایه‌های تازه‌ی تلگرام)."""

    def __init__(self):
        self.actions = []

    async def __call__(self, req):
        raise RuntimeError("unsupported rpc")

    async def action(self, chat, action):
        self.actions.append((chat, action))
        return None


@pytest.mark.asyncio
async def test_emoji_interaction_falls_back_to_action():
    c = ActionClient()
    assert await extras.emoji_interaction(c, "chat", 5, "🔥", 2) is True
    chat, act = c.actions[0]
    assert chat == "chat" and act.msg_id == 5 and act.emoticon == "🔥"
    assert json.loads(act.interaction.data)["a"][1]["t"] == 250


@pytest.mark.asyncio
async def test_emoji_interaction_false_when_nothing_works():
    assert await extras.emoji_interaction(BadClient(), "chat", 5) is False


# ── A17: گزارش تایپ ────────────────────────────────────────────────────────
class TypingClient:
    def __init__(self):
        self.sent = []

    async def send_message(self, chat, text, **kw):
        self.sent.append((chat, text))
        return SimpleNamespace(id=1)          # بدون delete → نباید خطا بدهد

    async def get_entity(self, uid):
        return SimpleNamespace(first_name="سارا")

    async def get_permissions(self, chat, user):
        return SimpleNamespace(is_admin=False)

    async def edit_permissions(self, *a, **k):
        pass

    async def kick_participant(self, *a, **k):
        pass

    async def __call__(self, req):
        return True


def typing_worker() -> AccountWorker:
    w = AccountWorker(uid=1, session_str="x")
    w.client = TypingClient()
    w.settings = {"general.autosave": False}
    return w


def UpdateUserTyping(chat_id=555, user_id=9):     # noqa: N802 — نام باید عیناً همین باشد
    return type("UpdateUserTyping", (), {"chat_id": chat_id, "user_id": user_id})()


@pytest.mark.asyncio
async def test_typing_watch_off_by_default(tmp_path):
    await init_db(str(tmp_path / "t1.db"))
    w = typing_worker()
    await w._maybe_typing_watch(UpdateUserTyping())
    assert w.client.sent == []
    await db.close()


@pytest.mark.asyncio
async def test_typing_watch_reports_and_dedupes(tmp_path):
    await init_db(str(tmp_path / "t2.db"))
    await db.set_group_cfg(1, 555, "typing_watch", True)
    w = typing_worker()
    w.group_cache.clear()
    await w._maybe_typing_watch(UpdateUserTyping())
    assert len(w.client.sent) == 1
    assert "سارا" in w.client.sent[0][1] and "تایپ" in w.client.sent[0][1]
    await w._maybe_typing_watch(UpdateUserTyping())      # ظرف ۱۲ ثانیه تکرار نشود
    assert len(w.client.sent) == 1
    await db.close()


@pytest.mark.asyncio
async def test_typing_watch_ignores_other_updates(tmp_path):
    await init_db(str(tmp_path / "t3.db"))
    await db.set_group_cfg(1, 555, "typing_watch", True)
    w = typing_worker()
    w.group_cache.clear()
    await w._maybe_typing_watch(type("UpdateReadHistoryInbox", (), {"chat_id": 555})())
    assert w.client.sent == []
    await db.close()


# ── F8: میم‌ساز ────────────────────────────────────────────────────────────
def _src(color=(20, 60, 140), size=320) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (size, size), color).save(buf, "PNG")
    return buf.getvalue()


def test_meme_returns_png_with_text():
    raw = _src()
    out = media.meme(raw, "وقتی می‌فهمی", "فردا امتحانه")
    img = Image.open(io.BytesIO(out))
    assert img.format == "PNG" and img.size == (320, 320)
    # متن سفید بالای عکس نوشته شده ⇒ پیکسل روشن در نوار بالا
    top = img.convert("L").crop((0, 0, 320, 60))
    assert max(top.tobytes()) > 200
    plain = Image.open(io.BytesIO(raw)).convert("L")
    assert max(plain.crop((0, 0, 320, 60)).tobytes()) < 200


def test_meme_only_top_text():
    out = media.meme(_src(), "فقط بالا")
    img = Image.open(io.BytesIO(out)).convert("L")
    assert max(img.crop((0, img.height - 60, img.width, img.height)).tobytes()) < 200


def test_meme_empty_texts_keeps_image():
    out = media.meme(_src(), "", "")
    assert Image.open(io.BytesIO(out)).size == (320, 320)


# ── متن فارسی: آینه نشود ───────────────────────────────────────────────────
def test_shape_is_not_double_reversed():
    """روی Pillow با raqm، get_display اضافه متن را آینه می‌کرد (باگ قبلی)."""
    shaped = media.shape("سلام")
    if media.HAS_RAQM:
        from arabic_reshaper import reshape
        from bidi.algorithm import get_display
        assert shaped == reshape("سلام")
        assert shaped != get_display(reshape("سلام"))
    else:
        assert shaped


# ── I8: کوتاه‌کننده و پیست ─────────────────────────────────────────────────
@pytest.mark.parametrize("bad", ["سلام", "ftp://x.y", "https://a b", ""])
def test_is_url_false(bad):
    assert extras.is_url(bad) is False


@pytest.mark.parametrize("good", ["https://example.com", "http://t.me/x"])
def test_is_url_true(good):
    assert extras.is_url(good) is True


def test_shorten_rejects_non_url():
    with pytest.raises(ValueError):
        extras.shorten("سلام")


def test_pastebin_rejects_empty():
    with pytest.raises(ValueError):
        extras.pastebin("   ")


def test_shorten_and_paste_parse_service(monkeypatch):
    calls = {}

    def fake_http(url, data=None, timeout=12.0):
        calls[url.split("?")[0]] = (url, data)
        return "https://paste.rs/abc" if data else "https://is.gd/xyz"

    monkeypatch.setattr(extras, "_http", fake_http)
    assert extras.shorten("https://example.com") == "https://is.gd/xyz"
    assert extras.pastebin("متن") == "https://paste.rs/abc"
    assert any(u.startswith("https://is.gd/create.php") for u, _ in calls.values())


def test_shorten_raises_when_service_garbage(monkeypatch):
    monkeypatch.setattr(extras, "_http", lambda *a, **k: "Error: nope")
    with pytest.raises(RuntimeError):
        extras.shorten("https://example.com")


# ── E9: پوستر پروفایل ─────────────────────────────────────────────────────
def test_poster_sizes_and_content():
    out = media.poster_pfp("۱۲", "روز تا کنکور", "اقیانوس", size=400)
    img = Image.open(io.BytesIO(out)).convert("RGB")
    assert img.size == (400, 400)
    assert media.alpha_ratio(out) == 0.0            # پوستر شفاف نیست
    # رنگ پس‌زمینه باید آبی‌تم باشد
    r, g, b = img.getpixel((5, 5))
    assert b > r


def test_poster_long_text_and_unknown_color():
    out = media.poster_pfp("یک متن نسبتاً بلند برای تست شکستن خط",
                          "زیرنویس", (10, 10, 10), size=300)
    assert Image.open(io.BytesIO(out)).size == (300, 300)


def test_poster_empty_texts_still_image():
    out = media.poster_pfp("", "", "زغال", size=200)
    assert Image.open(io.BytesIO(out)).size == (200, 200)


def test_poster_colors_registry():
    assert set(media.POSTER_COLORS) >= {"شب", "اقیانوس", "جنگل", "غروب"}


# ── J5: حذف کامل داده ─────────────────────────────────────────────────────
@pytest.mark.asyncio
async def test_purge_user_clears_everything(tmp_path):
    from core.db import db as _db, init_db as _init
    await _init(str(tmp_path / "purge.db"))
    await _db.upsert_user(5, "ali")
    await _db.save_msg(5, 1, 1, "a", "قرارداد محرمانه")
    await _db.set_setting(5, "typing.cps", 9)
    await _db.record_score(5, "ttt", "win")
    await _db.fed_ban(5, 77, "اسپم")
    await _db.audit(5, "test")

    assert await _db.search(5, "قرارداد")
    counts = await _db.purge_user(5)
    assert counts["saved"] == 1 and counts["settings"] == 1 and counts["users"] == 1
    assert await _db.search(5, "قرارداد") == []
    assert await _db.get_settings(5) == {}
    assert await _db.my_scores(5) == []
    assert await _db.fed_list(5) == []
    await _db.close()


# ── C7: ترجمه‌ی بدون کلید ──────────────────────────────────────────────────
def test_translate_free_parses_gtx(monkeypatch):
    payload = json.dumps([[["hello world", "سلام دنیا", None, None]], None,
                          "fa"]).encode()

    class Resp:
        def read(self):
            return payload

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    import urllib.request
    monkeypatch.setattr(urllib.request, "urlopen", lambda *a, **k: Resp())
    assert llm.translate_sync_free("سلام دنیا", "en") == "hello world"


def test_translate_free_raises_on_empty(monkeypatch):
    payload = json.dumps([[[]]]).encode()

    class Resp:
        def read(self):
            return payload

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    import urllib.request
    monkeypatch.setattr(urllib.request, "urlopen", lambda *a, **k: Resp())
    with pytest.raises(llm.NotConfigured):
        llm.translate_sync_free("x", "en")


@pytest.mark.asyncio
async def test_translate_falls_back_to_free(monkeypatch):
    monkeypatch.setattr(llm, "translate_sync_free", lambda *a, **k: "translated")
    assert await llm.translate("متن", "en") == "translated"


@pytest.mark.asyncio
async def test_translate_reports_clear_error_when_offline(monkeypatch):
    def boom(*a, **k):
        raise OSError("no network")
    monkeypatch.setattr(llm, "translate_sync_free", boom)
    with pytest.raises(llm.NotConfigured):
        await llm.translate("متن", "en")


def test_available_flags():
    caps = llm.available()
    assert caps["translate"] is True            # مسیر بدون کلید
    assert "llm" in caps
