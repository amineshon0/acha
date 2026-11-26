# -*- coding: utf-8 -*-
"""تست ابزارهای تکمیلی: ماشین‌حساب امن، QR، PDF، افکت‌ها، اسپویلر."""
import io

import pytest
from pypdf import PdfWriter

from core import extras


# ── ماشین‌حساب ─────────────────────────────────────────────────────────────
@pytest.mark.parametrize("expr,expected", [
    ("2+3", 5), ("10/4", 2.5), ("2^10", 1024), ("(2+3)*4", 20),
    ("10%3", 1), ("-5+2", -3), ("sqrt(16)", 4), ("round(3.7)", 4),
    ("۲+۳", 5),
])
def test_calc_valid(expr, expected):
    assert extras.calc(expr) == pytest.approx(expected)


@pytest.mark.parametrize("bad", [
    "__import__('os').system('ls')", "open('/etc/passwd')", "os.system('ls')",
    "1+", "", "9**9**9", "exec('x')",
])
def test_calc_rejects_unsafe(bad):
    with pytest.raises((ValueError, SyntaxError)):
        extras.calc(bad)


def test_fmt_num():
    assert extras.fmt_num(5.0) == "5"
    assert extras.fmt_num(2.5) == "2.5"


# ── افکت و ری‌اکشن ─────────────────────────────────────────────────────────
def test_effect_ids():
    assert extras.effect_id("🎉") == 5046509860389126442
    assert extras.effect_id("ناموجود") is None
    assert len(extras.EFFECTS) >= 15


def test_spoiler_wraps():
    out = extras.spoiler("راز")
    assert out.startswith("<tg-spoiler>") and out.endswith("</tg-spoiler>")


def test_reactions_list():
    assert "🔥" in extras.REACTIONS and len(extras.REACTIONS) >= 10


def test_capabilities_keys():
    caps = extras.capabilities()
    assert set(caps) >= {"effects", "reactions", "spoiler", "draft", "story", "qr",
                         "pdf", "ocr"}


# ── QR ─────────────────────────────────────────────────────────────────────
def test_qr_png_is_png():
    raw = extras.qr_png("https://t.me/matin")
    assert raw.startswith(b"\x89PNG") and len(raw) > 200


# ── PDF ────────────────────────────────────────────────────────────────────
def _blank_pdf(pages: int = 1) -> bytes:
    w = PdfWriter()
    for _ in range(pages):
        w.add_blank_page(width=100, height=100)
    buf = io.BytesIO()
    w.write(buf)
    return buf.getvalue()


def test_pdf_merge_and_info():
    a, b = _blank_pdf(2), _blank_pdf(1)
    merged = extras.pdf_merge([a, b])
    assert extras.pdf_info(merged)["pages"] == 3


def test_pdf_split():
    raw = _blank_pdf(3)
    one = extras.pdf_split(raw, 2)
    assert extras.pdf_info(one)["pages"] == 1


def test_pdf_split_out_of_range():
    with pytest.raises(IndexError):
        extras.pdf_split(_blank_pdf(1), 5)


# ── OCR ────────────────────────────────────────────────────────────────────
def test_ocr_reports_missing_engine():
    if extras.ocr_available():
        pytest.skip("tesseract نصب است")
    with pytest.raises(RuntimeError):
        extras.ocr(b"fake")
