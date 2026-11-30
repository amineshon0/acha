# -*- coding: utf-8 -*-
"""آرشیو: خروجی JSON/HTML + «جستجوی معنایی سبک» (TF-IDF روی n-gram حرفی).

چرا n-gram حرفی؟ در فارسی ریشه‌ی کلمه تغییر می‌کند (قرارداد/قراردادی) و
غلط املایی رایج است؛ n-gram حرفی بدون هیچ مدلی، این‌ها را تحمل می‌کند.
"""
from __future__ import annotations

import html
import json
import math
import re
from collections import Counter
from dataclasses import dataclass
from typing import Any, Iterable

ZWNJ = "\u200c"


# ── نرمال‌سازی ──────────────────────────────────────────────────────────────
def normalize(text: str) -> str:
    t = (text.replace(ZWNJ, " ").replace("ي", "ی").replace("ك", "ک")
             .replace("آ", "ا").replace("أ", "ا").replace("إ", "ا"))
    t = re.sub(r"[\u064B-\u0652]", "", t)             # اعراب
    t = re.sub(r"[^\w\u0600-\u06FF]+", " ", t)
    return re.sub(r"\s+", " ", t).lower().strip()


def ngrams(text: str, sizes: tuple[int, ...] = (2, 3, 4)) -> Counter:
    t = normalize(text)
    out: Counter = Counter()
    for n in sizes:
        for i in range(len(t) - n + 1):
            gram = t[i:i + n]
            if " " in gram and len(gram) <= 2:
                continue
            out[gram] += 1
    return out


# ── جستجوی معنایی سبک ──────────────────────────────────────────────────────
@dataclass
class Doc:
    idx: int
    text: str
    meta: dict[str, Any]


def tfidf_vectors(docs: list[str]) -> list[dict[str, float]]:
    grams = [ngrams(d) for d in docs]
    df: Counter = Counter()
    for g in grams:
        for key in g:
            df[key] += 1
    n = max(1, len(docs))
    out: list[dict[str, float]] = []
    for g in grams:
        total = max(1, sum(g.values()))
        vec: dict[str, float] = {}
        for key, cnt in g.items():
            idf = math.log((1 + n) / (1 + df[key])) + 1
            vec[key] = (cnt / total) * idf
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        out.append({k: v / norm for k, v in vec.items()})
    return out


def cosine(a: dict[str, float], b: dict[str, float]) -> float:
    if len(a) > len(b):
        a, b = b, a
    return sum(v * b.get(k, 0.0) for k, v in a.items())


def search(query: str, docs: list[str], top_k: int = 5,
           min_score: float = 0.06) -> list[tuple[float, int]]:
    """برمی‌گرداند [(امتیاز, ایندکس)] مرتب از بیشترین."""
    if not query.strip() or not docs:
        return []
    vecs = tfidf_vectors(docs + [query])
    q = vecs[-1]
    scored = [(cosine(v, q), i) for i, v in enumerate(vecs[:-1])]
    scored = [s for s in scored if s[0] >= min_score]
    scored.sort(reverse=True)
    return scored[:top_k]


# ── خروجی‌ها ────────────────────────────────────────────────────────────────
def export_json(rows: Iterable[dict[str, Any]], pretty: bool = True) -> str:
    data = {"app": "matin", "type": "chat-archive", "count": 0, "messages": []}
    msgs = []
    for r in rows:
        msgs.append({"chat_id": r.get("chat_id"), "msg_id": r.get("msg_id"),
                     "sender": r.get("sender"), "text": r.get("text"),
                     "ts": r.get("ts")})
    data["count"] = len(msgs)
    data["messages"] = msgs
    return json.dumps(data, ensure_ascii=False, indent=2 if pretty else None)


def export_html(rows: Iterable[dict[str, Any]], title: str = "آرشیو فرانسوی") -> str:
    items = list(rows)
    cards = []
    for r in items:
        who = html.escape(str(r.get("sender") or "?"))
        txt = html.escape(str(r.get("text") or "")).replace("\n", "<br>")
        cards.append(f'<div class="m"><div class="h">{who}</div><div class="t">{txt}</div></div>')
    return f"""<!DOCTYPE html>
<html lang="fa" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>
 body{{background:#0b1020;color:#e6ebff;font-family:"Vazirmatn",Tahoma,sans-serif;
      margin:0;padding:24px}}
 h1{{font-size:20px;margin:0 0 6px}}
 .sub{{color:#8ea0cc;font-size:13px;margin-bottom:18px}}
 .m{{background:#131b33;border:1px solid #22304f;border-radius:12px;padding:12px 14px;
     margin-bottom:10px}}
 .h{{color:#7dd3fc;font-size:12px;margin-bottom:6px}}
 .t{{font-size:14px;line-height:1.9;word-wrap:break-word}}
</style></head><body>
<h1>{html.escape(title)}</h1>
<div class="sub">{len(items)} پیام · ساخته‌شده با ربات فرانسوی</div>
{"".join(cards) if cards else '<div class="sub">آرشیو خالی است.</div>'}
</body></html>"""


def stats(rows: list[dict[str, Any]]) -> dict[str, Any]:
    senders: Counter = Counter((r.get("sender") or "?") for r in rows)
    chats = len({r.get("chat_id") for r in rows})
    chars = sum(len(r.get("text") or "") for r in rows)
    return {"messages": len(rows), "chats": chats, "chars": chars,
            "top_senders": senders.most_common(5)}
