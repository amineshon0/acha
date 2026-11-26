# -*- coding: utf-8 -*-
"""تست مافیا — نقش‌دهی، شب، رأی، شرایط برد."""
import pytest

from core.games.mafia import (CITIZEN, DETECTIVE, DOCTOR, MAFIA, Mafia,
                              role_pool)


def setup(roles: dict[int, str], owner: int = 1) -> tuple[Mafia, object]:
    m = Mafia()
    g = m.new("mafia:test", owner)
    for uid in roles:
        m.join(g, uid, f"بازیکن{uid}")
    g.state["roles"] = dict(roles)
    g.state["phase"] = "night"
    g.state["day"] = 1
    g.finished = False
    return m, g


# ── نقش‌ها ─────────────────────────────────────────────────────────────────
def test_role_pool_balances():
    assert sorted(role_pool(4)) == sorted([MAFIA, DOCTOR, CITIZEN, CITIZEN])
    assert role_pool(5).count(DETECTIVE) == 1
    assert role_pool(6).count(MAFIA) == 1
    assert role_pool(7).count(MAFIA) == 2
    assert role_pool(10).count(MAFIA) == 2
    assert len(role_pool(9)) == 9


def test_role_pool_minimum():
    with pytest.raises(ValueError):
        role_pool(3)


# ── لابی ───────────────────────────────────────────────────────────────────
def test_join_and_limits():
    m = Mafia()
    g = m.new("x", 1)
    ok, msg, _ = m.join(g, 10, "علی")
    assert ok and len(g.state["order"]) == 1
    ok, msg, _ = m.join(g, 10, "علی")
    assert not ok and "قبلاً" in msg
    for i in range(2, 12):
        m.join(g, i, f"u{i}")
    assert len(g.state["order"]) == Mafia.max_players


def test_start_requires_min_players():
    m = Mafia()
    g = m.new("x", 1)
    m.join(g, 1, "الف"); m.join(g, 2, "ب"); m.join(g, 3, "ج")
    ok, msg, evs = m.start(g, 1)
    assert not ok and "حداقل" in msg and not evs


def test_role_delivered_privately():
    m = Mafia()
    g = m.new("x", 1)
    for u in (1, 2, 3, 4):
        m.join(g, u, f"u{u}")
    ok, _msg, events = m.start(g, 1)
    assert ok
    private = [e for e in events if e.uid is not None]
    assert len(private) == 4
    assert len({e.uid for e in private}) == 4          # هر کس فقط نقش خودش
    for e in private:
        assert "نقش تو" in e.text


# ── شب ─────────────────────────────────────────────────────────────────────
def test_mafia_kill_resolved():
    m, g = setup({1: MAFIA, 2: DOCTOR, 3: CITIZEN, 4: CITIZEN})
    assert m.night_action(g, 1, 3)[0]
    m.night_action(g, 2, 4)
    text, _ev = m.resolve_night(g)
    assert g.state["alive"][3] is False
    assert "حذف شد" in text
    assert g.state["phase"] == "day"


def test_doctor_saves_target():
    m, g = setup({1: MAFIA, 2: DOCTOR, 3: CITIZEN, 4: CITIZEN})
    m.night_action(g, 1, 3)
    m.night_action(g, 2, 3)          # دکتر همان را نجات می‌دهد
    text, _ev = m.resolve_night(g)
    assert g.state["alive"][3] is True
    assert "کسی حذف نشد" in text


def test_detective_gets_result_privately():
    m, g = setup({1: MAFIA, 2: DOCTOR, 3: DETECTIVE, 4: CITIZEN, 5: CITIZEN})
    g.state["alive"] = {1: True, 2: True, 3: True, 4: True, 5: True}
    g.state["order"] = [1, 2, 3, 4, 5]
    m.night_action(g, 3, 1)
    _text, events = m.resolve_night(g)
    det = [e for e in events if e.uid == 3]
    assert det and "مافیاست" in det[0].text


def test_dead_player_cannot_act():
    m, g = setup({1: MAFIA, 2: DOCTOR, 3: CITIZEN, 4: CITIZEN})
    g.state["alive"][1] = False
    ok, msg = m.night_action(g, 1, 3)
    assert not ok and "حذف" in msg


def test_citizen_has_no_night_action():
    m, g = setup({1: MAFIA, 2: DOCTOR, 3: CITIZEN, 4: CITIZEN})
    ok, msg = m.night_action(g, 3, 1)
    assert not ok and "نقش" in msg


# ── رأی ────────────────────────────────────────────────────────────────────
def test_vote_majority_eliminates():
    m, g = setup({1: MAFIA, 2: DOCTOR, 3: CITIZEN, 4: CITIZEN})
    m.night_action(g, 1, 3); m.resolve_night(g)
    m.vote(g, 1, 4); m.vote(g, 2, 4); m.vote(g, 4, 1)
    text, finished = m.resolve_vote(g)
    assert g.state["alive"][4] is False and "حذف شد" in text


def test_vote_tie_no_elimination():
    m, g = setup({1: MAFIA, 2: DOCTOR, 3: CITIZEN, 4: CITIZEN})
    m.night_action(g, 1, None)          # شب بدون قتل
    m.resolve_night(g)
    m.vote(g, 1, 2); m.vote(g, 2, 1); m.vote(g, 3, 4); m.vote(g, 4, 3)
    text, _ = m.resolve_vote(g)
    assert all(g.state["alive"].values()) and "بی‌نتیجه" in text


def test_vote_self_rejected():
    m, g = setup({1: MAFIA, 2: DOCTOR, 3: CITIZEN, 4: CITIZEN})
    m.night_action(g, 1, 3); m.resolve_night(g)
    ok, msg = m.vote(g, 1, 1)
    assert not ok and "خودت" in msg


# ── پایان بازی ─────────────────────────────────────────────────────────────
def test_city_wins_when_mafia_dead():
    m, g = setup({1: MAFIA, 2: DOCTOR, 3: CITIZEN, 4: CITIZEN})
    m.night_action(g, 1, 3); m.resolve_night(g)
    m.vote(g, 2, 1); m.vote(g, 3, 1); m.vote(g, 4, 1)
    text, finished = m.resolve_vote(g)
    assert finished and g.state["winner"] == "city" and g.result == "win"
    assert "پایان" in text


def test_mafia_wins_when_equal():
    m, g = setup({1: MAFIA, 2: DOCTOR, 3: CITIZEN})
    g.state["alive"] = {1: True, 2: True, 3: True}
    g.state["order"] = [1, 2, 3]
    g.state["roles"] = {1: MAFIA, 2: DOCTOR, 3: CITIZEN}
    m.night_action(g, 1, 3)
    text, _ = m.resolve_night(g)
    assert g.finished and g.state["winner"] == "mafia" and "پایان" in text


# ── رندر ───────────────────────────────────────────────────────────────────
def test_render_lobby_and_phases():
    m = Mafia()
    g = m.new("x", 1)
    text, rows = m.render(g)
    assert "لابی" in text
    assert any("join" in d for _l, d in rows[0])

    for u in (1, 2, 3, 4):
        m.join(g, u, f"u{u}")
    text, rows = m.render(g)
    assert any("start" in d for row in rows for _l, d in row)

    m.start(g, 1)
    text, rows = m.render(g)
    assert "شب" in text and rows

    m.night_action(g, g.state["order"][0], g.state["order"][1])
    m.resolve_night(g)
    text, rows = m.render(g)
    assert "روز" in text and any("vote" in d for row in rows for _l, d in row)
