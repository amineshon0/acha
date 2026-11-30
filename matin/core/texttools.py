# -*- coding: utf-8 -*-
"""ابزارهای متنی فرانسوی: ایموجی‌گذاری، غلط‌گیری، بازنویسی سبک، ترجمه، آمار.

همه توابع «خالص» هستند (بدون شبکه) تا تست‌پذیر باشند.
ترجمه و بازنویسی هوشمند در core/llm.py به سرویس بیرونی وصل می‌شوند.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable

ZWNJ = "\u200c"

# ── ۱) ایموجی‌گذاری ───────────────────────────────────────────────────────────
EMOJI_MAP: dict[str, str] = {
    "عشق": "❤️", "قلب": "💗", "دوستت": "❤️", "دوست": "🤝", "دوستی": "🤝",
    "خنده": "😂", "میخندم": "😄", "گریه": "😭", "غمگین": "😔", "ناراحت": "☹️",
    "خوشحال": "😊", "شاد": "😄", "هیجان": "🤩", "تعجب": "😲", "ترسیده": "😨",
    "خسته": "😴", "خواب": "😴", "بیدار": "👀", "گرسنه": "🤤", "سیر": "😌",
    "بارون": "🌧️", "باران": "🌧️", "برف": "❄️", "آفتاب": "☀️", "خورشید": "☀️",
    "ابر": "☁️", "رعد": "⛈️", "هوا": "🌤️", "سرما": "🥶", "گرما": "🥵",
    "ماه": "🌙", "شب": "🌙", "ستاره": "⭐", "آسمان": "🌌", "صبح": "🌅",
    "غروب": "🌇", "رنگینکمان": "🌈", "آتش": "🔥", "دریا": "🌊", "کوه": "⛰️",
    "درخت": "🌳", "گل": "🌸", "گربه": "🐱", "سگ": "🐶", "پرنده": "🐦",
    "ماهی": "🐟", "اسب": "🐴", "شیر": "🦁", "خرس": "🐻", "پروانه": "🦋",
    "قهوه": "☕", "چای": "🍵", "آب": "💧", "شیرینی": "🍰", "کیک": "🎂",
    "پیتزا": "🍕", "سیب": "🍎", "موز": "🍌", "هندونه": "🍉", "نوشابه": "🥤",
    "کتاب": "📚", "درس": "📖", "امتحان": "📝", "مدرسه": "🏫", "دانشگاه": "🎓",
    "موسیقی": "🎵", "آهنگ": "🎶", "گیتار": "🎸", "رقص": "💃", "سینما": "🎬",
    "فیلم": "🎬", "عکس": "📸", "بازی": "🎮", "فوتبال": "⚽", "بسکتبال": "🏀",
    "قهرمان": "🏆", "برنده": "🥇", "جایزه": "🎁", "هدیه": "🎁", "تولد": "🎂",
    "تبریک": "🎉", "جشن": "🎊", "سفر": "✈️", "پرواز": "🛫", "ماشین": "🚗",
    "قطار": "🚆", "دوچرخه": "🚲", "خانه": "🏠", "کار": "💼", "پول": "💰",
    "خرید": "🛒", "تلفن": "📱", "لپتاپ": "💻", "ساعت": "⏰", "زمان": "⌛",
    "سلام": "👋", "خداحافظ": "👋", "ممنون": "🙏", "مرسی": "🙏", "تشکر": "🙏",
    "ببخشید": "🙇", "متاسفم": "😞", "موفق": "🍀", "شانس": "🍀", "امید": "✨",
    "آرامش": "🕊️", "دعا": "🤲", "قدرت": "💪", "فکر": "🤔", "ایده": "💡",
    "سوال": "❓", "جواب": "✅", "درست": "☑️", "غلط": "❌", "خطر": "⚠️",
    "مهم": "‼️", "فوری": "🚨", "تمام": "🏁", "شروع": "🚀", "سریع": "⚡",
}

WORD_SPLIT = re.compile(r"([^\w\u200c\u0600-\u06FF]+)", re.UNICODE)


def _clean(word: str) -> str:
    return re.sub(r"[^\u0600-\u06FF\w\u200c]", "", word).replace(ZWNJ, "")


def _norm(word: str) -> str:
    return (_clean(word).replace("ي", "ی").replace("ك", "ک")
            .replace("آ", "ا").replace("أ", "ا").replace("إ", "ا"))


def emojify(text: str, density: float = 0.35, mode: str = "both") -> str:
    """متن را با ایموجی‌های مرتبط تزئین می‌کند.

    mode:
      "inline" → کلمه‌ی کلیدی را با «کلمه + ایموجی» جایگزین می‌کند
      "end"    → آخر هر جمله حداکثر یک ایموجی از کلمات همان جمله
      "both"   → هر دو
    density: 0..1 — احتمال اینکه یک کلمه‌ی کلیدی ایموجی بگیرد
    """
    density = max(0.0, min(1.0, float(density)))
    if not text.strip():
        return text

    # حالت end: برای هر جمله، اولین کلیدواژه را پیدا کن
    def decorate_sentence(sentence: str) -> str:
        if mode not in ("end", "both"):
            return sentence
        used = {e for w in WORD_SPLIT.split(sentence)
                if (k := _norm(w)) in EMOJI_MAP for e in [EMOJI_MAP[k]]}
        for token in WORD_SPLIT.split(sentence):
            key = _norm(token)
            if key in EMOJI_MAP and EMOJI_MAP[key] not in used \
                    and _hash_gate(token, density):
                return sentence.rstrip() + " " + EMOJI_MAP[key]
        return sentence

    parts = re.split(r"([.!?؟\n]+)", text)
    out: list[str] = []
    for i, part in enumerate(parts):
        if i % 2 == 1:                       # جداکننده جمله
            out.append(part)
            continue
        if mode in ("inline", "both"):
            tokens = WORD_SPLIT.split(part)
            for j in range(0, len(tokens), 2):
                key = _norm(tokens[j])
                if key in EMOJI_MAP and _hash_gate(tokens[j], density):
                    tokens[j] = f"{tokens[j]} {EMOJI_MAP[key]}"
            part = "".join(tokens)
        out.append(decorate_sentence(part))
    return re.sub(r"[ \t]{2,}", " ", "".join(out)).strip()


def _hash_gate(word: str, density: float) -> bool:
    """تصادفیِ پایدار: یک کلمه در یک متن همیشه همان تصمیم را می‌گیرد."""
    if density >= 1:
        return True
    if density <= 0:
        return False
    h = sum(ord(c) for c in word) % 1000 / 1000
    return h < density


# ── ۲) غلط‌گیری و تصحیح ──────────────────────────────────────────────────────
TYPOS: dict[str, str] = {
    "میشه": f"می{ZWNJ}شه", "نمیشه": f"نمی{ZWNJ}شه", "میکنم": f"می{ZWNJ}کنم",
    "نمیکنم": f"نمی{ZWNJ}کنم", "میتونم": f"می{ZWNJ}تونم", "نمیتونم": f"نمی{ZWNJ}تونم",
    "میزنم": f"می{ZWNJ}زنم", "میگم": f"می{ZWNJ}گم", "میرم": f"می{ZWNJ}رم",
    "میام": f"می{ZWNJ}یام", "میخوام": f"می{ZWNJ}خوام", "نمیخوام": f"نمی{ZWNJ}خوام",
    "خيلي": "خیلی", "چيه": "چیه", "هاي": "های",
    "خونه": "خانه", "بچه ها": f"بچه{ZWNJ}ها", "کتاب ها": f"کتاب{ZWNJ}ها",
    "دوست ها": f"دوست{ZWNJ}ها", "روزها": f"روز{ZWNJ}ها", "شبها": f"شب{ZWNJ}ها",
    "اینو": "این را", "اونو": "آن را", "اینجوری": "این‌جوری", "اونجوری": "آن‌جوری",
    "نمیدونم": f"نمی{ZWNJ}دانم",
    "میدونم": f"می{ZWNJ}دانم", "اینطور": "این‌طور", "اونطور": "آن‌طور",
    "واسه": "برای", "واسه‌ی": "برای",
    "اکه": "اگر", "اگه": "اگر", "چقد": "چقدر", "چه قدر": "چقدر",
    "باهات": "با تو", "بهم": "به من", "بهت": "به تو",
}

HALF_SPACE_PREFIX = re.compile(r"(?<![\u0600-\u06FF])?(^|\s)(ن?می)\s+([\u0600-\u06FF]{2,})")
SPACES = re.compile(r"[ \t]{2,}")
SPACE_PUNCT = re.compile(r"\s+([،؛:!?؟\.\,;])")
PUNCT_SPACE = re.compile(r"([،؛:!?؟])(?=[^\s\d])")
ASCII_PUNCT = re.compile(r"([,:;])(?=[^\s\d])")
ARABIC_YEH = re.compile(r"[يى]")
ARABIC_KAF = re.compile(r"ك")
DOUBLE_Q = re.compile(r"\?+")


@dataclass
class Fix:
    before: str
    after: str
    kind: str

    def __str__(self) -> str:
        return f"{self.before} → {self.after}"


def normalize_fa(text: str) -> str:
    """حروف عربی → فارسی، اعداد عربی → فارسی، فاصله‌های اضافی."""
    t = ARABIC_YEH.sub("ی", text)
    t = ARABIC_KAF.sub("ک", t)
    t = t.replace("ة", "ه").replace("ۀ", "ه")
    t = t.replace("٤", "۴").replace("٥", "۵").replace("٦", "۶")
    t = SPACES.sub(" ", t)
    return t


def autocorrect(text: str) -> tuple[str, list[Fix]]:
    """غلط‌گیری ترکیبی: نرمال‌سازی + دیکشنری + قواعد نیم‌فاصله و نقطه‌گذاری.

    این یک مصحح قاعده‌محور است (بدون مدل). با کلید LLM در core/llm.py
    می‌توان نسخه‌ی هوشمندتر گرفت.
    """
    fixes: list[Fix] = []
    t = text

    # ۱) نرمال‌سازی حروف
    t2 = normalize_fa(t)
    if t2 != t:
        fixes.append(Fix("حروف عربی/فاصله", "فارسی/مرتب", "نرمال‌سازی"))
        t = t2

    # ۲) نیم‌فاصله‌ی «می/نمی»
    def _mi(m: re.Match[str]) -> str:
        prefix, word = m.group(2), m.group(3)
        fixed = f"{prefix}{ZWNJ}{word}"
        fixes.append(Fix(m.group(0).strip(), fixed, "نیم‌فاصله"))
        return m.group(1) + fixed

    t = HALF_SPACE_PREFIX.sub(_mi, t)

    # ۳) دیکشنری غلط‌های رایج
    for wrong, right in TYPOS.items():
        pattern = re.compile(r"(?<![\u0600-\u06FF])" + re.escape(wrong) + r"(?![\u0600-\u06FF])")
        if pattern.search(t):
            t = pattern.sub(right, t)
            fixes.append(Fix(wrong, right, "دیکشنری"))

    # ۴) فاصله و نقطه‌گذاری
    if SPACE_PUNCT.search(t):
        t = SPACE_PUNCT.sub(r"\1", t)
        fixes.append(Fix("فاصله قبل از علامت", "-", "نقطه‌گذاری"))
    t = PUNCT_SPACE.sub(r"\1 ", t)
    t = ASCII_PUNCT.sub(r"\1 ", t)
    t = DOUBLE_Q.sub("؟", t)
    t = SPACES.sub(" ", t).strip()

    # ۵) حذف تکرار بی‌معنی حروف (سسسلام → سلام)
    dedup = re.sub(r"([\u0600-\u06FF])\1{2,}", r"\1", t)
    if dedup != t:
        fixes.append(Fix("حروف تکراری", "حذف", "تکرار"))
        t = dedup

    fixes = [f for f in fixes if f.before.strip() != f.after.strip()]
    if SPACE_PUNCT.pattern and "فاصله قبل از علامت" not in [f.before for f in fixes]:
        pass
    return t, [Fix(f.before, f.after, f.kind) for f in fixes
               if not (f.before == "فاصله قبل از علامت")]


# ── ۳) بازنویسی سبک ─────────────────────────────────────────────────────────
STYLES: dict[str, tuple[str, dict[str, str]]] = {
    "formal": ("رسمی", {"میشه": "می‌شود", "نمیشه": "نمی‌شود", "تو ": "شما ",
                        "داداش": "همکار گرامی", "باحال": "قابل توجه", "چطوری": "حال شما چطور است",
                        "آره": "بله", "نه ": "خیر ", "مرسی": "با سپاس"}),
    "casual": ("خودمانی", {"می‌شود": "میشه", "نمی‌شود": "نمیشه", "شما": "تو",
                           "خواهم": "خوام", "است": "هست", "بله": "آره"}),
    "poetic": ("شاعرانه", {}),
    "news": ("خبری", {}),
    "meme": ("طنز", {}),
    "child": ("بچگانه", {}),
}

WRAPPERS: dict[str, tuple[str, str]] = {
    "poetic": ("🌙 ", "\n\n— از دفتر دل، با مهرِ فرانسوی"),
    "news": ("📰 خبرگزاری فرانسوی | ", "\n\n(پایان خبر)"),
    "meme": ("😂 ", " 😂😂 خب که چی"),
    "child": ("مامانی می‌گه: ", " 🍼"),
    "formal": ("", "\n\nبا احترام، فرانسوی"),
    "casual": ("", " 😎"),
}


def restyle(text: str, style: str = "formal") -> str:
    """بازنویسی قاعده‌محور متن به سبک دلخواه (فوری و آفلاین)."""
    if style not in STYLES:
        style = "formal"
    _label, repl = STYLES[style]
    t = text
    for a, b in repl.items():
        t = t.replace(a, b)
    pre, post = WRAPPERS.get(style, ("", ""))
    if style == "poetic":
        words = t.split()
        mid = max(1, len(words) // 2)
        line1 = " ".join(words[:mid])
        line2 = " ".join(words[mid:]) or "…"
        return f"{pre}{line1}\n{line2}{post}"
    return f"{pre}{t}{post}"


STYLE_LABELS = {k: v[0] for k, v in STYLES.items()}


# ── ۴) ترجمه ────────────────────────────────────────────────────────────────
# ترجمه واقعی نیاز به سرویس دارد (LibreTranslate / Google / LLM).
# اینجا فقط تشخیص زبان و آماده‌سازی متن انجام می‌شود؛ فراخوانی در core/llm.py است.
def detect_lang(text: str) -> str:
    fa = len(re.findall(r"[\u0600-\u06FF]", text))
    en = len(re.findall(r"[A-Za-z]", text))
    return "fa" if fa >= en else "en"


LANGS = {"fa": "فارسی", "en": "انگلیسی", "ar": "عربی", "tr": "ترکی", "de": "آلمانی",
         "fr": "فرانسوی", "ru": "روسی", "es": "اسپانیایی", "zh": "چینی"}


# ── ۵) آمار متن ─────────────────────────────────────────────────────────────
def stats(text: str) -> dict[str, int]:
    words = [w for w in re.split(r"\s+", text.strip()) if w]
    sentences = [s for s in re.split(r"[.!?؟\n]+", text) if s.strip()]
    return {
        "chars": len(text),
        "no_space": len(re.sub(r"\s", "", text)),
        "words": len(words),
        "sentences": len(sentences),
        "lines": len(text.splitlines()),
        "emoji": len(re.findall(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", text)),
    }


# ── خلاصه‌سازی استخراجی (آفلاین، بدون هیچ سرویسی) ─────────────────────────
STOPWORDS = {
    "و", "در", "به", "از", "که", "این", "را", "با", "است", "برای", "آن", "یک",
    "می", "هم", "تا", "بر", "اما", "یا", "شده", "شد", "باشد", "بود", "کرد",
    "کردم", "کن", "کنم", "شود", "های", "ها", "ای", "او", "ما", "شما", "آنها",
    "من", "تو", "نه", "بله", "خوب", "بسیار", "خیلی", "اگر", "چون", "پس", "دیگر",
    "روی", "زیر", "بین", "قبل", "بعد", "هر", "چه", "چی", "کجا", "کی", "طور",
    "باید", "گفت", "گفتم", "بگو", "داد", "دارد", "دارم", "کنید", "کنیم", "شدند",
    "the", "a", "an", "and", "or", "of", "to", "in", "is", "it", "for", "on",
    "that", "this", "with", "as", "at", "be", "by", "i", "you", "we", "they",
}
_SENT_SPLIT = re.compile(r"(?<=[.!?؟…؛\n])\s+")


def split_sentences(text: str) -> list[str]:
    raw = re.sub(r"\s+", " ", (text or "").replace("\u200c", " ")).strip()
    if not raw:
        return []
    parts = [p.strip() for p in _SENT_SPLIT.split(raw) if p.strip()]
    return [p for p in parts if len(p) > 1]


def _words(text: str) -> list[str]:
    return [w for w in re.findall(r"[\w\u0600-\u06FF]+", normalize_fa(text).lower())
            if w not in STOPWORDS and len(w) > 1]


def keywords(text: str, n: int = 6) -> list[str]:
    from collections import Counter
    return [w for w, _c in Counter(_words(text)).most_common(n)]


def summarize(text: str, max_sentences: int = 3) -> str:
    """خلاصه‌ی استخراجی: جمله‌هایی که کلمات کلیدی بیشتری دارند، به ترتیب اصلی.

    به شبکه/کلید نیاز ندارد؛ برای گفتگو و پیام‌های فارسی خوب کار می‌کند.
    """
    sents = split_sentences(text)
    if len(sents) <= max_sentences:
        return " ".join(sents)
    from collections import Counter
    freq = Counter(_words(text))
    if not freq:
        return " ".join(sents[:max_sentences])
    top = max(freq.values())

    def score(s: str) -> float:
        ws = _words(s)
        if not ws:
            return 0.0
        base = sum(freq[w] / top for w in ws) / (len(ws) ** 0.5)
        if re.search(r"[.!?؟…]$", s):
            base += 0.05                      # جمله‌ی کامل کمی بهتر
        if len(ws) > 40:
            base -= 0.15                      # جمله‌ی خیلی بلند جریمه
        return base

    ranked = sorted(range(len(sents)), key=lambda i: score(sents[i]), reverse=True)
    picked = sorted(ranked[:max_sentences])
    return " ".join(sents[i] for i in picked)


def summarize_chat(messages: list[str], max_sentences: int = 4) -> str:
    """خلاصه‌ی یک گفتگو: پیام‌ها را به هم می‌چسباند و خلاصه می‌کند."""
    joined = "\n".join(m for m in messages if m)
    return summarize(joined, max_sentences)
