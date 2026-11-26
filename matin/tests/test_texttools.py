# -*- coding: utf-8 -*-
"""تست ابزارهای متنی: ایموجی، غلط‌گیری، سبک، آمار."""
from core import texttools
from core.texttools import (EMOJI_MAP, STYLE_LABELS, autocorrect, detect_lang,
                            emojify, normalize_fa, restyle, stats)


def test_emojify_adds_related_emoji():
    out = emojify("امشب باران می‌آید و دلم گرفته", density=1.0, mode="both")
    assert "🌧" in out
    assert "باران" in out


def test_emojify_inline_keeps_words():
    out = emojify("سلام", density=1.0, mode="inline")
    assert out.startswith("سلام")
    assert "👋" in out


def test_emojify_density_zero_changes_nothing():
    src = "سلام دوست من"
    assert emojify(src, density=0.0, mode="both") == src


def test_emojify_deterministic():
    src = "کتاب و موسیقی و قهوه"
    assert emojify(src, 0.5) == emojify(src, 0.5)


def test_emoji_map_reasonable_size():
    assert len(EMOJI_MAP) > 60


def test_normalize_arabic_chars():
    assert normalize_fa("سلام عليك") == "سلام علیک"
    assert normalize_fa("كتاب") == "کتاب"


def test_autocorrect_half_space():
    out, fixes = autocorrect("ميخوام برم خونه")
    assert "می\u200cخوام" in out
    assert fixes


def test_autocorrect_spacing_and_punct():
    out, _ = autocorrect("سلام  ,  خوبی ؟")
    assert "  " not in out
    assert " ؟" not in out
    assert "؟" in out


def test_autocorrect_collapses_bad_repeats():
    out, _ = autocorrect("سسسسلام")
    assert out == "سلام"


def test_autocorrect_idempotent():
    once, _ = autocorrect("ميخوام  برم خونه .")
    twice, _ = autocorrect(once)
    assert once == twice


def test_restyle_styles_differ():
    src = "اینو ببین خیلی باحاله"
    outs = {s: restyle(src, s) for s in STYLE_LABELS}
    assert len(set(outs.values())) >= 5
    assert "با احترام" in outs["formal"]


def test_stats():
    s = stats("سلام دوست من. خوبی؟ 😄")
    assert s["words"] == 5
    assert s["emoji"] == 1
    assert s["sentences"] == 3


def test_detect_lang():
    assert detect_lang("سلام خوبی") == "fa"
    assert detect_lang("hello world") == "en"


# ── خلاصه‌سازی استخراجی (آفلاین) ───────────────────────────────────────────
CHAT = ("سلام بچه‌ها. جلسه فردا ساعت ۱۰ صبح برگزار می‌شود.\n"
        "قرارداد شرکت با تامین‌کننده جدید باید تا آخر هفته امضا شود.\n"
        "هوا امروز خیلی خوب بود و رفتم پارک.\n"
        "بودجه پروژه مارکتینگ را بازبینی کنیم چون هزینه‌ها بالا رفته است.\n"
        "علی گفت که فایل گزارش را می‌فرستد.")


def test_split_sentences_count():
    sents = texttools.split_sentences(CHAT)
    assert len(sents) == 6          # «سلام بچه‌ها.» هم یک جمله است
    assert sents[0].startswith("سلام")


def test_summarize_picks_relevant_sentences():
    out = texttools.summarize(CHAT, 2)
    assert out
    assert len(texttools.split_sentences(out)) <= 2
    # جمله‌های پرکلیدواژه (قرارداد/بودجه) باید بیشتر از «هوا/پارک» شانس داشته باشند
    assert "قرارداد" in out or "بودجه" in out
    assert "پارک" not in out


def test_summarize_short_text_unchanged():
    text = "سلام. خوبی؟"
    assert texttools.summarize(text, 3) == "سلام. خوبی؟" or "سلام" in texttools.summarize(text, 3)


def test_summarize_empty():
    assert texttools.summarize("", 3) == ""
    assert texttools.summarize_chat([], 3) == ""


def test_keywords_exclude_stopwords():
    kw = texttools.keywords(CHAT, 6)
    assert kw and "و" not in kw and "باید" not in kw
    assert any(w in kw for w in ("قرارداد", "بودجه", "جلسه", "پروژه"))


def test_summarize_chat_joins_messages():
    msgs = ["جلسه ساعت ۱۰ است.", "قرارداد فردا امضا می‌شود.", "ناهار چی بخوریم؟"]
    out = texttools.summarize_chat(msgs, 2)
    assert out and len(texttools.split_sentences(out)) <= 2
