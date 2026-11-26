# -*- coding: utf-8 -*-
"""تست بازی دانجن‌کرالر."""
from core import games
from core.games.dungeon import Dungeon


def new(seed: int = 7):
    return Dungeon().new("demo", 1, seed=seed)


def test_new_game_state():
    g = new()
    assert g.state["hp"] == g.state["max_hp"] > 0
    assert g.state["depth"] == 1 and g.state["potions"] == 2
    assert not g.finished


def test_next_spawns_enemy():
    g = new()
    ok, _ = Dungeon().move(g, 1, "dungeon:next")
    assert ok and g.state["depth"] == 2 and g.state["enemy"]


def test_attack_damages_enemy_or_player():
    g = new()
    Dungeon().move(g, 1, "dungeon:next")
    enemy_hp = g.state["enemy"]["hp"]
    Dungeon().move(g, 1, "dungeon:attack")
    assert g.state["enemy"] is None or g.state["enemy"]["hp"] < enemy_hp


def test_kill_gives_gold_and_kills():
    g = new()
    Dungeon().move(g, 1, "dungeon:next")
    g.state["enemy"]["hp"] = 1
    ok, msg = Dungeon().move(g, 1, "dungeon:attack")
    assert ok and g.state["kills"] == 1 and g.state["gold"] > 0
    assert "نابود" in msg or "شکست" in msg


def test_potion_heals_and_decrements():
    g = new()
    g.state["hp"] = 20
    p = g.state["potions"]
    Dungeon().move(g, 1, "dungeon:potion")
    assert g.state["hp"] == 45 and g.state["potions"] == p - 1


def test_potion_empty():
    g = new()
    g.state["potions"] = 0
    ok, msg = Dungeon().move(g, 1, "dungeon:potion")
    assert not ok and "نداری" in msg


def test_cannot_advance_with_enemy():
    g = new()
    Dungeon().move(g, 1, "dungeon:next")
    ok, msg = Dungeon().move(g, 1, "dungeon:next")
    assert not ok and "دشمن" in msg


def test_death_ends_game():
    g = new()
    Dungeon().move(g, 1, "dungeon:next")
    g.state["hp"] = 1
    g.state["enemy"]["atk"] = 50
    for _ in range(5):
        Dungeon().move(g, 1, "dungeon:attack")
        if g.finished:
            break
    assert g.finished and g.result == "loss"


def test_win_at_depth_ten():
    g = new()
    g.state["depth"] = 10
    g.state["enemy"] = {"name": "باس", "hp": 1, "max_hp": 1, "atk": 1}
    Dungeon().move(g, 1, "dungeon:attack")
    assert g.finished and g.result == "win" and g.state["won"]


def test_render_has_buttons():
    g = new()
    text, rows = Dungeon().render(g)
    datas = [d for row in rows for _l, d in row]
    assert "dungeon:next" in datas
    Dungeon().move(g, 1, "dungeon:next")
    text, rows = Dungeon().render(g)
    datas = [d for row in rows for _l, d in row]
    assert "dungeon:attack" in datas


def test_registered_in_engine():
    g = games.create("dungeon", "x:1", 1)
    assert g.kind == "dungeon"
    text, _rows = games.render("dungeon", g)
    assert "دانجن" in text
