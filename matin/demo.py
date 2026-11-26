# -*- coding: utf-8 -*-
"""دموی آفلاین متین — بدون نیاز به توکن تلگرام نشان می‌دهد همه‌چیز درست کار می‌کند.

اجرا:  python demo.py
"""
from __future__ import annotations

import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core import games, media, texttools          # noqa: E402
from core.db import db, init_db                   # noqa: E402
from core.gimmicks import GimmickEngine, Trace    # noqa: E402
from core import settings as S                    # noqa: E402

LINE = "─" * 62


# ── کلاینت جعلی ─────────────────────────────────────────────────────────────
class Msg:
    def __init__(self, text: str):
        self.text, self.id = text, 1

    async def edit(self, text: str):
        self.text = text
        print(f"      ⤶ ویرایش: «{text}»")
        return self


class FakeClient:
    def __init__(self):
        self.msgs = []

    async def send_message(self, chat, text, **kw):
        m = Msg(text)
        self.msgs.append(m)
        print(f"      ✉️  پیام: «{text}»")
        return m

    async def __call__(self, req):
        return True


# ── ۱) تایپینگ آرام ─────────────────────────────────────────────────────────
async def demo_typing():
    print(LINE)
    print("۱) تایپینگ حرف‌به‌حرف (آرام، بدون اسپم)")
    print(LINE)
    client = FakeClient()
    trace = Trace()
    eng = GimmickEngine(client, 1, {"typing.cps": 10, "typing.interval_ms": 800,
                                    "typing.jitter": 0.0, "typing.cursor": "▌"},
                        trace=trace)
    text = "سلام! این متن آرام‌آرام نوشته می‌شود ✍️"
    print(f"   متن هدف ({len(text)} کاراکتر): «{text}»")
    print(f"   تنظیم: ۱۰ حرف/ثانیه · هر ادیت ۰.۸s → هر گام ۸ کاراکتر\n")
    await (await eng.typewriter(1, text)).task
    print(f"\n   ✅ نتیجه: {client.msgs[0].text}")
    print(f"   ⏱ زمان کل: {trace.events[-1][0] if trace.events else 0}s "
          f"(هدف ≈ {len(text)/10:.1f}s)")


# ── ۲) کلمه‌به‌کلمه ──────────────────────────────────────────────────────────
async def demo_words():
    print("\n" + LINE)
    print("۲) کلمه‌به‌کلمه با مکث ۶۰۰ms")
    print(LINE)
    client = FakeClient()
    trace = Trace()
    eng = GimmickEngine(client, 1, {"words.delay_ms": 600, "words.typing": False},
                        trace=trace)
    await (await eng.word_by_word(1, "هر کلمه یک پیام جدا")).task
    ts = [t for t, k, _ in trace.events if k == "word"]
    print(f"   ✅ {len(client.msgs)} پیام · فاصله‌ها: "
          f"{[round(b-a, 2) for a, b in zip(ts, ts[1:])]} ثانیه")


# ── ۳) بازی دوز با هوش مصنوعی ───────────────────────────────────────────────
async def demo_ttt():
    print("\n" + LINE)
    print("۳) دوز با ربات (سختی: سخت — شکست‌ناپذیر)")
    print(LINE)
    ttt = games.GAMES["ttt"]
    g = ttt.new("demo", 1, vs_ai=True, difficulty="hard")

    def draw():
        b = g.state["board"]
        for r in range(3):
            print("      " + " ".join(games.SYM[b[r * 3 + c]] for c in range(3)))
        print()

    draw()
    for cell in (4, 0, 8, 2, 6):        # بازیکن تلاش می‌کند ببرد
        if g.finished:
            break
        ok, msg = ttt.move(g, 1, f"ttt:{cell}")
        print(f"   👤 بازیکن: خانه {cell} → {msg or 'انجام شد'}")
        draw()
    print(f"   🏁 نتیجه: {g.result or 'در جریان'} | پایان: {g.finished}")


# ── ۴) وردل ─────────────────────────────────────────────────────────────────
async def demo_wordle():
    print(LINE)
    print("۴) وردل فارسی")
    print(LINE)
    w = games.GAMES["wordle"]
    g = w.new("demo", 1, word="ستاره")
    for guess in ("سپیده", "ستایش", "ستاره"):
        ok, msg = w.submit(g, 1, guess)
        sc = games.score_guess(guess, "ستاره")
        row = "".join(games.GREEN if s == 2 else games.YELLOW if s == 1 else games.GRAY
                      for s in sc)
        print(f"   «{guess}» → {row}  {'✅' if g.finished else ''}")
        if g.finished:
            print(f"   🏁 {msg}")
            break


# ── ۵) حدس عدد ──────────────────────────────────────────────────────────────
async def demo_guess():
    print("\n" + LINE)
    print("۵) حدس عدد (جستجوی دودویی خودکار)")
    print(LINE)
    gn = games.GAMES["guess"]
    g = gn.new("demo", 1, lo=1, hi=100)
    g.state["target"] = 73
    for n in (50, 75, 62, 68, 71, 72, 73):
        ok, msg = gn.submit(g, 1, str(n))
        print(f"   حدس {n}: {msg}")
        if g.finished:
            break


# ── ۶) ابزارهای متن ─────────────────────────────────────────────────────────
async def demo_text():
    print("\n" + LINE)
    print("۶) ابزارهای متن")
    print(LINE)
    src = "سلام  ,  ميخوام بدونم چطوري ميتونم يه كتاب خوب پيدا كنم ؟"
    print(f"   ورودی: {src}")
    fixed, fixes = texttools.autocorrect(src)
    print(f"   تصحیح: {fixed}")
    for f in fixes[:5]:
        print(f"      • {f}")
    print(f"   ایموجی: {texttools.emojify(fixed, 1.0, 'both')}")
    for style in ("formal", "poetic", "meme"):
        print(f"   سبک {style}: {texttools.restyle('امشب حال و هوای عجیبی دارم', style)}")
    print(f"   آمار: {texttools.stats(src)}")


# ── ۷) پروفایل با ساعت + دیتابیس ────────────────────────────────────────────
async def demo_profile_db():
    print("\n" + LINE)
    print("۷) پروفایل با ساعت زنده + دیتابیس + تنظیمات")
    print(LINE)
    png = media.clock_pfp(None)
    open("demo_pfp.png", "wb").write(png)
    print(f"   🖼 demo_pfp.png ساخته شد ({len(png)//1024}KB) — فونت: "
          f"{media.font_path() or 'پیش‌فرض'} | شکل‌دهی فارسی: {media._RTL}")

    await init_db("demo.db")
    await db.upsert_user(555, "matin_tester")
    await S.set_value(555, "typing.cps", 99)          # باید به ۴۰ کلمپ شود
    await S.set_value(555, "words.delay_ms", 2400)
    s = await S.load(555)
    print(f"   ⚙️ cps (کلمپ‌شده از ۹۹): {s['typing.cps']} | delay: {s['words.delay_ms']}")
    await db.save_msg(555, -100123, 1, "ali", "قرارداد فردا امضا می‌شود")
    await db.save_msg(555, -100123, 2, "sara", "فاکتور را فرستادم")
    rows = await db.search(555, "قرارداد")
    print(f"   🔎 جستجو «قرارداد» → {len(rows)} نتیجه: {rows[0]['text'] if rows else '-'}")
    await db.record_score(555, "ttt", "win")
    print(f"   📊 امتیاز: {await db.my_scores(555)}")
    await db.close()
    os.remove("demo.db") if os.path.exists("demo.db") else None


# ── ۸) مدیریت گروه ─────────────────────────────────────────────────────────
async def demo_group():
    print("\n" + LINE)
    print("۸) تصمیم‌های مدیریت گروه (بدون تلگرام)")
    print(LINE)
    from core.grouptools import MsgMeta, RateTracker, cfg_with_defaults, check
    cfg = cfg_with_defaults({"antilink": True, "locks": ["sticker"],
                             "antiflood": 3, "warn_limit": 3, "warn_action": "mute"})
    cases = [
        ("پیام سالم", MsgMeta(text="سلام")),
        ("لینک", MsgMeta(text="t.me/spam", has_link=True)),
        ("استیکر", MsgMeta(kind="sticker")),
        ("ربات", MsgMeta(is_bot=True)),
        ("ادمین", MsgMeta(text="t.me/x", has_link=True, is_admin=True)),
    ]
    rt = RateTracker()
    for i, (label, meta) in enumerate(cases):
        meta.sender_id = 100 + i          # هر کس جدا، تا antiflood قاطی نشود
        rt.hit(1, meta.sender_id)
        acts = check(cfg, meta, rt, 1)
        print(f"   {label:12s} → " + ", ".join(a.kind for a in acts))


# ── ۹) قابلیت‌های تازه تلگرام ───────────────────────────────────────────────
async def demo_extras():
    print("\n" + LINE)
    print("۹) افکت، اسپویلر، ماشین‌حساب، QR، PDF")
    print(LINE)
    from core import extras
    print(f"   افکت 🎉 → effect_id {extras.effect_id('🎉')}")
    print(f"   اسپویلر: {extras.spoiler('این راز است')}")
    for e in ("(2+3)*4^2", "sqrt(16)+۱۰", "2^10"):
        print(f"   {e} = {extras.fmt_num(extras.calc(e))}")
    print(f"   QR: {len(extras.qr_png('https://t.me/matin'))} بایت PNG")
    from pypdf import PdfWriter
    import io
    w = PdfWriter(); w.add_blank_page(width=100, height=100)
    b = io.BytesIO(); w.write(b)
    print(f"   PDF: {extras.pdf_info(extras.pdf_merge([b.getvalue(), b.getvalue()]))}")
    caps = extras.capabilities()
    print("   امکانات:", " · ".join(f"{k}={'✅' if v else '❌'}" for k, v in caps.items()))


# ── ۱۰) پروفایل شمسی + چرخش ────────────────────────────────────────────────
async def demo_profile():
    print("\n" + LINE)
    print("۱۰) پروفایل پویا (تاریخ شمسی + چرخش خودکار)")
    print(LINE)
    from datetime import datetime
    from core import profile
    now = datetime(2026, 11, 22, 17, 5)
    print("   بیو:", profile.render_bio("🕒 {time} | {weekday} | {month} | {date}", now))
    print("   نام:", profile.render_name("{name} | {hh}", now, "متین"))

    class FakeClient:
        def __init__(self): self.calls = []
        async def __call__(self, req): self.calls.append(req); return True
        async def get_me(self):
            from types import SimpleNamespace
            return SimpleNamespace(id=1, first_name="متین", last_name="", username="m")
        async def download_profile_photo(self, t, file=None): return b"\x89PNG"
        async def upload_file(self, f): return "up"

    st = profile.RotateState()
    done = await profile.rotate_once(FakeClient(),
                                    {"profile.bio": "🕒 {time}", "profile.name": "{name}",
                                     "profile.clock": True, "profile.rotate_min": 60},
                                    1, st, now)
    print("   چرخش انجام‌شده:", done or "چیزی لازم نبود")
    done2 = await profile.rotate_once(FakeClient(),
                                     {"profile.bio": "🕒 {time}", "profile.name": "{name}",
                                      "profile.clock": False},
                                     1, st, now)
    print("   همان دقیقه دوباره:", done2 or "تکرار نشد ✅")


# ── ۱۱) دانجن ───────────────────────────────────────────────────────────────
async def demo_dungeon():
    print("\n" + LINE)
    print("۱۱) دانجن‌کرالر")
    print(LINE)
    g = games.create("dungeon", "demo:d", 1)
    print(f"   شروع: HP {g.state['hp']} · عمق {g.state['depth']}")
    for cmd in ("dungeon:next", "dungeon:attack", "dungeon:attack", "dungeon:attack"):
        ok, msg = games.handle("dungeon", g, 1, cmd)
        print(f"   {cmd.split(':')[1]:7s} → {msg}")
    print(f"   وضعیت: HP {g.state['hp']} · طلا {g.state['gold']} · کشته {g.state['kills']}")


# ── ۱۲) مافیا ───────────────────────────────────────────────────────────────
async def demo_mafia():
    print("\n" + LINE)
    print("۱۲) مافیا — نقش‌دهی خصوصی، شب، روز، پایان")
    print(LINE)
    from core.games import mafia as M
    eng = M.Mafia()
    g = games.create("mafia", "demo:m", 1)
    names = ["علی", "سارا", "رضا", "مینا", "بابک"]
    for i, n in enumerate(names, start=1):
        eng.join(g, i, n)
    ok, msg, events = eng.start(g, 1)
    print(f"   شروع: {msg}")
    print("   نقش‌ها: " + "، ".join(f"{n}={M.ROLE_FA[g.state['roles'][i]]}"
                                    for i, n in enumerate(names, start=1)))
    priv = [e for e in events if e.uid]
    print(f"   پیام خصوصی نقش‌ها: {len(priv)} (عمومی: {len(events) - len(priv)})")

    mafia = next(u for u, r in g.state["roles"].items() if r == M.MAFIA)
    doctor = next(u for u, r in g.state["roles"].items() if r == M.DOCTOR)
    detect = next((u for u, r in g.state["roles"].items() if r == M.DETECTIVE), None)
    victim = next(u for u in g.state["order"] if u not in (mafia, doctor))
    eng.night_action(g, mafia, victim)
    eng.night_action(g, doctor, doctor)               # دکتر خودش را نجات می‌دهد
    if detect:
        eng.night_action(g, detect, mafia)
    text, evs = eng.resolve_night(g)
    print("   " + text.splitlines()[0])
    print(f"   گزارش خصوصی کارآگاه: {evs[0].text if evs else '—'}")

    for uid in eng._alive(g):
        if uid != mafia:
            eng.vote(g, uid, mafia)
    text, finished = eng.resolve_vote(g)
    print("   " + text.splitlines()[0])
    print(f"   پایان بازی: {'بله' if finished else 'نه'}"
          f" · برنده: {M.TEAM_FA.get(g.state['winner'] or '', '—')}")


# ── ۱۳) کپچا و بن فدرالی ────────────────────────────────────────────────────
async def demo_moderation():
    print("\n" + LINE)
    print("۱۳) کپچای ورودی و بن فدرالی")
    print(LINE)
    import tempfile

    from core.moderation import (CaptchaManager, fed_ban, fed_check, fed_list,
                                 fed_summary, fed_unban)
    mgr = CaptchaManager()
    cap = mgr.new(-100, 77, kind="math", ttl=90)
    print("   " + mgr.prompt(cap, "نووارد").replace("\n", " · "))
    print("   گزینه‌ها: " + " | ".join(t for t, _p in cap.options))
    print(f"   پاسخ اشتباه → {mgr.check(-100, 77, 'cap:0')[0]}")
    print(f"   پاسخ درست   → {mgr.check(-100, 77, f'cap:{cap.answer}')[0]}")
    cap2 = mgr.new(-100, 78, kind="emoji", ttl=1)
    cap2.created -= 100
    print(f"   منقضی‌شده‌ها (اخراج می‌شوند): {len(mgr.expired_now())} نفر")

    await init_db(os.path.join(tempfile.mkdtemp(), "fed.db"))
    await fed_ban(1, 500, "تبلیغ")
    await fed_ban(1, 501, "اسپم")
    print(f"   بن فدرالی ۵۰۰: {await fed_check(1, 500)}")
    print("   " + fed_summary(await fed_list(1)).replace("\n", " · "))
    await fed_unban(1, 500)
    print(f"   بعد از آزادسازی ۵۰۰: {await fed_check(1, 500)}")
    await db.close()


# ── ۱۴) جستجوی معنایی و آرشیو ──────────────────────────────────────────────
async def demo_backup():
    print("\n" + LINE)
    print("۱۴) جستجوی معنایی (با غلط املایی) و خروجی HTML آفلاین")
    print(LINE)
    from core import backup
    docs = ["قرارداد کاری فردا امضا می‌شود", "هوا امروز بارانی است",
            "مقاله‌ای درباره هوش مصنوعی و مدل زبانی", "قرارداد اجاره خانه"]
    for q in ("قرارداد", "قراداد", "مدل زبانی", "اتومبیل"):
        hits = backup.search(q, docs, top_k=2)
        out = " · ".join(f"{round(s * 100)}٪ «{docs[i][:24]}…»" for s, i in hits) or "چیزی نبود"
        print(f"   «{q}» → {out}")
    rows = [{"chat_id": 1, "msg_id": i, "sender": "متین", "text": d, "ts": i}
            for i, d in enumerate(docs, 1)]
    page = backup.export_html(rows, "آرشیو متین")
    print(f"   HTML: {len(page)} بایت · RTL: {'dir=\"rtl\"' in page} · "
          f"آمار: {backup.stats(rows)['messages']} پیام / {backup.stats(rows)['chars']} کاراکتر")


# ── ۱۵) حذف پس‌زمینه و استارز ──────────────────────────────────────────────
async def demo_image_gifts():
    print("\n" + LINE)
    print("۱۵) حذف پس‌زمینه (آفلاین) و نمایش استارز/گیفت")
    print(LINE)
    import io

    from PIL import Image, ImageDraw

    from core import gifts
    img = Image.new("RGB", (240, 240), (255, 255, 255))
    ImageDraw.Draw(img).ellipse((70, 70, 170, 170), fill=(210, 40, 40))
    buf = io.BytesIO()
    img.save(buf, "PNG")
    out = media.remove_bg(buf.getvalue())
    im = Image.open(io.BytesIO(out))
    print(f"   ورودی: {len(buf.getvalue())} بایت → خروجی شفاف: {len(out)} بایت"
          f" · {round(media.alpha_ratio(out) * 100)}٪ پس‌زمینه حذف شد")
    print(f"   گوشه شفاف: {im.convert('RGBA').getpixel((0, 0))[3] == 0}"
          f" · مرکز سالم: {im.convert('RGBA').getpixel((120, 120))[3] == 255}")
    print("   " + gifts.format_balance(12500))
    print("   " + gifts.format_gifts([{"title": "قلب", "stars": 50, "unique": True},
                                      {"title": "خرس", "stars": 15, "unique": False}]
                                     ).replace("\n", " · "))
    poster = media.poster_pfp("۱۲", "روز تا کنکور", "اقیانوس", size=320)
    print(f"🔢 پوستر پروفایل: {len(poster)} بایت · "
          f"{Image.open(io.BytesIO(poster)).size[0]}×{Image.open(io.BytesIO(poster)).size[1]}")
    import tempfile
    await init_db(os.path.join(tempfile.mkdtemp(), "purge.db"))
    await db.upsert_user(999, "demo")
    await db.save_msg(999, 1, 1, "demo", "پیام محرمانه")
    counts = await db.purge_user(999)
    print(f"🧹 حذف کامل داده (GDPR): {sum(counts.values())} ردیف پاک شد · "
          f"آرشیو خالی: {await db.recent_msgs(999) == []}")
    await db.close()


async def main():
    print("\n🤖 متین — دموی آفلاین\n")
    await demo_typing()
    await demo_words()
    await demo_ttt()
    await demo_wordle()
    await demo_guess()
    await demo_text()
    await demo_profile_db()
    await demo_group()
    await demo_extras()
    await demo_profile()
    await demo_dungeon()
    await demo_mafia()
    await demo_moderation()
    await demo_backup()
    await demo_image_gifts()
    print("\n" + LINE)
    print("✅ همه‌ی ۱۵ بخش بدون خطا اجرا شدند.")
    print(LINE)


if __name__ == "__main__":
    asyncio.run(main())
