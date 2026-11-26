# -*- coding: utf-8 -*-
"""تست موتور گیمیک — مهم‌ترین بخش پروژه."""
import asyncio
import math

import pytest

from core.gimmicks import GimmickBusy, GimmickEngine, Trace


class StubMsg:
    _seq = 0

    def __init__(self, text: str):
        StubMsg._seq += 1
        self.id = StubMsg._seq
        self.text = text
        self.edits: list[str] = []

    async def edit(self, text: str) -> "StubMsg":
        self.text = text
        self.edits.append(text)
        return self

    async def delete(self) -> None:
        self.deleted = True


class StubClient:
    """کلاینت جعلی: هیچ تماس شبکه‌ای ندارد."""

    def __init__(self) -> None:
        self.sent: list[StubMsg] = []
        self.actions: list[object] = []

    async def send_message(self, chat, text, **kw):
        m = StubMsg(text)
        self.sent.append(m)
        return m

    async def __call__(self, request):
        self.actions.append(request.action)
        return True


def make(**settings):
    trace = Trace()
    client = StubClient()
    eng = GimmickEngine(client, account_id=1, settings=settings, trace=trace)
    return eng, client, trace


@pytest.mark.asyncio
async def test_typewriter_pacing_and_text():
    """متن باید کامل و دقیق نوشته شود و سرعت هدف رعایت شود."""
    eng, client, trace = make(**{"typing.cps": 10, "typing.interval_ms": 800,
                                 "typing.jitter": 0.0, "typing.cursor": "▌"})
    text = "سلام متین این یک تست است"          # 24 کاراکتر
    job = await eng.typewriter(123, text)
    await job.task

    msg = client.sent[0]
    assert msg.text == text, "متن نهایی باید دقیقاً همان ورودی باشد"
    # گام = ceil(cps*interval) = 8  → تعداد ادیت‌ها = ceil(24/8) = 3
    step = math.ceil(10 * 0.8)
    expected_edits = math.ceil(len(text) / step)
    assert len(msg.edits) == expected_edits + 1  # +1 برای ادیت نهایی

    # هیچ ادیتی نباید سریع‌تر از فاصله مجاز باشد
    times = [t for t, k, _ in trace.events if k == "edit"]
    gaps = [round(b - a, 2) for a, b in zip(times, times[1:])]
    assert all(g >= 0.7 for g in gaps), f"ادیت خیلی سریع: {gaps}"


@pytest.mark.asyncio
async def test_typewriter_cursor_removed_at_end():
    eng, client, _ = make(**{"typing.cps": 20, "typing.interval_ms": 800,
                             "typing.jitter": 0.0, "typing.cursor": "▌"})
    job = await eng.typewriter(1, "کوتاه")
    await job.task
    assert "▌" not in client.sent[0].text


@pytest.mark.asyncio
async def test_word_by_word_sends_each_word():
    eng, client, trace = make(**{"words.delay_ms": 600, "words.typing": False})
    text = "سلام چطوری خوبی"
    job = await eng.word_by_word(5, text)
    await job.task
    assert [m.text for m in client.sent] == text.split()
    times = [t for t, k, _ in trace.events if k == "word"]
    gaps = [round(b - a, 2) for a, b in zip(times, times[1:])]
    assert len(gaps) == len(text.split()) - 1
    assert all(0.45 <= g <= 1.1 for g in gaps), gaps


@pytest.mark.asyncio
async def test_word_by_word_respects_delay_setting():
    eng, client, trace = make(**{"words.delay_ms": 900, "words.typing": False})
    job = await eng.word_by_word(5, "یک دو سه")
    await job.task
    times = [t for t, k, _ in trace.events if k == "word"]
    # jitter بین 0.9x تا 1.15x → برای 900ms باید بین 0.75 و 1.1 بماند
    assert 0.75 <= times[1] - times[0] <= 1.1


@pytest.mark.asyncio
async def test_fake_action_sends_actions_and_cancels():
    eng, client, _ = make(**{"fake.tick_ms": 3000})
    job = await eng.fake_action(9, "typing", seconds=1)
    await job.task
    assert len(client.actions) >= 1
    # آخرین اکشن باید Cancel باشد
    assert type(client.actions[-1]).__name__ == "SendMessageCancelAction"


@pytest.mark.asyncio
async def test_fake_action_all_types_accepted():
    for action in ["voice", "video", "round", "photo", "document", "sticker",
                   "location", "contact", "game", "speaking", "import"]:
        eng, client, _ = make(**{"fake.tick_ms": 3000})
        job = await eng.fake_action(9, action, seconds=0.2)
        await job.task
        assert client.actions, action


@pytest.mark.asyncio
async def test_guard_blocks_second_gimmick_in_same_chat():
    eng, client, _ = make(**{"fake.tick_ms": 3000})
    job = await eng.fake_action(7, "typing", seconds=5)
    with pytest.raises(GimmickBusy):
        await eng.fake_action(7, "typing", seconds=5)
    job.cancel()
    await asyncio.sleep(0.05)


@pytest.mark.asyncio
async def test_stop_cancels_everything():
    eng, client, _ = make(**{"fake.tick_ms": 3000})
    await eng.fake_action(7, "typing", seconds=30)
    await eng.typewriter(8, "متن طولانی برای تست لغو کردن")
    assert eng.stop() == 2
    await asyncio.sleep(0.1)


@pytest.mark.asyncio
async def test_selfdestruct_deletes_message():
    eng, client, _ = make()
    job = await eng.selfdestruct(3, "راز", seconds=1)
    await job.task
    assert getattr(client.sent[0], "deleted", False) is True
