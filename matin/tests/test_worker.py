# -*- coding: utf-8 -*-
"""تست ورکر اکانت: نگهبان گروه، کش ادمین، پیکربندی گروه (بدون تلگرام واقعی)."""
import time
from types import SimpleNamespace

import pytest

from core.db import db, init_db
from userbot.worker import AccountWorker


class FakePerms:
    def __init__(self, admin: bool = False):
        self.is_admin = admin
        self.is_creator = False


class FakeClient:
    def __init__(self, admin: bool = False):
        self.admin = admin
        self.perm_calls = 0
        self.actions: list[tuple] = []

    async def get_permissions(self, chat, user):
        self.perm_calls += 1
        return FakePerms(self.admin)

    async def __call__(self, req):
        return True

    async def edit_permissions(self, chat, user, **kw):
        self.actions.append(("mute", user, kw))

    async def kick_participant(self, chat, user):
        self.actions.append(("kick", user))

    async def send_message(self, chat, text, **kw):
        self.actions.append(("send", chat, text))
        return SimpleNamespace(id=1)


class FakeEvent:
    def __init__(self, text="", sender_id=5, is_group=True, admin=False, kind=None):
        self.chat_id = -100123
        self.is_group = is_group
        self.is_channel = False
        self.raw_text = text
        self.sender_id = sender_id
        self.deleted = False
        self.replies: list[str] = []
        self.photo = object() if kind == "photo" else None
        self.video = None
        self.voice = None
        self.sticker = object() if kind == "sticker" else None
        self.gif = None
        self.document = None
        self.sender = SimpleNamespace(username="ali", first_name="علی", bot=False)
        self.message = SimpleNamespace(fwd_from=None, action=None)
        self._admin = admin

    async def delete(self):
        self.deleted = True

    async def respond(self, text, **kw):
        self.replies.append(text)


def make_worker(admin=False) -> AccountWorker:
    w = AccountWorker(uid=1, session_str="x")
    w.client = FakeClient(admin=admin)
    w.settings = {"general.autosave": False, "general.blacklist_only": False}
    return w


@pytest.mark.asyncio
async def test_guard_silent_when_no_rule_enabled(tmp_path):
    await init_db(str(tmp_path / "w1.db"))
    w = make_worker()
    ev = FakeEvent(text="http://spam.com")
    await w._maybe_group_guard(ev)
    assert ev.deleted is False
    assert w.client.perm_calls == 0        # هیچ هزینه‌ی شبکه‌ای
    await db.close()


@pytest.mark.asyncio
async def test_antilink_deletes_and_warns(tmp_path):
    await init_db(str(tmp_path / "w2.db"))
    await db.set_group_cfg(1, -100123, "antilink", True)
    w = make_worker()
    ev = FakeEvent(text="ببین t.me/spam")
    await w._maybe_group_guard(ev)
    assert ev.deleted is True
    assert any("1/" in r for r in ev.replies)
    await db.close()


@pytest.mark.asyncio
async def test_lock_sticker_deletes(tmp_path):
    await init_db(str(tmp_path / "w3.db"))
    await db.set_group_cfg(1, -100123, "locks", ["sticker"])
    w = make_worker()
    ev = FakeEvent(kind="sticker")
    await w._maybe_group_guard(ev)
    assert ev.deleted is True
    await db.close()


@pytest.mark.asyncio
async def test_admin_is_exempt(tmp_path):
    await init_db(str(tmp_path / "w4.db"))
    await db.set_group_cfg(1, -100123, "antilink", True)
    w = make_worker(admin=True)
    ev = FakeEvent(text="t.me/x")
    await w._maybe_group_guard(ev)
    assert ev.deleted is False
    await db.close()


@pytest.mark.asyncio
async def test_admin_result_cached(tmp_path):
    await init_db(str(tmp_path / "w5.db"))
    await db.set_group_cfg(1, -100123, "antilink", True)
    w = make_worker()
    for _ in range(3):
        await w._maybe_group_guard(FakeEvent(text="t.me/x"))
    assert w.client.perm_calls == 1, "نتیجه‌ی ادمین باید کش شود"
    await db.close()


@pytest.mark.asyncio
async def test_warn_limit_triggers_mute(tmp_path):
    await init_db(str(tmp_path / "w6.db"))
    await db.set_group_cfg(1, -100123, "antilink", True)
    await db.set_group_cfg(1, -100123, "warn_limit", 1)
    await db.set_group_cfg(1, -100123, "warn_action", "mute")
    w = make_worker()
    ev = FakeEvent(text="t.me/x")
    await w._maybe_group_guard(ev)
    assert any(a[0] == "mute" for a in w.client.actions)
    await db.close()


@pytest.mark.asyncio
async def test_blacklisted_chat_ignored(tmp_path):
    await init_db(str(tmp_path / "w7.db"))
    await db.set_group_cfg(1, -100123, "antilink", True)
    await db.toggle_blacklist(1, -100123)
    w = make_worker()
    ev = FakeEvent(text="t.me/x")
    await w._maybe_group_guard(ev)
    assert ev.deleted is False
    await db.close()


@pytest.mark.asyncio
async def test_group_cfg_cached(tmp_path):
    await init_db(str(tmp_path / "w8.db"))
    w = make_worker()
    cfg1 = await w._group_cfg(-100999)
    await db.set_group_cfg(1, -100999, "antilink", True)
    cfg2 = await w._group_cfg(-100999)
    assert cfg1["antilink"] is False and cfg2["antilink"] is False   # از کش
    w.group_cache.clear()
    cfg3 = await w._group_cfg(-100999)
    assert cfg3["antilink"] is True
    await db.close()


@pytest.mark.asyncio
async def test_non_group_message_untouched(tmp_path):
    await init_db(str(tmp_path / "w9.db"))
    w = make_worker()
    ev = FakeEvent(text="t.me/x", is_group=False)
    await w._maybe_group_guard(ev)
    assert ev.deleted is False
    await db.close()


# ── کپچای ورودی ────────────────────────────────────────────────────────────
class JoinEvent:
    def __init__(self, user_id: int = 77, chat_id: int = -100123):
        self.chat_id = chat_id
        self.user_joined = True
        self._uid = user_id

    async def get_user(self):
        return SimpleNamespace(id=self._uid, first_name="نو", bot=False,
                               is_self=False, username="newbie")


class ButtonEvent:
    def __init__(self, data: bytes, sender_id: int = 77, chat_id: int = -100123):
        self.data = data
        self.sender_id = sender_id
        self.chat_id = chat_id
        self.answers: list[str] = []
        self.deleted = False

    async def answer(self, text="", alert=False, **kw):
        self.answers.append(text)

    async def delete(self):
        self.deleted = True


def captcha_worker() -> AccountWorker:
    w = make_worker(admin=False)
    w.settings = {"general.autosave": False, "general.captcha_ttl": 60}
    return w


@pytest.mark.asyncio
async def test_captcha_off_by_default(tmp_path):
    await init_db(str(tmp_path / "c1.db"))
    w = captcha_worker()
    await w._maybe_captcha(JoinEvent())
    assert not w.captcha.pending
    await db.close()


@pytest.mark.asyncio
async def test_captcha_prompt_sent_when_enabled(tmp_path):
    await init_db(str(tmp_path / "c2.db"))
    await db.set_group_cfg(1, -100123, "captcha", True)
    w = captcha_worker()
    w.group_cache.clear()
    ev = JoinEvent()
    await w._maybe_captcha(ev)
    assert (-100123, 77) in w.captcha.pending
    sent = [a for a in w.client.actions if a[0] == "send"]
    assert sent and "خوش آمدی" in sent[-1][2]
    await db.close()


@pytest.mark.asyncio
async def test_captcha_correct_button_verifies(tmp_path):
    await init_db(str(tmp_path / "c3.db"))
    await db.set_group_cfg(1, -100123, "captcha", True)
    w = captcha_worker()
    w.group_cache.clear()
    await w._maybe_captcha(JoinEvent())
    cap = w.captcha.pending[(-100123, 77)]
    ev = ButtonEvent(f"cap:{cap.answer}".encode())
    assert await w._on_captcha_button(ev) is True
    assert "تأیید" in ev.answers[0]
    assert not w.captcha.pending
    await db.close()


@pytest.mark.asyncio
async def test_captcha_three_wrong_kicks(tmp_path):
    await init_db(str(tmp_path / "c4.db"))
    await db.set_group_cfg(1, -100123, "captcha", True)
    w = captcha_worker()
    w.group_cache.clear()
    await w._maybe_captcha(JoinEvent())
    for _ in range(2):
        ev = ButtonEvent(b"cap:zzz")
        await w._on_captcha_button(ev)
        assert "اشتباه" in ev.answers[0]
    third = ButtonEvent(b"cap:zzz")
    await w._on_captcha_button(third)
    assert any(a[0] == "kick" and a[1] == 77 for a in w.client.actions)
    assert not w.captcha.pending
    await db.close()


@pytest.mark.asyncio
async def test_captcha_non_captcha_button_ignored(tmp_path):
    w = captcha_worker()
    assert await w._on_captcha_button(ButtonEvent(b"m:main")) is False


@pytest.mark.asyncio
async def test_captcha_expired_sweep_kicks(tmp_path):
    await init_db(str(tmp_path / "c5.db"))
    await db.set_group_cfg(1, -100123, "captcha", True)
    w = captcha_worker()
    w.group_cache.clear()
    await w._maybe_captcha(JoinEvent())
    cap = w.captcha.pending[(-100123, 77)]
    cap.created -= 10_000
    dead = w.captcha.expired_now()
    assert len(dead) == 1
    await w._captcha_kick(dead[0].chat_id, dead[0].user_id, dead[0])
    assert any(a[0] == "kick" for a in w.client.actions)
    await db.close()


# ── فدرال: کش ──────────────────────────────────────────────────────────────
@pytest.mark.asyncio
async def test_fed_ban_cache_and_hit(tmp_path):
    await init_db(str(tmp_path / "f5.db"))
    await db.fed_ban(1, 500, "اسپم")
    w = captcha_worker()
    assert await w._is_fed_banned(500) is True
    calls = len(w._fed_cache)
    assert calls == 1
    assert await w._is_fed_banned(500) is True       # از کش
    assert await w._is_fed_banned(501) is False
    await db.close()


@pytest.mark.asyncio
async def test_fed_enforce_kicks_banned_sender(tmp_path):
    await init_db(str(tmp_path / "f6.db"))
    await db.fed_ban(1, 5, "تبلیغ")
    await db.set_group_cfg(1, -100123, "fed_enforce", True)
    w = captcha_worker()
    w.group_cache.clear()
    ev = FakeEvent(text="سلام")
    await w._maybe_group_guard(ev)
    assert any(a[0] == "kick" and a[1] == 5 for a in w.client.actions)
    await db.close()
