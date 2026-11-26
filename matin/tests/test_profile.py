# -*- coding: utf-8 -*-
"""تست پروفایل پویا: قالب‌ها، چرخش، کلون، revert."""
from datetime import datetime
from types import SimpleNamespace

import pytest
from telethon.tl.functions.account import UpdateProfileRequest
from telethon.tl.functions.photos import UploadProfilePhotoRequest
from telethon.tl.functions.users import GetFullUserRequest

from core import profile
from core.db import db, init_db

NOW = datetime(2026, 11, 22, 17, 5)          # یکشنبه


class FakeMe:
    id = 42
    first_name = "متین | 💻"
    last_name = ""
    username = "matin"


class FakeClient:
    def __init__(self, photo: bytes | None = b"\x89PNG\r\n\x1a\nfake"):
        self.calls: list[object] = []
        self.photo = photo

    async def __call__(self, req):
        self.calls.append(req)
        if isinstance(req, GetFullUserRequest):
            return SimpleNamespace(
                users=[SimpleNamespace(id=7, first_name="علی", last_name="رضایی",
                                       username="ali")],
                full_user=SimpleNamespace(about="بیوی علی"),
            )
        return True

    async def get_me(self):
        return FakeMe()

    async def download_profile_photo(self, target, file=None):
        return self.photo

    async def upload_file(self, f):
        return "uploaded"


# ── قالب‌ها ────────────────────────────────────────────────────────────────
def test_g2j_known_dates():
    assert profile.g2j(2026, 11, 22) == (1405, 9, 1)     # ۱ آذر ۱۴۰۵
    assert profile.g2j(2026, 3, 21) == (1405, 1, 1)      # نوروز
    assert profile.jdate(NOW) == "1405/09/01"


def test_render_bio_placeholders():
    out = profile.render_bio("🕒 {time} | {weekday} | {month} | {date}", NOW)
    assert "17:05" in out and "یکشنبه" in out and "آذر" in out and "1405/09/01" in out


def test_render_bio_truncates():
    out = profile.render_bio("{time}" + "ا" * 200, NOW)
    assert len(out) <= 70


def test_render_name_placeholders():
    out = profile.render_name("{name} | {hh}", NOW, "متین")
    assert out == "متین | 17"


def test_render_name_limit():
    assert len(profile.render_name("م" * 200, NOW)) <= 64


# ── چرخش خودکار ────────────────────────────────────────────────────────────
@pytest.mark.asyncio
async def test_rotate_once_applies_bio_and_name():
    client = FakeClient()
    st = profile.RotateState()
    settings = {"profile.bio": "🕒 {time}", "profile.name": "{name} | {hh}",
                "profile.clock": False, "profile.rotate_min": 60}
    done = await profile.rotate_once(client, settings, 42, st, NOW)
    assert any(d.startswith("bio=") for d in done)
    assert any(isinstance(c, UpdateProfileRequest) for c in client.calls)
    assert st.last_minute == "202611221705"


@pytest.mark.asyncio
async def test_rotate_once_idempotent_in_same_minute():
    client = FakeClient()
    st = profile.RotateState()
    settings = {"profile.bio": "🕒 {time}", "profile.name": "{name}", "profile.clock": False}
    await profile.rotate_once(client, settings, 42, st, NOW)
    done2 = await profile.rotate_once(client, settings, 42, st, NOW)
    assert not any(d.startswith("bio=") for d in done2)


@pytest.mark.asyncio
async def test_rotate_once_clock_photo():
    client = FakeClient()
    st = profile.RotateState(last_photo=0.0)
    settings = {"profile.bio": "", "profile.name": "{name}", "profile.clock": True,
                "profile.rotate_min": 60}
    done = await profile.rotate_once(client, settings, 42, st, NOW)
    assert "photo=clock" in done
    assert any(isinstance(c, UploadProfilePhotoRequest) for c in client.calls)


# ── کلون و بازگشت ──────────────────────────────────────────────────────────
@pytest.mark.asyncio
async def test_clone_then_revert(tmp_path):
    await init_db(str(tmp_path / "p.db"))
    client = FakeClient()
    ok, msg = await profile.clone(client, 42, 7)
    assert ok and "کپی" in msg
    snap = await db.get_profile_snap(42)
    assert snap and snap["first_name"].startswith("متین")

    client2 = FakeClient()
    ok2, msg2 = await profile.revert(client2, 42)
    assert ok2 and "برگشت" in msg2
    names = [c.first_name for c in client2.calls
             if isinstance(c, UpdateProfileRequest) and c.first_name]
    assert names and "متین" in names[0]
    await db.close()


@pytest.mark.asyncio
async def test_revert_without_snapshot(tmp_path):
    await init_db(str(tmp_path / "p2.db"))
    ok, msg = await profile.revert(FakeClient(), 999)
    assert not ok and "اسنپ‌شات" in msg
    await db.close()


@pytest.mark.asyncio
async def test_apply_photo_uses_upload(tmp_path):
    client = FakeClient()
    assert await profile.apply_photo(client, b"\x89PNG...") is True
    assert any(isinstance(c, UploadProfilePhotoRequest) for c in client.calls)
