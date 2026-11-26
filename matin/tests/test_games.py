# -*- coding: utf-8 -*-
"""تست موتور بازی‌ها — درستی منطق برد/باخت/نوبت/هوش مصنوعی."""
import random

from core.games import (EMPTY, O, X, GAMES, GuessNumber, TicTacToe, Wordle,
                        best_move, create, get, score_guess, WORDS, _winner)


# ── دوز ─────────────────────────────────────────────────────────────────────
def test_win_detection():
    board = [X, X, X, 0, O, 0, O, 0, 0]
    assert _winner(board) == X
    assert _winner([X, 0, 0, X, O, 0, X, O, 0]) == X   # ستون
    assert _winner([X, O, 0, O, X, 0, 0, 0, X]) == X   # قطر
    assert _winner([0] * 9) == 0


def test_ttt_solo_play_and_ai_responds():
    ttt = GAMES["ttt"]
    g = ttt.new("bot:1", owner=100, vs_ai=True, difficulty="hard")
    ok, _ = ttt.move(g, 100, "ttt:4")
    assert ok
    assert g.state["board"][4] == X
    assert sum(1 for c in g.state["board"] if c == O) == 1, "ربات باید حرکت کرده باشد"


def test_ttt_rejects_occupied_cell():
    ttt = GAMES["ttt"]
    g = ttt.new("bot:2", owner=1, vs_ai=True)
    ttt.move(g, 1, "ttt:0")
    g.state["turn"] = X
    ok, msg = ttt.move(g, 1, "ttt:0")
    assert not ok and "پر" in msg


def test_ttt_ai_hard_never_loses():
    """ربات در حالت سخت هرگز نباید ببازد (۷۰ بازی تصادفی)."""
    ttt = GAMES["ttt"]
    for i in range(70):
        g = ttt.new(f"bot:x{i}", owner=1, vs_ai=True, difficulty="hard")
        while not g.finished:
            empties = [j for j in range(9) if g.state["board"][j] == EMPTY]
            if not empties:
                break
            if g.state["turn"] == X:
                ttt.move(g, 1, f"ttt:{random.choice(empties)}")
            else:
                g.state["turn"] = X  # نباید رخ دهد
        assert g.result != "win", "هوش مصنوعی سخت باخت!"


def test_ttt_duo_turns_and_join():
    ttt = GAMES["ttt"]
    g = ttt.new("grp:1", owner=10, vs_ai=False)
    ok, _ = ttt.join(g, 10)
    assert ok and g.state["marks"][10] == X
    # حرکت قبل از پیوستن نفر دوم
    ok, msg = ttt.move(g, 10, "ttt:0")
    assert not ok and "دوم" in msg
    ok, _ = ttt.join(g, 20)
    assert ok and g.state["marks"][20] == O
    ok, _ = ttt.move(g, 10, "ttt:0")
    assert ok
    ok, msg = ttt.move(g, 10, "ttt:1")          # نوبت ۲۰ است
    assert not ok and "نوبت" in msg
    ok, _ = ttt.move(g, 20, "ttt:1")
    assert ok and g.state["board"][1] == O


def test_ttt_duo_win():
    ttt = GAMES["ttt"]
    g = ttt.new("grp:2", owner=1, vs_ai=False)
    ttt.join(g, 1); ttt.join(g, 2)
    for cell in (0, 1, 2):      # X می‌برد ردیف اول
        ttt.move(g, 1, f"ttt:{cell}")
        if g.finished:
            break
        ttt.move(g, 2, f"ttt:{cell + 4}")
    assert g.finished and g.result == "win"


def test_best_move_blocks_immediate_threat():
    board = [X, X, 0, 0, O, 0, 0, 0, 0]
    assert best_move(board, O) == 2


def test_ttt_render_has_9_buttons():
    ttt = GAMES["ttt"]
    g = ttt.new("bot:3", owner=1, vs_ai=True)
    text, rows = ttt.render(g)
    cells = [b for row in rows for b in row if b[1].startswith("ttt:") and b[1][4:].isdigit()]
    assert len(cells) == 9


# ── وردل ────────────────────────────────────────────────────────────────────
def test_word_list_all_five_letters():
    for w in WORDS:
        assert len(w) == 5, f"«{w}» {len(w)} حرفی است"


def test_score_exact_and_partial():
    assert score_guess("کتابی", "کتابی") == [2] * 5
    assert score_guess("ناراب", "باران") == [1, 2, 2, 2, 1]


def test_score_duplicate_letters_counted_once():
    # target: سپیده  (س پ ی د ه) — یک «س» دارد
    assert score_guess("سسسسس", "سپیده") == [2, 0, 0, 0, 0]


def test_wordle_full_flow_win():
    w = Wordle()
    g = w.new("bot:9", owner=1, word="ستاره")
    ok, _ = w.submit(g, 1, "سپیده")
    assert ok and not g.finished and len(g.state["guesses"]) == 1
    ok, msg = w.submit(g, 1, "ستاره")
    assert ok and g.finished and g.result == "win"


def test_wordle_lose_after_max_tries():
    w = Wordle()
    g = w.new("bot:10", owner=1, word="ستاره")
    for _ in range(Wordle.MAX_TRIES):
        w.submit(g, 1, "سپیده")
    assert g.finished and g.result == "loss"


def test_wordle_rejects_wrong_length():
    w = Wordle()
    g = w.new("bot:11", owner=1)
    ok, msg = w.submit(g, 1, "سلام")
    assert not ok and "۵" in msg


# ── حدس عدد ─────────────────────────────────────────────────────────────────
def test_guess_narrows_range():
    gn = GuessNumber()
    g = gn.new("bot:20", owner=1)
    g.state["target"] = 50
    gn.submit(g, 1, "30")
    assert g.state["lo"] == 31
    gn.submit(g, 1, "70")
    assert g.state["hi"] == 69
    ok, _ = gn.submit(g, 1, "50")
    assert ok and g.finished and g.result == "win"


def test_guess_out_of_range_rejected():
    gn = GuessNumber()
    g = gn.new("bot:21", owner=1)
    ok, msg = gn.submit(g, 1, "500")
    assert not ok and "بازه" in msg


def test_guess_loses_after_max():
    gn = GuessNumber()
    g = gn.new("bot:22", owner=1)
    g.state["target"] = 100
    for i in range(GuessNumber.MAX_TRIES):
        gn.submit(g, 1, str(i + 1))   # حدس‌های معتبر و در بازه
    assert g.finished and g.result == "loss"


# ── رجیستری ─────────────────────────────────────────────────────────────────
def test_registry_create_and_get():
    g = create("ttt", "bot:99", owner=5)
    assert get("ttt", "bot:99") is g
    assert set(GAMES) == {"ttt", "wordle", "guess", "dungeon", "mafia"}
