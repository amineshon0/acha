# -*- coding: utf-8 -*-
"""تست لایه‌ی رابط کاربری مافیا: لابی، نقش‌دهی خصوصی، شب، روز، پایان.

هیچ اتصال واقعی به تلگرام نیست؛ یک Bot جعلی پیام‌ها را ثبت می‌کند و می‌توان
«کاربری که ربات را استارت نکرده» را شبیه‌سازی کرد.
"""
from types import SimpleNamespace

import pytest
from aiogram.exceptions import TelegramForbiddenError

from bot import mafia_ui as UI


class FakeBot:
    def __init__(self):
        self.sent: list[tuple] = []
        self.forbidden: set[int] = set()
        self._mid = 0

    async def send_message(self, chat_id, text, reply_markup=None, **kw):
        if chat_id in self.forbidden:
            raise TelegramForbiddenError(method=SimpleNamespace(), message="Forbidden")
        self._mid += 1
        self.sent.append((chat_id, text, reply_markup))
        return SimpleNamespace(message_id=self._mid)

    async def edit_message_text(self, text, chat_id=None, message_id=None,
                                reply_markup=None, **kw):
        self.sent.append((chat_id, "EDIT:" + text, reply_markup))
        return SimpleNamespace(message_id=message_id)

    def texts_to(self, chat_id: int) -> list[str]:
        return [t for c, t, _k in self.sent if c == chat_id]


class FakeCQ:
    def __init__(self, data: str, uid: int = 1, chat_id: int = -100, name: str = "علی",
                 bot: FakeBot | None = None):
        self.data = data
        self.from_user = SimpleNamespace(id=uid, full_name=name, first_name=name)
        self.bot = bot or FakeBot()
        self.answers: list[str] = []
        self.message = SimpleNamespace(
            chat=SimpleNamespace(id=chat_id),
            answer=self._answer_msg,
            message_id=999,
            edit_text=self._edit)
        self.answer = self._answer

    async def _answer(self, text, show_alert=False, **kw):
        self.answers.append(text)

    async def _answer_msg(self, text, reply_markup=None, **kw):
        self.bot._mid += 1
        self.bot.sent.append((self.message.chat.id, text, reply_markup))
        return SimpleNamespace(message_id=self.bot._mid)

    async def _edit(self, text, reply_markup=None, **kw):
        self.bot.sent.append((self.message.chat.id, "EDIT:" + text, reply_markup))


@pytest.fixture(autouse=True)
def clean_state():
    UI.BY_CHAT.clear()
    UI.BY_KEY.clear()
    UI.PENDING.clear()
    yield
    UI.BY_CHAT.clear()
    UI.BY_KEY.clear()
    UI.PENDING.clear()


def game_of(cq: FakeCQ):
    return UI.BY_CHAT[cq.message.chat.id]


async def make_lobby(n: int = 4, bot: FakeBot | None = None) -> tuple[FakeBot, object]:
    """لابی با n بازیکن؛ برمی‌گرداند (ربات, بازی)."""
    bot = bot or FakeBot()
    owner = FakeCQ("game:mafia", uid=1, name="علی", bot=bot)
    await UI.mafia_new(owner)
    g = game_of(owner)
    for i in range(2, n + 1):
        cq = FakeCQ("mafia:join", uid=i, name=f"بازیکن{i}", bot=bot)
        await UI.mafia_click(cq)
    return bot, g


# ── لابی ───────────────────────────────────────────────────────────────────
@pytest.mark.asyncio
async def test_lobby_created_with_owner():
    bot, g = await make_lobby(1)
    assert g.state["phase"] == "lobby"
    assert g.state["order"] == [1]
    assert g.key in UI.BY_KEY
    assert any("لابی مافیا" in t for t in bot.texts_to(-100))


@pytest.mark.asyncio
async def test_join_updates_lobby():
    bot, g = await make_lobby(3)
    assert len(g.state["order"]) == 3
    assert g.state["names"][2] == "بازیکن2"


@pytest.mark.asyncio
async def test_click_without_game_warns():
    cq = FakeCQ("mafia:join", uid=7)
    await UI.mafia_click(cq)
    assert "بازی فعالی نیست" in cq.answers[0]


@pytest.mark.asyncio
async def test_start_needs_four_players():
    bot, g = await make_lobby(3)
    cq = FakeCQ("mafia:start", uid=1, bot=bot)
    await UI.mafia_click(cq)
    assert any("حداقل" in a for a in cq.answers)
    assert g.state["phase"] == "lobby"


# ── شروع و نقش‌دهی ─────────────────────────────────────────────────────────
@pytest.mark.asyncio
async def test_start_sends_private_roles_and_night_prompts():
    bot, g = await make_lobby(4)
    cq = FakeCQ("mafia:start", uid=1, bot=bot)
    await UI.mafia_click(cq)
    assert g.state["phase"] == "night"
    for uid in g.state["order"]:
        dms = bot.texts_to(uid)
        assert dms, f"بازیکن {uid} هیچ پیامی نگرفت"
        assert any("نقش تو" in t or "شهر در خواب است" in t or "شب" in t for t in dms)
    # نقش‌ها دقیقاً یک‌بار به هر بازیکن گفته شده و هیچ نقش مافیایی عمومی نشده
    public = " ".join(bot.texts_to(-100))
    assert "نقش تو" not in public


@pytest.mark.asyncio
async def test_forbidden_dm_queued_then_flushed():
    bot = FakeBot()
    bot.forbidden.add(3)
    bot2, g = await make_lobby(4, bot=bot)
    cq = FakeCQ("mafia:start", uid=1, bot=bot)
    await UI.mafia_click(cq)
    assert 3 in UI.PENDING and UI.PENDING[3]
    assert any("استارت" in t for t in bot.texts_to(-100))

    bot.forbidden.clear()
    sent = await UI.flush_pending(bot, 3)
    assert sent == len(UI.PENDING.get(3, [])) or sent >= 1
    assert not UI.PENDING.get(3)
    assert any("نقش تو" in t for t in bot.texts_to(3))


# ── شب ─────────────────────────────────────────────────────────────────────
def role_uid(g, role: str) -> int:
    return next(u for u, r in g.state["roles"].items() if r == role)


@pytest.mark.asyncio
async def test_citizen_cannot_act_at_night():
    bot, g = await make_lobby(4)
    await UI.mafia_click(FakeCQ("mafia:start", uid=1, bot=bot))
    citizen = next(u for u, r in g.state["roles"].items() if r == "citizen")
    target = next(u for u in g.state["order"] if u != citizen)
    cq = FakeCQ(f"mafia:night:{target}", uid=citizen, bot=bot)
    await UI.mafia_click(cq)
    assert any("نقش تو" in a or "شب" in a for a in cq.answers)
    assert g.state["night"] == {}


@pytest.mark.asyncio
async def test_night_resolves_after_all_roles_act():
    bot, g = await make_lobby(5)                    # ۵ نفر ⇒ کارآگاه هم دارد
    await UI.mafia_click(FakeCQ("mafia:start", uid=1, bot=bot))
    mafia, doctor, detective = (role_uid(g, "mafia"), role_uid(g, "doctor"),
                                role_uid(g, "detective"))
    victim = next(u for u in g.state["order"] if u != mafia)

    await UI.mafia_click(FakeCQ(f"mafia:night:{victim}", uid=mafia, bot=bot))
    assert g.state["phase"] == "night"              # منتظر بقیه
    await UI.mafia_click(FakeCQ(f"mafia:night:{victim}", uid=doctor, bot=bot))
    assert g.state["phase"] == "night"
    await UI.mafia_click(FakeCQ(f"mafia:night:{victim}", uid=detective, bot=bot))
    assert g.state["phase"] == "day"                 # همه اقدام کردند
    # دکتر خودش را نجات داد ⇒ کسی نمرده
    assert g.state["alive"][victim] is True
    assert any("صبح" in t or "امشب" in t for t in bot.texts_to(-100))
    # نتیجه‌ی کارآگاه فقط خصوصی
    assert any("تحقیق" in t for t in bot.texts_to(detective))


@pytest.mark.asyncio
async def test_night_no_doctor_save_kills_target():
    bot, g = await make_lobby(4)                    # ۴ نفر ⇒ بدون کارآگاه
    await UI.mafia_click(FakeCQ("mafia:start", uid=1, bot=bot))
    mafia, doctor = role_uid(g, "mafia"), role_uid(g, "doctor")
    victim = next(u for u in g.state["order"] if u not in (mafia, doctor))
    await UI.mafia_click(FakeCQ(f"mafia:night:{victim}", uid=mafia, bot=bot))
    await UI.mafia_click(FakeCQ(f"mafia:night:{doctor}", uid=doctor, bot=bot))
    assert g.state["alive"][victim] is False


# ── روز و پایان ────────────────────────────────────────────────────────────
@pytest.mark.asyncio
async def test_full_game_city_wins():
    bot, g = await make_lobby(4)
    await UI.mafia_click(FakeCQ("mafia:start", uid=1, bot=bot))
    mafia = role_uid(g, "mafia")
    guard = 0
    while not g.finished and guard < 12:
        guard += 1
        if g.state["phase"] == "night":
            doctor = next((u for u, r in g.state["roles"].items()
                           if r == "doctor" and g.state["alive"].get(u)), None)
            if doctor:
                await UI.mafia_click(FakeCQ(f"mafia:night:{doctor}", uid=doctor, bot=bot))
            await UI.mafia_click(FakeCQ("mafia:resolve", uid=1, bot=bot))
        elif g.state["phase"] == "day":
            for uid in UI._alive(g):
                if uid == mafia:
                    continue
                await UI.mafia_click(FakeCQ(f"mafia:vote:{mafia}", uid=uid, bot=bot))
            await UI.mafia_click(FakeCQ("mafia:tally", uid=1, bot=bot))
    assert g.finished and g.state["winner"] == "city"
    assert g.state["alive"][mafia] is False
    assert -100 not in UI.BY_CHAT


@pytest.mark.asyncio
async def test_vote_rejects_dead_and_self():
    bot, g = await make_lobby(4)
    await UI.mafia_click(FakeCQ("mafia:start", uid=1, bot=bot))
    mafia = role_uid(g, "mafia")
    # شب: مافیا یک نفر را می‌زند، دکتر کس دیگری را نجات می‌دهد
    doctor = role_uid(g, "doctor")
    victim = next(u for u in g.state["order"] if u not in (mafia, doctor))
    await UI.mafia_click(FakeCQ(f"mafia:night:{victim}", uid=mafia, bot=bot))
    await UI.mafia_click(FakeCQ(f"mafia:night:{doctor}", uid=doctor, bot=bot))
    assert g.state["phase"] == "day"

    cq = FakeCQ(f"mafia:vote:{mafia}", uid=mafia, bot=bot)
    await UI.mafia_click(cq)                                     # رأی به خودش
    assert any("خودت" in a for a in cq.answers)
    dead_cq = FakeCQ(f"mafia:vote:{victim}", uid=next(iter(UI._alive(g))), bot=bot)
    await UI.mafia_click(dead_cq)
    assert any("حذف" in a for a in dead_cq.answers)


# ── پل دکمه‌های خصوصی ──────────────────────────────────────────────────────
@pytest.mark.asyncio
async def test_dm_button_bridge_uses_game_key():
    bot, g = await make_lobby(4)
    await UI.mafia_click(FakeCQ("mafia:start", uid=1, bot=bot))
    mafia = role_uid(g, "mafia")
    victim = next(u for u in g.state["order"] if u != mafia)
    cq = FakeCQ(f"mg:{g.key}:night:{victim}", uid=mafia, bot=bot)
    await UI.mafia_dm_click(cq)
    assert g.state["night"]["mafia"] == victim
    bad = FakeCQ("mg:nokey:night:1", uid=mafia, bot=bot)
    await UI.mafia_dm_click(bad)
    assert any("تمام شده" in a or "نامعتبر" in a for a in bad.answers)


@pytest.mark.asyncio
async def test_new_round_after_finish():
    bot, g = await make_lobby(4)
    await UI.mafia_click(FakeCQ("mafia:start", uid=1, bot=bot))
    mafia = role_uid(g, "mafia")
    while not g.finished:
        if g.state["phase"] == "night":
            await UI.mafia_click(FakeCQ("mafia:resolve", uid=1, bot=bot))
        else:
            for uid in UI._alive(g):
                if uid != mafia:
                    await UI.mafia_click(FakeCQ(f"mafia:vote:{mafia}", uid=uid, bot=bot))
            await UI.mafia_click(FakeCQ("mafia:tally", uid=1, bot=bot))
    assert -100 not in UI.BY_CHAT
    # دکمه‌ی «بازی جدید» روی پیام پایانی باید دوباره لابی بسازد
    bot2 = FakeBot()
    await UI.mafia_click(FakeCQ("mafia:new", uid=1, bot=bot2))
    fresh = UI.BY_CHAT[-100]
    assert fresh.state["phase"] == "lobby" and fresh.state["order"] == [1]
    assert fresh.key != g.key


@pytest.mark.asyncio
async def test_cancel_clears_game():
    bot, g = await make_lobby(4)
    cq = FakeCQ("mafia:cancel", uid=1, bot=bot)
    await UI.mafia_click(cq)
    assert -100 not in UI.BY_CHAT
    assert any("لغو" in t for t in bot.texts_to(-100))
