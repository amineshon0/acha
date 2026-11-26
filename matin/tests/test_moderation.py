# -*- coding: utf-8 -*-
"""تست کپچای ورودی و بن فدرالی."""
import random

import pytest

from core import moderation as M
from core.db import db, init_db

NOW = 1_700_000_000.0


# ── کپچا: ساخت ─────────────────────────────────────────────────────────────
@pytest.mark.parametrize("kind", M.KINDS)
def test_new_captcha_each_kind(kind):
    mgr = M.CaptchaManager()
    cap = mgr.new(-100, 7, kind=kind, now=NOW, rng=random.Random(1))
    assert cap.kind == kind
    assert cap.ttl == 90
    assert cap.answer
    assert 1 <= len(cap.options) <= 3
    assert all(p.startswith("cap:") for _t, p in cap.options)
    assert any(p == f"cap:{cap.answer}" for _t, p in cap.options)


def test_random_kind_is_one_of_three():
    mgr = M.CaptchaManager()
    kinds = {mgr.new(-100, i, now=NOW, rng=random.Random(i)).kind for i in range(20)}
    assert kinds <= set(M.KINDS) and len(kinds) >= 2


def test_math_captcha_answer_is_sum():
    mgr = M.CaptchaManager()
    cap = mgr.new(-100, 9, kind="math", now=NOW, rng=random.Random(3))
    values = [p.replace("cap:", "") for _t, p in cap.options]
    # گزینه‌ها یکتا هستند و پاسخ درست بین آن‌هاست
    assert len(values) == len(set(values)) == 3
    assert cap.answer in values
    assert cap.answer.isdigit()


def test_prompt_mentions_ttl_and_question():
    mgr = M.CaptchaManager()
    cap = mgr.new(-100, 7, kind="math", now=NOW)
    p = mgr.prompt(cap, "علی")
    assert "علی" in p and "90" in p and "اخراج" in p
    assert mgr.question(cap) in p


# ── کپچا: بررسی ───────────────────────────────────────────────────────────
def test_check_ok_removes_pending():
    mgr = M.CaptchaManager()
    cap = mgr.new(-100, 7, kind="button", now=NOW)
    res, got = mgr.check(-100, 7, "cap:✅", now=NOW + 5)
    assert res == "ok" and got is cap
    assert not mgr.pending


def test_wrong_answer_then_ok():
    mgr = M.CaptchaManager()
    cap = mgr.new(-100, 7, kind="math", now=NOW)
    res, _ = mgr.check(-100, 7, "cap:باطل", now=NOW + 1)
    assert res == "wrong"
    assert mgr.pending[(-100, 7)].attempts == 1
    res2, _ = mgr.check(-100, 7, f"cap:{cap.answer}", now=NOW + 2)
    assert res2 == "ok"


def test_three_strikes_evicts():
    mgr = M.CaptchaManager()
    mgr.new(-100, 7, kind="math", now=NOW)
    res = [mgr.check(-100, 7, "cap:x", now=NOW + i)[0] for i in range(3)]
    assert res == ["wrong", "wrong", "expired"]
    assert not mgr.pending


def test_expired_captcha():
    mgr = M.CaptchaManager()
    mgr.new(-100, 7, kind="button", ttl=30, now=NOW)
    res, _ = mgr.check(-100, 7, "cap:✅", now=NOW + 31)
    assert res == "expired"
    assert not mgr.pending


def test_check_unknown_user():
    mgr = M.CaptchaManager()
    assert mgr.check(-100, 404, "cap:✅", now=NOW)[0] == "not_found"


def test_expired_now_sweeps_multiple():
    mgr = M.CaptchaManager()
    mgr.new(-100, 1, kind="button", ttl=10, now=NOW)
    mgr.new(-100, 2, kind="button", ttl=10, now=NOW)
    mgr.new(-100, 3, kind="button", ttl=300, now=NOW)
    dead = mgr.expired_now(now=NOW + 60)
    assert {c.user_id for c in dead} == {1, 2}
    assert set(mgr.pending) == {(-100, 3)}


def test_payload_prefix_optional():
    mgr = M.CaptchaManager()
    mgr.new(-100, 7, kind="button", now=NOW)
    assert mgr.check(-100, 7, "✅", now=NOW)[0] == "ok"


# ── بن فدرالی ──────────────────────────────────────────────────────────────
@pytest.mark.asyncio
async def test_fed_ban_check_unban(tmp_path):
    await init_db(str(tmp_path / "f1.db"))
    uid = 42
    assert await M.fed_check(uid, 500) is False
    await M.fed_ban(uid, 500, "اسپم")
    assert await M.fed_check(uid, 500) is True
    rows = await M.fed_list(uid)
    assert len(rows) == 1 and rows[0]["reason"] == "اسپم"
    await M.fed_unban(uid, 500)
    assert await M.fed_check(uid, 500) is False
    assert await M.fed_list(uid) == []
    await db.close()


@pytest.mark.asyncio
async def test_fed_ban_is_per_owner(tmp_path):
    await init_db(str(tmp_path / "f2.db"))
    await M.fed_ban(1, 900)
    assert await M.fed_check(1, 900) is True
    assert await M.fed_check(2, 900) is False
    await db.close()


@pytest.mark.asyncio
async def test_fed_ban_idempotent_and_limit(tmp_path):
    await init_db(str(tmp_path / "f3.db"))
    await M.fed_ban(1, 900, "الف")
    await M.fed_ban(1, 900, "ب")
    rows = await M.fed_list(1)
    assert len(rows) == 1 and rows[0]["reason"] == "ب"
    for i in range(5):
        await M.fed_ban(1, 1000 + i)
    assert len(await M.fed_list(1, limit=3)) == 3
    assert len(await M.fed_list(1)) == 6
    await db.close()


@pytest.mark.asyncio
async def test_fed_summary_render(tmp_path):
    await init_db(str(tmp_path / "f4.db"))
    assert "خالی" in M.fed_summary([])
    await M.fed_ban(1, 900, "تبلیغ")
    text = M.fed_summary(await M.fed_list(1))
    assert "بن فدرالی" in text and "900" in text and "تبلیغ" in text
    await db.close()
