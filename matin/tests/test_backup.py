# -*- coding: utf-8 -*-
"""تست آرشیو/جستجوی معنایی، حذف پس‌زمینه و بخش گیفت‌ها."""
import io

import pytest
from PIL import Image, ImageDraw

from core import backup, gifts, media

# ── نرمال‌سازی و n-gram ────────────────────────────────────────────────────
def test_normalize_arabic_and_zwnj():
    assert backup.normalize("كيفي‌ت") == backup.normalize("کیفی ت") or "ک" in backup.normalize("كيفي‌ت")
    assert backup.normalize("  سلام   دنیا ") == "سلام دنیا"
    assert backup.normalize("آب") == "اب"


def test_ngrams_ignore_punct():
    g = backup.ngrams("سلام، دنیا!")
    assert "سلام" in g and "," not in "".join(g)


# ── جستجو ─────────────────────────────────────────────────────────────────
DOCS = ["قرارداد کاری فردا امضا می‌شود", "هوا امروز بارانی است",
        "مقاله‌ای درباره هوش مصنوعی و مدل زبانی"]


def test_search_ranks_relevant_first():
    res = backup.search("قرارداد", DOCS)
    assert res and res[0][1] == 0


def test_search_tolerates_typo():
    res = backup.search("قراداد", DOCS)
    assert res and res[0][1] == 0


def test_search_empty_query_or_docs():
    assert backup.search("", DOCS) == []
    assert backup.search("سلام", []) == []


def test_search_top_k():
    many = [f"پیام شماره {i} درباره فوتبال" for i in range(20)]
    assert len(backup.search("فوتبال", many, top_k=3)) <= 3


def test_cosine_identical_is_one():
    v = backup.tfidf_vectors(["سلام دنیا"])[0]
    assert backup.cosine(v, v) == pytest.approx(1.0)


# ── خروجی‌ها ──────────────────────────────────────────────────────────────
ROWS = [{"chat_id": 1, "msg_id": 2, "sender": "متین", "text": "سلام <دنیا>", "ts": 1},
        {"chat_id": 1, "msg_id": 3, "sender": "علی", "text": "خط\nدوم", "ts": 2}]


def test_export_json_roundtrip():
    import json
    data = json.loads(backup.export_json(ROWS))
    assert data["count"] == 2 and data["messages"][0]["sender"] == "متین"


def test_export_html_escapes_and_rtl():
    h = backup.export_html(ROWS)
    assert 'dir="rtl"' in h
    assert "&lt;دنیا&gt;" in h and "<دنیا>" not in h
    assert "<br>" in h                       # خط جدید حفظ می‌شود
    assert "متین" in h and "۲ پیام".replace("۲", "2") in h


def test_export_html_empty():
    assert "خالی" in backup.export_html([])


def test_stats():
    st = backup.stats(ROWS)
    assert st["messages"] == 2 and st["chats"] == 1
    assert st["top_senders"][0][0] in {"متین", "علی"}


# ── حذف پس‌زمینه ───────────────────────────────────────────────────────────
def _circle(color=(200, 30, 30), bg=(255, 255, 255), size=160) -> bytes:
    img = Image.new("RGB", (size, size), bg)
    ImageDraw.Draw(img).ellipse((size // 4, size // 4, size * 3 // 4, size * 3 // 4), fill=color)
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return buf.getvalue()


def test_remove_bg_clears_border_only():
    out = media.remove_bg(_circle())
    im = Image.open(io.BytesIO(out)).convert("RGBA")
    assert im.getpixel((0, 0))[3] == 0
    assert im.getpixel((im.width // 2, im.height // 2))[3] == 255


def test_remove_bg_ratio_and_size():
    out = media.remove_bg(_circle(size=900), size=200)
    im = Image.open(io.BytesIO(out))
    assert max(im.size) <= 200
    assert media.alpha_ratio(out) > 0.5


def test_remove_bg_keeps_colored_bg():
    out = media.remove_bg(_circle(color=(10, 10, 10), bg=(10, 10, 10)))
    assert media.alpha_ratio(out) > 0.99       # همه پس‌زمینه است


# ── گیفت / استارز ─────────────────────────────────────────────────────────
class BoomClient:
    async def __call__(self, *a, **k):
        raise RuntimeError("not available")


class StarsClient:
    def __init__(self, amount=4200):
        self.amount = amount

    async def __call__(self, request, *a, **k):
        class Bal:
            pass
        b = Bal()
        b.amount = self.amount
        return type("R", (), {"balance": b, "gifts": []})()


def test_format_balance_and_gifts():
    assert "4٬200" in gifts.format_balance(4200)
    assert "نگرفته" in gifts.format_gifts([])
    txt = gifts.format_gifts([{"title": "قلب", "stars": 50, "unique": True},
                              {"title": "خرس", "stars": None, "unique": False}])
    assert "قلب" in txt and "50⭐" in txt and "💎" in txt and "خرس" in txt


@pytest.mark.asyncio
async def test_stars_balance_ok():
    assert await gifts.stars_balance(StarsClient(777)) == 777


@pytest.mark.asyncio
async def test_stars_balance_unavailable():
    with pytest.raises(gifts.StarsUnavailable):
        await gifts.stars_balance(BoomClient())


@pytest.mark.asyncio
async def test_my_gifts_unavailable():
    with pytest.raises(gifts.StarsUnavailable):
        await gifts.my_gifts(BoomClient())


@pytest.mark.asyncio
async def test_upgrade_gift_false_on_error():
    assert await gifts.upgrade_gift(BoomClient(), 1) is False


def test_capabilities_keys():
    assert set(gifts.capabilities()) == {"stars", "gifts", "upgrade"}
