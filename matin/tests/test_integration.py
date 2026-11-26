# -*- coding: utf-8 -*-
"""تست یکپارچه: کیبوردها، متن دسته‌ها، رسانه، دیتابیس — بدون توکن تلگرام."""
import io

import pytest
from PIL import Image

from bot import keyboards as K
from bot.app import cat_text
from core import games, media
from core import settings as S
from core.db import db, init_db


# ── UI ──────────────────────────────────────────────────────────────────────
def test_all_categories_render():
    for code in "ABCDEFGHIJKL":
        text, kb = cat_text(code)
        assert text and len(text) > 10, code
        assert kb is None or kb.inline_keyboard, code


def test_all_keyboards_build():
    assert K.home(True).inline_keyboard
    assert K.home(False).inline_keyboard
    assert K.no_account().inline_keyboard
    assert K.fake_menu().inline_keyboard
    assert K.games_menu().inline_keyboard
    assert K.settings_menu().inline_keyboard
    for grp in K.GROUP_TITLES:
        assert K.settings_menu(grp).inline_keyboard
    assert K.chat_picker([{"id": 1, "name": "علی", "is_group": False, "is_user": True}],
                         "fake:typing").inline_keyboard


def test_every_fake_action_has_button():
    actions = {a for _l, a, _d in K.ACTIONS}
    assert {"typing", "voice", "video", "round", "photo", "document", "sticker",
            "location", "contact", "game", "speaking", "import"} <= actions


def test_settings_has_button_for_every_field():
    kb = K.settings_menu("typing")
    datas = [b.callback_data for row in kb.inline_keyboard for b in row]
    assert any(d.startswith("set:typing.cps") for d in datas)


# ── رسانه ───────────────────────────────────────────────────────────────────
def _sample_png(w=300, h=200, color=(120, 90, 200)) -> bytes:
    img = Image.new("RGBA", (w, h), color + (255,))
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return buf.getvalue()


def test_font_supports_persian():
    assert media.font_ok() is True, "فونت فارسی پیدا نشد (assets/fonts)"


def test_to_sticker_produces_square_webp():
    out = media.to_sticker(_sample_png())
    img = Image.open(io.BytesIO(out))
    assert img.size == (512, 512)


def test_all_filters_work():
    for name in media.FILTERS:
        out = media.apply_filter(_sample_png(), name)
        size = Image.open(io.BytesIO(out)).size
        if name == "frame":          # قاب عمداً بزرگ‌تر می‌کند
            assert size[0] > 300 and size[1] > 200
        else:
            assert size == (300, 200), name


def test_text_on_image():
    out = media.text_on_image(_sample_png(), "سلام دنیا", top=True)
    assert Image.open(io.BytesIO(out)).size == (300, 200)


def test_clock_pfp():
    out = media.clock_pfp(_sample_png())
    img = Image.open(io.BytesIO(out))
    assert img.size == (640, 640)


def test_unknown_filter_raises():
    with pytest.raises(KeyError):
        media.apply_filter(_sample_png(), "nope")


# ── دیتابیس و تنظیمات ───────────────────────────────────────────────────────
@pytest.mark.asyncio
async def test_settings_clamp_and_toggle(tmp_path):
    await init_db(str(tmp_path / "t.db"))
    await S.set_value(900, "typing.cps", 999)
    assert (await S.load(900))["typing.cps"] == 40        # سقف
    await S.set_value(900, "typing.cps", 1)
    assert (await S.load(900))["typing.cps"] == 2         # کف
    before = (await S.load(900))["general.autosave"]
    await S.bump(900, "general.autosave")
    assert (await S.load(900))["general.autosave"] is not before
    await db.reset_settings(900)
    assert (await S.load(900))["typing.cps"] == S.defaults()["typing.cps"]
    await db.close()


@pytest.mark.asyncio
async def test_db_full_flow(tmp_path):
    await init_db(str(tmp_path / "t2.db"))
    await db.upsert_user(7, "u7")
    await db.save_msg(7, 100, 1, "ali", "قرارداد فردا")
    assert len(await db.search(7, "قرارداد")) == 1
    assert len(await db.search(7, "ناموجود")) == 0

    assert await db.toggle_blacklist(7, 100) is True
    assert await db.is_blacklisted(7, 100) is True
    assert await db.toggle_blacklist(7, 100) is False

    assert await db.add_warn(100, 5) == 1
    assert await db.add_warn(100, 5) == 2
    await db.reset_warn(100, 5)
    assert await db.add_warn(100, 5) == 1

    rid = await db.add_reminder(7, 100, "زنگ بزن", run_at=0)
    due = await db.due_reminders()
    assert any(r["id"] == rid for r in due)
    await db.mark_reminder_done(rid)
    assert not any(r["id"] == rid for r in await db.due_reminders())

    await db.record_score(7, "ttt", "win")
    await db.record_score(7, "ttt", "loss")
    row = (await db.my_scores(7))[0]
    assert row["wins"] == 1 and row["losses"] == 1
    await db.close()


# ── رندر بازی در همه حالت‌ها ────────────────────────────────────────────────
def test_render_all_games():
    for kind in games.GAMES:
        g = games.create(kind, f"test:{kind}", owner=1)
        text, rows = games.render(kind, g)
        assert "<b>" in text
        for row in rows:
            for label, payload in row:
                assert label and isinstance(payload, str)


def test_game_payloads_are_parseable():
    g = games.create("ttt", "test:ttt2", owner=1, vs_ai=True)
    _t, rows = games.render("ttt", g)
    cells = [p for row in rows for _l, p in row if p.startswith("ttt:") and p[4:].isdigit()]
    for c in cells:
        assert 0 <= int(c[4:]) <= 8


# ── رگرسیون: تجزیه callback های chat picker ────────────────────────────────
def test_parse_pick_handles_colons_in_action():
    from bot.app import parse_pick
    assert parse_pick("pick:fake:typing:-1001234567") == ("fake:typing", -1001234567)
    assert parse_pick("pick:slow:wbw:42") == ("slow:wbw", 42)
    assert parse_pick("pick:fake:speaking:7") == ("fake:speaking", 7)


# ── رگرسیون: هر کلید تنظیمات یا با دکمه تغییر می‌کند یا خطای تمیز می‌دهد ────
@pytest.mark.asyncio
async def test_every_setting_key_bump_or_clean_error(tmp_path):
    await init_db(str(tmp_path / "t3.db"))
    for key, spec in S.FIELDS.items():
        default = spec[0]
        if isinstance(default, str):
            with pytest.raises(ValueError):
                await S.bump(1, key)
        else:
            v1 = await S.bump(1, key)
            assert v1 is not None
    await db.close()


def test_settings_menu_only_emits_valid_callbacks():
    for grp in list(K.GROUP_TITLES) + [None]:
        kb = K.settings_menu(grp)
        for row in kb.inline_keyboard:
            for b in row:
                d = b.callback_data
                assert d in ("setg:none", "setg:reset", "home") or d.startswith(("set:", "setg:"))


# ── صفحات و منوهای جدید ────────────────────────────────────────────────────
def test_new_category_pages():
    for code in ("E", "G", "I", "J", "L"):
        text, kb = cat_text(code)
        assert text and kb is not None and kb.inline_keyboard, code


def test_new_keyboards_build():
    assert K.group_menu("گروه", {"antilink": True}, ["link"]).inline_keyboard
    assert K.effects_menu().inline_keyboard
    assert K.tools_menu().inline_keyboard
    assert K.privacy_menu().inline_keyboard
    assert K.profile_menu(True).inline_keyboard
    assert K.profile_menu(False).inline_keyboard


def test_games_menu_has_dungeon():
    datas = [b.callback_data for row in K.games_menu().inline_keyboard for b in row]
    assert "game:dungeon" in datas


def test_group_locks_all_listed():
    datas = [b.callback_data for row in K.group_menu().inline_keyboard for b in row]
    for name, _label in K.GROUP_LOCKS:
        assert f"glock:{name}" in datas


def test_effects_all_listed():
    datas = [b.callback_data for row in K.effects_menu().inline_keyboard for b in row]
    for e in K.EFFECT_EMOJIS:
        assert f"eff:{e}" in datas


def test_tools_listed():
    datas = [b.callback_data for row in K.tools_menu().inline_keyboard for b in row]
    for t in ("tool:calc", "tool:qr", "tool:pdf", "tool:ocr", "tool:ask"):
        assert t in datas
