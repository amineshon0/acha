# -*- coding: utf-8 -*-
"""تست منطق مدیریت گروه — تصمیم‌ها بدون تلگرام."""
from core.grouptools import (DEFAULTS, MsgMeta, RateTracker, check, cfg_with_defaults,
                             in_night, render_welcome, toggle_lock, warn_outcome)


def cfg(**kw):
    c = cfg_with_defaults(None)
    c.update(kw)
    return c


def test_defaults_ignore_unknown_keys():
    c = cfg_with_defaults({"antilink": True, "hack": "x"})
    assert c["antilink"] is True and "hack" not in c


def test_clean_message_allowed():
    acts = check(cfg(), MsgMeta(text="سلام", sender_id=5))
    assert [a.kind for a in acts] == ["allow"]


def test_admin_bypasses_everything():
    acts = check(cfg(antilink=True, locks=["media"]),
                 MsgMeta(text="http://x.com", has_link=True, kind="photo", is_admin=True))
    assert [a.kind for a in acts] == ["allow"]


def test_antilink_deletes_and_warns():
    acts = check(cfg(antilink=True), MsgMeta(text="ببین t.me/x", has_link=True))
    kinds = [a.kind for a in acts]
    assert "delete" in kinds and "warn" in kinds


def test_lock_media_deletes_photo():
    acts = check(cfg(locks=["media"]), MsgMeta(kind="photo"))
    assert acts[0].kind == "delete" and acts[0].reason == "lock:photo"


def test_lock_specific_kind_only():
    acts = check(cfg(locks=["sticker"]), MsgMeta(kind="photo"))
    assert acts[0].kind == "allow"
    acts = check(cfg(locks=["sticker"]), MsgMeta(kind="sticker"))
    assert acts[0].kind == "delete"


def test_antiforward():
    acts = check(cfg(antiforward=True), MsgMeta(text="x", is_forward=True))
    assert any(a.kind == "delete" and a.reason == "antiforward" for a in acts)


def test_antibot_kicks():
    acts = check(cfg(antibot=True), MsgMeta(is_bot=True))
    assert [a.kind for a in acts] == ["delete", "kick"]


def test_antiflood_window():
    rt = RateTracker()
    c = cfg(antiflood=3, flood_window=10)
    for i in range(3):
        rt.hit(1, 42, now=100 + i)
    acts = check(c, MsgMeta(text="x", sender_id=42), rate=rt, chat_id=1, now=103)
    assert any(a.reason == "antiflood" for a in acts)
    # بعد از پنجره، دیگر جریمه ندارد
    acts2 = check(c, MsgMeta(text="x", sender_id=42), rate=rt, chat_id=1, now=200)
    assert not any(a.reason == "antiflood" for a in acts2)


def test_night_mode_windows():
    assert in_night(cfg(night_start=23, night_end=7), 23) is True
    assert in_night(cfg(night_start=23, night_end=7), 3) is True
    assert in_night(cfg(night_start=23, night_end=7), 12) is False
    assert in_night(cfg(night_start=1, night_end=6), 2) is True
    assert in_night(cfg(), 3) is False


def test_welcome_placeholders():
    meta = MsgMeta(sender_id=77, sender_name="علی", sender_username="ali")
    out = render_welcome("سلام {name} ({username}) در {chat}", meta, "گروه تست")
    assert "علی" in out and "ali" in out and "گروه تست" in out


def test_warn_outcome():
    c = cfg(warn_limit=3, warn_action="ban")
    assert warn_outcome(c, 1) is None
    a = warn_outcome(c, 3)
    assert a and a.kind == "ban"


def test_toggle_lock():
    c = cfg()
    c = toggle_lock(c, "link")
    assert "link" in c["locks"]
    c = toggle_lock(c, "link")
    assert "link" not in c["locks"]
    try:
        toggle_lock(c, "nope")
        assert False, "باید KeyError بدهد"
    except KeyError:
        pass


def test_log_chat_action_appended():
    acts = check(cfg(log_chat=-100999), MsgMeta(text="سلام"))
    assert any(a.kind == "log" for a in acts)


def test_service_message_ignored():
    acts = check(cfg(antilink=True), MsgMeta(is_service=True))
    assert [a.kind for a in acts] == ["allow"]
