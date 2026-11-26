# 📦 بسته‌ی کامل سورس «متین» — برای تحویل به هوش مصنوعی
هر بخش: مسیر فایل + کد کامل. ترتیب: مستندات → هسته → رابط‌ها → تست‌ها.


## `HANDOFF-AI-PROMPT.md`  (9273 بایت)

```text
# 🧠 پرامپت تحویل به هوش مصنوعی — پروژه «متین»

> این فایل را همراه با کل پروژه (پوشه‌ی `matin-bot/`) به هوش مصنوعی بده و
> متن زیر را به‌عنوان پیام اول بفرست. طوری نوشته شده که مدل بدون خواندن کل کد
> بفهمد چه چیزی ساخته شده، چه قراردادی دارد و چه کاری باید بکند.

---

## متن آماده برای کپی (پرامپت)

```
تو یک مهندس ارشد پایتون و متخصص Telegram MTProto/Bot API هستی.
پروژه‌ای که در پیوست داری، «متین» است: یک ربات تلگرام فارسی + یوزربات روی اکانت خود کاربر،
برای کارهای سرگرمی (تایپینگ جعلی، نوشتن آرام، بازی، پروفایل پویا، مدیریت گروه).

وضعیت فعلی پروژه: کامل و سبز است — ۲۵۱ تست pytest، ۸۷ دکمه بدون هیچ هندلر ناموجود،
دموی آفلاین ۱۵ بخشی، بدون خطای کامپایل. کاری که از تو می‌خواهم:
[اینجا دقیقاً بنویس چه می‌خواهی: مثلاً «قابلیت X را اضافه کن» یا «باگ Y را درست کن»]

قواعدی که هرگز نباید بشکنی:
1. همه‌ی متن‌ها و برچسب‌ها فارسی‌اند؛ لحن دوستانه و خودی.
2. هیچ‌جا از کاربر «آی‌دی» گرفته نمی‌شود. یا دکمه است، یا انتخاب از لیست چت‌های
   خودش، یا ریپلای روی پیام. اگر قابلیتی به هدف نیاز دارد که با دکمه ممکن نیست،
   باید با ریپلای یا انتخاب از لیست حل شود، نه با تایپ عدد.
3. هر قابلیت جدید باید: یک ماژول در core/، یک دکمه/دستور در UI، و تست در tests/ داشته باشد.
4. بعد از هر تغییر این سه چیز باید پاس شوند:
      python -m pytest -q
      python scripts/check_buttons.py
      python -m compileall -q .
5. تنظیمات عددی/زمانی همه در core/settings.py (FIELDS) تعریف می‌شوند تا خودکار
   دکمه‌ی ➕/➖ بگیرند؛ تنظیم گروهی در core/grouptools.py (DEFAULTS).
6. تایپینگ باید انسانی بماند: سرعت از ceil(cps × interval) با فاصله‌ی ادیت ≥ 0.8s،
   جیتر ±۳۰٪. هرگز FloodWait را با ادیت سریع‌تر دور نزن.
7. کد نباید به اینترنت وابسته باشد مگر صریحاً (ترجمه/پیست/کوتاه‌کننده). همه‌ی
   فراخوانی‌های بیرونی باید try/except داشته باشند و پیام فارسی روشن بدهند.
8. هیچ رازی در کد نباشد: کلیدها از .env خوانده می‌شوند (config.py).
9. رندر متن فارسی روی عکس: media.shape() را دست نزن؛ اگر Pillow با raqm باشد،
   get_display اضافه متن را آینه می‌کند (یک تست اختصاصی همین را می‌سنجد).
10. قبل از تحویل: pycache و .pytest_cache را پاک کن و خروجی تست‌ها را گزارش کن.
```

---

## آنچه باید بدانی (نقشه‌ی پروژه)

### دو چهره، یک هسته
| لایه | فایل | وظیفه |
|---|---|---|
| ربات (aiogram 3) | `bot/app.py`, `bot/keyboards.py`, `bot/mafia_ui.py` | منوی دکمه‌ای، اتصال اکانت، همه‌ی جریان‌ها |
| یوزربات (Telethon) | `userbot/worker.py` | دستورهای فارسی داخل چت، اجرا روی اکانت خود کاربر |
| هسته | `core/*.py` | منطق خالص، بدون تلگرام، کاملاً تست‌پذیر |

اصل معماری: **منطق در `core/`، I/O در `bot/` و `userbot/`**. موتور بازی‌ها مثلاً
هیچ پیامی نمی‌فرستد؛ فقط `Event` تولید می‌کند و لایه‌ی UI آن را تحویل می‌دهد.

### فایل‌های مهم
```
config.py            تنظیمات .env (BOT_TOKEN, API_ID/HASH, VAULT_SECRET, OPENAI_API_KEY…)
main.py              نقطه ورود: init_db → Bot → Dispatcher → polling
demo.py              دموی آفلاین ۱۵ بخشی (بدون توکن) — برای اثبات کارکرد
core/gimmicks.py     موتور تایپینگ/اکشن جعلی/کلمه‌به‌کلمه + قفل هم‌زمانی + FloodWait
core/games/          ttt (AI minimax شکست‌ناپذیر), wordle, guess, dungeon, mafia
core/moderation.py   کپچا (۳ نوع) + بن فدرالی
core/backup.py       آرشیو HTML/JSON + جستجوی معنایی TF-IDF روی n-gram حرفی
core/media.py        استیکر، متن روی عکس، فیلتر، حذف پس‌زمینه، میم، پوستر، پروفایل ساعت
core/gifts.py        استارز/گیفت (خواندن/ارتقا، با پیام روشن اگر API نبود)
core/llm.py          ترجمه (کلید اختیاری + مسیر بدون کلید gtx)، chat/rewrite/correct/summarize
core/texttools.py    ایموجی، غلط‌گیری، سبک، آمار، خلاصه‌سازی استخراجی، کلیدواژه
core/grouptools.py   تصمیم‌های گروه (قفل، ضدلینک، ضدفوروارد، ضدفلود، شب، اخطار)
core/profile.py      چرخش پروفایل، بیوی شمسی، کلون/بازگشت، استوری روزانه
core/settings.py     ۲۰ تنظیم شخصی با بازه و گام (خودکار دکمه‌ی ➕/➖ می‌گیرد)
core/db.py           SQLite: کاربر، اکانت، تنظیمات، آرشیو+FTS، امتیاز، فدرال، purge_user
core/accounts.py     اتصال اکانت: شماره → کد → ۲FA → session رمزشده
core/crypto.py       AES-256-GCM + HKDF برای session
scripts/check_buttons.py  بررسی ایستا: هر دکمه‌ای که ساخته می‌شود هندلر دارد؟
tests/               ۲۵۱ تست
FEATURES.md          وضعیت دقیق ۹۹ قابلیت (۹۷ ✅ / ۲ 🔑)
```

### قراردادهای UI که نباید شکسته شوند
- callback_data همه کوتاه و پیشونددار: `cat:A`, `game:ttt:ai`, `set:typing.cps:+1`,
  `mafia:night:<uid>`, `mg:<gamekey>:vote:<uid>` (پل پیام خصوصی مافیا).
- منوها: `cat_text()` در `bot/app.py` متن هر دسته را می‌دهد، `bot/keyboards.py`
  دکمه‌ها را. هر دو باید هم‌زمان به‌روز شوند.
- یوزربات: `P = "."` پیشوند دستور؛ دستورها در `handle_command`، دکمه‌ها در `handle_button`.
- HELP در `userbot/worker.py` باید هر دستور جدید را نشان دهد (تست‌ها به آن ارجاع می‌دهند).

### نکات فنی که وقت می‌گیرند اگر بدانی‌شان
- **FloodWait**: فاصله‌ی ادیت زیر ۸۰۰ms نرو. Governor خودش صبر و تلاش مجدد می‌کند.
- **مافیا**: نقش‌ها فقط در DM. اگر بازیکن ربات را `/start` نکرده، نقش در `PENDING`
  می‌ماند و با اولین `/start` تحویل می‌شود. رأی اکثریت = `len(alive)//2 + 1`.
- **کپچا** با یوزربات اجرا می‌شود (نه ربات) چون عضویت را `ChatAction` می‌گیرد؛
  یوزربات باید ادمین «حذف کاربر» باشد.
- **افکت پیام** و **استوری** فقط چت خصوصی/پریمیوم؛ همیشه با پیام روشن fail-soft.
- **OCR** به باینری `tesseract` نیاز دارد؛ اگر نبود، پیام نصب می‌دهد.
- **جستجوی معنایی** بدون مدل است (n-gram + TF-IDF) و همین باعث می‌شود غلط املایی
  را هم بگیرد؛ اگر embedding می‌خواهی، `core/backup.py: search()` را جایگزین کن
  ولی امضای تابع را نگه دار تا UI نشکند.
- **تست‌های شبکه‌ای** ممنوع: هر تستی که به اینترنت می‌زند باید monkeypatch شود
  (الگویش در `tests/test_new_features.py` هست).

### راه‌اندازی
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # BOT_TOKEN, API_ID, API_HASH, VAULT_SECRET را پر کن
bash scripts/fetch_font.sh     # فونت فارسی (Vazirmatn)
python demo.py                 # بدون هیچ توکنی، کارکرد را ببین
python main.py                 # اجرای واقعی
```

### وضعیت امتیازها/کارهای باقی‌مانده
`FEATURES.md` دقیق است: ۹۷ از ۹۹ قابلیت ✅. دو مورد باقی‌مانده فقط به کلید LLM
نیاز دارند (بازنویسی معنایی و پرسش از AI) و بدون کلید پیام روشن می‌دهند، نه کرش.
اگر چیزی اضافه می‌کنی، همان جدول و شمارش تست‌ها را هم به‌روز کن.

```


## `README.md`  (16358 بایت)

```text
# 🤖 متین — پلتفرم یوزربات تلگرام (سرگرمی + ابزار)

ربات **متین** دو چهره دارد:

1. **ربات دکمه‌ای** (`@YourBot`) — کاربر اکانتش را وصل می‌کند، همه‌ی قابلیت‌ها را با دکمه و بدون تایپ آی‌دی اجرا می‌کند.
2. **یوزربات روی اکانت خودش** — بعد از اتصال، دستورها را همان‌جا در چت با دوستت (یا گروه) می‌زنی و اثر روی اکانت خودت ظاهر می‌شود.

> ⚠️ **هشدار جدی**: اتوماسیون اکانت شخصی از طریق MTProto خلاف قوانین تلگرام است و می‌تواند به **بن اکانت** منجر شود. برای همین کار همیشه از **اکانت دوم** استفاده کن. مسئولیت هر استفاده با خودت است.

---

## ⚡ نصب سریع

```bash
# ۱) پیش‌نیازهای سیستمی
sudo apt update && sudo apt install -y ffmpeg fonts-dejavu
# (اگر فونت فارسی نداری)
bash scripts/fetch_font.sh

# ۲) پکیج‌های پایتون
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# ۳) تنظیمات
cp .env.example .env
nano .env          # BOT_TOKEN و API_ID و API_HASH و VAULT_SECRET

# ۴) اجرا
python main.py
```

`API_ID` و `API_HASH` را از [my.telegram.org](https://my.telegram.org) بگیر (بخش API development tools).
`BOT_TOKEN` را از [@BotFather](https://t.me/BotFather).

**بدون توکن هم می‌توانی همه‌چیز را تست کنی:**

```bash
python demo.py               # دموی آفلاین: ۱۵ بخش، از تایپینگ تا مافیا و کپچا
python -m pytest -q          # ۲۵۱ تست
python scripts/check_buttons.py   # ۰ دکمه‌ی بدون هندلر
```

---

## 📁 ساختار

```
matin-bot/
├── main.py                  نقطه ورود (polling + بالا آوردن اکانت‌ها)
├── config.py                تنظیمات از .env
├── demo.py                  دموی آفلاین (بدون تلگرام)
├── assets/fonts/            فونت فارسی برای ساخت عکس
├── core/
│   ├── gimmicks.py          ★ موتور گیمیک: تایپینگ، کلمه‌به‌کلمه، ۱۸ اکشن جعلی
│   ├── games/               ★ دوز (AI شکست‌ناپذیر) + وردل + حدس عدد + دانجن + مافیا
│   ├── grouptools.py        مدیریت گروه (قفل، ضدلینک، ضدفلود، اخطار، شب)
│   ├── profile.py           پروفایل پویا: ساعت، بیوی شمسی، چرخش، کلون، revert
│   ├── extras.py            افکت، ری‌اکشن، اسپویلر، درافت، استوری، calc، QR، PDF، OCR
│   ├── texttools.py         ایموجی‌گذاری، غلط‌گیری، سبک، آمار
│   ├── media.py             استیکر، متن روی عکس، ۹ فیلتر، حذف پس‌زمینه، میم‌ساز، پروفایل با ساعت
│   ├── moderation.py        کپچای ورودی (۳ نوع) + بن فدرالی
│   ├── backup.py            آرشیو HTML/JSON + جستجوی معنایی TF-IDF (بدون اینترنت)
│   ├── gifts.py             استارز و گیفت (خواندن/ارتقا، با پیام روشن اگر نبود)
│   ├── settings.py          ۱۹ تنظیم شخصی با بازه و گام (برای دکمه‌ها)
│   ├── accounts.py          اتصال اکانت: شماره → کد → ۲FA → session
│   ├── crypto.py            رمزنگاری session (AES-256-GCM + HKDF)
│   ├── db.py                SQLite: کاربر، اکانت، تنظیمات، آرشیو، امتیاز
│   └── llm.py               پل ترجمه/هوش مصنوعی (اختیاری)
├── bot/
│   ├── app.py               همه‌ی هندلرهای ربات (دکمه‌ای)
│   ├── mafia_ui.py          ★ پل مافیا: لابی عمومی + نقش خصوصی + صف تحویل بعد از /start
│   └── keyboards.py         ۱۲ دسته + ۸۷ دکمه
├── scripts/check_buttons.py بررسی ایستا: هر دکمه هندلر دارد؟
├── userbot/
│   └── worker.py            دستورهای فارسی داخل چت + منوی دکمه‌ای
└── tests/                   ۲۵۱ تست (بازی، مافیا، کپچا، آرشیو، گیمیک، گروه، پروفایل، UI)
```

---

## 🖱 استفاده از ربات (دکمه‌ای)

`/start` → «🔗 اتصال اکانت» → شماره با `+` → کد → (رمز ۲FA) → ✅

بعد از اتصال، ۱۲ دسته داری:

| دسته | چه کاری می‌کنی |
|---|---|
| ⌨️ **تایپینگ و اکشن جعلی** | اکشن را بزن، **چت را از لیست خودت انتخاب کن** → اجرا. هیچ آی‌دی‌ای نمی‌زنی |
| ✍️ **نوشتن آرام** | انتخاب چت → متن را بفرست → حرف‌به‌حرف یا کلمه‌به‌کلمه نوشته می‌شود |
| 🎭 **متن** | متن بفرست → ایموجی / غلط‌گیری / ترجمه / سبک / آمار |
| 🎮 **بازی** | دوز (۳ سطح)، دوز دو نفره، وردل، حدس عدد، دانجن‌کرالر، **🐺 مافیا** + امتیاز |
| 👤 **پروفایل** | عکس با ساعت، بیوی شمسی، چرخش خودکار، **عکس شمارنده**، **عکس رنگی**، کلون و بازگشت |
| 🖼 **عکس** | استیکر، متن روی عکس، ۹ فیلتر، **حذف پس‌زمینه**، **میم‌ساز** |
| 🛡 **گروه** | ضدلینک/ضدفوروارد/ضدربات/ضدفلود/خوش‌آمد/۹ قفل + **کپچای ورودی** + **بن فدرالی** + گزارش تایپ |
| 🧠 **آرشیو** | جستجوی ساده، **جستجوی معنایی (با غلط املایی)**، **خلاصه‌ی گفتگو (آفلاین)**، **خروجی HTML/JSON** |
| 🧰 **ابزار** | ماشین‌حساب امن، QR، PDF، OCR، پرسش از AI، **خلاصه‌سازی متن**، **کوتاه‌کردن لینک**، **پیست‌بین** |
| 🔒 **حریم خصوصی** | بلک‌لیست چت، Panic، قطع اتصال، **حذف کامل داده (GDPR)** |
| 🎁 **تازه‌ها** | افکت 🎉🔥❤️، اسپویلر، درافت زنده، استوری، ری‌اکشن پریمیوم، **استارز/گیفت**، **انیمیشن ایموجی** |
| ⚙️ **تنظیمات** | ۲۲ کلید با `➕ / ➖` |

---

## 💬 استفاده در چت‌های خودت (یوزربات، بدون آی‌دی)

دستور را **در همان چت** بزن (یا روی پیام طرف ریپلای کن):

```text
.تایپ 60          → «در حال نوشتن» برای ۶۰ ثانیه
.ویس / .ویدیو / .عکس / .فایل / .استیکر / .لوکیشن / .بازی
.صحبت             → «در حال صحبت در ویس‌چت» (بدون اینکه حرف بزنی!)
.ایمپورت          → نوار «در حال ایمپورت تاریخچه ۴۷٪»
.بنویس سلام چطوری → متن آرام‌آرام نوشته می‌شود (همان یک پیام)
.کلمه سلام چطوری  → هر کلمه یک پیام، با مکث تنظیم‌شده
.خاموش            → توقف همه‌ی گیمیک‌های این چت
.ایموجی           → ریپلای کن، ایموجی‌دارش می‌کند
.تصحیح            → ریپلای کن، غلط‌گیری می‌کند
.ترجمه en         → ریپلای کن، ترجمه می‌کند (نیاز به کلید)
.سبک poetic       → ریپلای کن، بازنویسی سبک
.پاک 15           → پیام خودتخریب
.دوز · .دوز 2 · .وردل · .عدد
.منو              → منوی دکمه‌ای داخل خودِ چت
.راهنما · .جستجو قرارداد · .یادآور 10 جلسه

# گروه (ادمین)
.قفل استیکر · .ضدلینک · .ضدفوروارد · .ضدفلود 5 · .خوشامد روشن
.اخطار (ریپلای) · .حذف 20 · .شب 23-7

# قابلیت‌های تازه
.افکت 🎉 تبریک! · .اسپویلر راز · .ری‌اکشن 🔥 (ریپلای)
.درافت متن · .استوری (ریپلای روی عکس)

# پروفایل و ابزار
.ساعت‌روشن · .کلون (ریپلای) · .بازگشت
.محاسبه 2^10 · .کیوآر متن · .دانجن

# ضد ربات، فدرال، آرشیو (تازه)
.کپچا                      → تازه‌وارد باید سؤال را حل کند وگرنه اخراج
.فدرال بن تبلیغ (ریپلای)   → بن مشترک بین همه‌ی گروه‌های تو
.فدرال لیست · .فدرال آزاد (ریپلای)
.تایپ‌بین                   → گزارش «چه کسی دارد تایپ می‌کند»
.معنا قرارداد              → جستجوی معنایی، با غلط املایی هم می‌گیرد
.آرشیو                     → فایل HTML آفلاین از پیام‌هایت
.استارز · .گیفت            → موجودی و گیفت‌ها
.پس‌زمینه (ریپلای عکس)     → حذف پس‌زمینه با PNG شفاف
.پوستر ۱۲ | روز تا کنکور   → عکس پروفایل با شمارنده
.خلاصه (ریپلای)            → خلاصه‌ی چند پیام، آفلاین و بدون کلید
.میم بالا | پایین (ریپلای عکس) · .انیمیشن 🎉 (ریپلای)
.کوتاه https://…  ·  .پیست متن
```

> **مافیا چطور کار می‌کند؟** در ربات 🎮 → 🐺 مافیا → «پیوستن» → «شروع».
> نقش‌ها **فقط در پیام خصوصی** می‌آیند؛ اگر بازیکنی ربات را استارت نکرده باشد،
> نقشش در صف می‌ماند و به‌محض `/start` تحویل داده می‌شود (هیچ‌وقت عمومی نمی‌شود).

---

## ⚙️ تنظیمات شخصی (همه با دکمه)

| کلید | پیش‌فرض | بازه | یعنی چه |
|---|---|---|---|
| `typing.cps` | ۱۲ | ۲–۴۰ | سرعت تایپ (حرف در ثانیه) |
| `typing.interval_ms` | ۹۰۰ | ۸۰۰–۴۰۰۰ | فاصله ادیت‌ها — **زیر ۸۰۰ms نرو، FloodWait می‌گیری** |
| `typing.cursor` | `▌` | — | نشانگر مکان‌نما |
| `typing.jitter` | ۰.۳ | ۰–۱ | تصادفی‌سازی برای انسان‌تر شدن |
| `words.delay_ms` | ۱۸۰۰ | ۶۰۰–۱۰۰۰۰ | مکث بین کلمه‌ها |
| `words.typing` | ✅ | — | نمایش «در حال نوشتن» قبل از هر کلمه |
| `fake.duration` | ۶۰ | ۵–۱۸۰۰ | مدت پیش‌فرض اکشن جعلی (ثانیه) |
| `fake.tick_ms` | ۴۵۰۰ | ۳۰۰۰–۸۰۰۰ | فاصله بازفرست اکشن |
| `text.emoji_density` | ۰.۳۵ | ۰.۰۵–۱ | شدت ایموجی |
| `profile.rotate_min` | ۶۰ | ۵–۱۴۴۰ | چرخش عکس پروفایل |
| `profile.bio` | `🕒 {time} \| {weekday} \| متین` | — | قالب بیوی پویا (تاریخ شمسی) |
| `profile.clock` | خاموش | — | ساعت روی عکس پروفایل |
| `profile.story_daily` | خاموش | — | استوری خودکار روزانه (پریمیوم) |
| `general.captcha_ttl` | ۹۰ | ۲۰–۳۰۰ | مهلت حل کپچا (ثانیه) |
| گروه: `antiflood` | ۰ | ۰–۲۰ | تعداد پیام در ۱۰ ثانیه |
| گروه: `warn_limit` | ۳ | ۱–۱۰ | سقف اخطار |
| گروه: `warn_action` | سکوت | سکوت/بن/اخراج | مجازات پس از سقف |

---

## 🔬 چرا متن فارسی روی عکس درست است؟

Pillow اگر با **raqm** کامپایل شده باشد خودش شکل‌دهی و راست‌به‌چپ را انجام می‌دهد؛
اعمال `bidi.get_display` در آن حالت **یک‌بار اضافه** است و متن را آینه می‌کند.
متین این را تشخیص می‌دهد (`media.HAS_RAQM`) و فقط در نسخه‌های بدون raqm از مسیر
`arabic_reshaper + bidi` استفاده می‌کند. یک تست اختصاصی همین را می‌سنجد.

## 🔬 چرا تایپینگ «درست» پیاده شده؟

تلگرام اجازه نمی‌دهد یک پیام را ۲۰ بار در ثانیه ویرایش کنی؛ نسخه‌های آماتور
کاراکتر‌به‌کاراکتر ادیت می‌کنند و بعد ۲۰ ادیت، `FloodWaitError` می‌خورند و
متن نصفه می‌ماند. متین این‌طور کار می‌کند:

```
فاصله ادیت = max(0.8s , interval_ms)
گام هر ادیت = ceil(cps × فاصله ادیت)      → هر ادیت چند کاراکتر جلو می‌رود
جیتر = ±30٪                                → شبیه تایپ انسان
خروجی تست واقعی: ۳۹ کاراکتر، ۵ ادیت، ۳.۲ ثانیه، صفر FloodWait
```

و کلمه‌به‌کلمه: **هر کلمه یک پیام جدا** + مکث ۱.۸ ثانیه + «در حال نوشتن» قبل از هر کلمه.

---

## 🔐 امنیت

- session با **AES-256-GCM** رمز می‌شود؛ کلید از `VAULT_SECRET` + آی‌دی کاربر با **HKDF** ساخته می‌شود.
- شماره در دیتابیس **ماسک** می‌شود (`+4915••••••23`).
- پیام حاوی کد و رمز ۲FA بعد از خواندن **حذف** می‌شود و لاگ نمی‌شود.
- `.panic` / دکمه‌ی «قطع کامل» همه‌ی گیمیک‌ها را متوقف و session را پاک می‌کند.
- `VAULT_SECRET` را عوض کن؛ بدون آن هر کسی با دیتابیس = کنترل اکانت‌ها.

---

## 🧪 تست و عیب‌یابی

```bash
python -m pytest -q               # ۲۵۱ تست
python demo.py                    # دموی کامل آفلاین (۱۵ بخش)
python scripts/check_buttons.py   # بررسی اینکه هیچ دکمه‌ای بی‌اثر نیست
```

| مشکل | راه‌حل |
|---|---|
| متن فارسی روی عکس مربع می‌شود | `bash scripts/fetch_font.sh` یا `FONT_PATH=` در `.env` |
| OCR کار نمی‌کند | `sudo apt install tesseract-ocr tesseract-ocr-fas` |
| استوری گذاشته نمی‌شود | استوری نیاز به **Telegram Premium** دارد |
| `FloodWaitError` | تنظیمات را ببین؛ `interval_ms` زیر ۸۰۰ نگذار. Governor خودش صبر می‌کند |
| اکانت وصل نمی‌شود | `API_ID/API_HASH` را چک کن؛ IP کشور شماره بهتر است |
| ترجمه کار نمی‌کند | مسیر بدون کلید به اینترنت نیاز دارد؛ برای کیفیت بهتر `TRANSLATE_URL` یا `OPENAI_API_KEY` بگذار |
| بازی جواب نمی‌دهد | در ربات: از منوی 🎮 شروع کن؛ در یوزربات: `.دوز` |
| نقش مافیا نیامد | بازیکن باید ربات را `/start` کند؛ نقش در صف می‌ماند و بعد از start می‌آید |
| کپچا اخراج نمی‌کند | یوزربات باید در گروه ادمینِ «حذف کاربر» باشد |
| استارز خطا می‌دهد | تلگرام این متد را بین نسخه‌ها جابه‌جا می‌کند؛ پیام روشن داده می‌شود، کرش نمی‌کند |

---

## 🗺 نقشه راه

فهرست دقیق «چه چیزی ساخته شده / چه چیزی مانده» در [`FEATURES.md`](FEATURES.md) است.
قابلیت جدید اضافه کردن ساده است: یک فایل در `core/`، تست در `tests/`، دکمه در
`bot/keyboards.py`. هیچ جای معماری لازم نیست عوض شود.

---

ساخته‌شده برای سرگرمی و کارهای روزمره — با احترام به قوانین تلگرام و حریم خصوصی خودت.

```


## `FEATURES.md`  (12461 بایت)

```text
# 📋 وضعیت کامل قابلیت‌ها — متین v1.0

**راهنما:** ✅ کار می‌کند و تست دارد · 🟡 بخشی · 🔑 نیاز به کلید سرویس

جمع: **۹۹ قابلیت ثبت‌شده** — ۹۷ تای آن ✅، ۲ تای 🔑 (بازنویسی/پرسش واقعی با LLM).
**هیچ آیتم 🧩 (اسکلت) و هیچ آیتم 🟡 (نیمه‌کاره) باقی نمانده است.**
مجموع تست‌های خودکار: **۲۵۱** (همه سبز) · دکمه‌های بدون هندلر: **۰**.

---

## A — موتور گیمیک (۲۲ آیتم)

| # | قابلیت | وضعیت | کجا |
|---|---|---|---|
| A1 | تایپینگ جعلی با مدت دلخواه | ✅ | `gimmicks.fake_action` |
| A2 | ضبط ویس / ویدیو / ویدیو گرد | ✅ | `ACTION_FACTORY` |
| A3 | ارسال عکس / فایل / ویدیو | ✅ | همان |
| A4 | انتخاب استیکر / موقعیت / مخاطب | ✅ | همان |
| A5 | «در حال بازی» | ✅ | `SendMessageGamePlayAction` |
| A6 | «در حال صحبت در ویس‌چت» | ✅ | `SpeakingInGroupCallAction` |
| A7 | ایمپورت تاریخچه با درصد پیشرفت | ✅ | `SendMessageHistoryImportAction` |
| A8 | لغو اکشن (Cancel) | ✅ | پایان خودکار هر گیمیک |
| A9 | تایپ هم‌زمان در چند چت | ✅ | `multitype` |
| A10 | طعمه طولانی / Almost | ✅ | ترکیب `fake_action` + `stop` |
| A11 | انسان‌ساز (jitter ±۳۰٪) | ✅ | تنظیم `typing.jitter` |
| A12 | قفل تک‌گیمیک در هر چت + سقف ۳ در اکانت | ✅ | `_guard` |
| A13 | توقف فوری همه (بدون باقی‌ماندن اکشن) | ✅ | `stop` + Cancel |
| A14 | مقاوم به FloodWait (تلاش مجدد + صبر) | ✅ | `_edit_safe` |
| A15 | **درافت زنده** (تایپ بدون ارسال پیام) | ✅ | `extras.ghost_draft` |
| A16 | انیمیشن تمام‌صفحه‌ی ایموجی | ✅ | `extras.emoji_interaction` (RPC + fallback اکشن) |
| A17 | گزارش «چه کسی تایپ می‌کند» | ✅ | `worker._maybe_typing_watch` + `.تایپ‌بین` |
| A18 | پیام خودتخریب با تایمر | ✅ | `selfdestruct` |
| A19 | تنظیم دقیق مدت/تیک/سرعت از ربات | ✅ | ۱۹ کلید تنظیمات |
| A20 | لاگ وضعیت گیمیک‌های فعال | ✅ | `status()` |

## B — نوشتن آرام (۷ آیتم)

| # | قابلیت | وضعیت |
|---|---|---|
| B1 | حرف‌به‌حرف با ویرایش همان پیام | ✅ |
| B2 | کلمه‌به‌کلمه (هر کلمه یک پیام) | ✅ |
| B3 | نشانگر مکان‌نما قابل تنظیم/حذف | ✅ |
| B4 | مکث بین کلمات ۰.۶–۱۰ ثانیه | ✅ |
| B5 | «در حال نوشتن» قبل از هر کلمه | ✅ |
| B6 | توقف با `.خاموش` یا دکمه | ✅ |
| B7 | ضد FloodWait (گام تطبیقی) | ✅ |

## C — متن (۸ آیتم)

| # | قابلیت | وضعیت |
|---|---|---|
| C1 | ایموجی‌گذاری مرتبط (۱۰۰+ نگاشت، ۳ حالت، شدت) | ✅ |
| C2 | غلط‌گیری: نیم‌فاصله، حروف عربی، تکرار، نقطه‌گذاری | ✅ |
| C3 | گزارش تغییرات («میخوام → می‌خوام») | ✅ |
| C4 | ۶ سبک بازنویسی آفلاین | ✅ |
| C5 | آمار متن (کلمه/جمله/ایموجی) | ✅ |
| C6 | تشخیص زبان | ✅ |
| C7 | ترجمه (`llm.translate`: کلید اختیاری + مسیر بدون کلید gtx) | ✅ |
| C8 | بازنویسی و تصحیح هوشمند با AI | 🔑 |

## D — بازی (۷ آیتم)

| # | قابلیت | وضعیت | جزئیات |
|---|---|---|---|
| D1 | دوز با ربات — ۳ سطح | ✅ | minimax؛ در «سخت» شکست‌ناپذیر (تست ۷۰ بازی) |
| D2 | دوز دو نفره با پیوستن و نوبت | ✅ | در گروه/چت مشترک |
| D3 | وردل فارسی (۳۸ کلمه) | ✅ | شمارش درست حروف تکراری |
| D4 | حدس عدد با بازه‌ی خودتنظیم | ✅ | ۸ تلاش + دکمه‌های راهنما |
| D5 | **دانجن‌کرالر** (HP، دشمن، غارت، ۱۰ عمق، باس) | ✅ | `games/dungeon.py` |
| D6 | ذخیره‌ی برد/باخت/مساوی | ✅ | SQLite |
| D7 | مافیا/جاسوس (چندنفره در گروه) | ✅ | `games/mafia.py` + `bot/mafia_ui.py` |

## E — پروفایل (۱۰ آیتم)

| # | قابلیت | وضعیت |
|---|---|---|
| E1 | عکس پروفایل با ساعت زنده (فونت فارسی) | ✅ |
| E2 | بیوی پویا با `{time} {date} {weekday} {month} {name}` | ✅ |
| E3 | **تاریخ شمسی** بدون وابستگی (الگوریتم g2j) | ✅ |
| E4 | نام چرخشی | ✅ |
| E5 | چرخش خودکار هر N دقیقه (کرون داخلی) | ✅ |
| E6 | جلوگیری از تغییر تکراری در یک دقیقه | ✅ |
| E7 | کلون پروفایل یک نفر | ✅ |
| E8 | اسنپ‌شات + revert | ✅ |
| E9 | عکس با رنگ/شمارنده/متن | ✅ (`media.poster_pfp`؛ آب‌وهوا با کلید) |
| E10 | استوری خودکار روزانه | ✅ (`profile.story_daily` در حلقه‌ی چرخش) |

## F — عکس و استیکر (۸ آیتم)

| # | قابلیت | وضعیت |
|---|---|---|
| F1 | عکس → استیکر ۵۱۲×۵۱۲ WebP | ✅ |
| F2 | متن روی عکس با فونت فارسی و شکل‌دهی RTL | ✅ |
| F3 | ۹ فیلتر (gray/invert/mirror/flip/zoom/frame/glitch/fry/sun) | ✅ |
| F4 | ساخت QR | ✅ |
| F5 | OCR (تشخیص متن از عکس) | ✅ کد — نیاز به `tesseract-ocr` |
| F6 | اطلاعات و برش PDF | ✅ |
| F7 | حذف پس‌زمینه | ✅ (flood-fill آفلاین) |
| F8 | میم‌ساز با قالب | ✅ |

## G — مدیریت گروه (۱۴ آیتم)

| # | قابلیت | وضعیت |
|---|---|---|
| G1 | ضدلینک | ✅ |
| G2 | ضدفوروارد | ✅ |
| G3 | ضدر بات (حذف + اخراج) | ✅ |
| G4 | ۹ قفل مستقل (رسانه/استیکر/گیف/لینک/فوروارد/ویس/ویدیو/عکس/ربات) | ✅ |
| G5 | ضدفلود با پنجره‌ی زمانی | ✅ |
| G6 | اخطار با سقف و مجازات (سکوت/بن/اخراج) | ✅ |
| G7 | خوش‌آمدگویی با متغیر | ✅ |
| G8 | حالت شب | ✅ |
| G9 | حذف انبوه (`.حذف N`) | ✅ |
| G10 | لاگ رویداد در کانال | ✅ |
| G11 | معافیت ادمین‌ها | ✅ |
| G12 | تنظیم همه از ربات با دکمه (انتخاب گروه از لیست) | ✅ |
| G13 | کپچا/ضدجوین | ✅ (۳ نوع) |
| G14 | بن فدرالی بین گروه‌ها | ✅ |

## H — آرشیو، جستجو، هوش (۶ آیتم)

| # | قابلیت | وضعیت |
|---|---|---|
| H1 | ذخیره خودکار پیام‌ها | ✅ |
| H2 | جستجوی **FTS5** با fallback به LIKE | ✅ |
| H3 | یادآور زمان‌دار (`.یادآور 10 متن`) | ✅ |
| H4 | خلاصه‌سازی گفتگو (استخراجی آفلاین: TF + کلیدواژه) | ✅ |
| H5 | جستجوی معنایی (TF-IDF روی n-gram، بدون مدل) | ✅ |
| H6 | بکاپ کامل به HTML/JSON | ✅ |

## I — ابزار (۸ آیتم)

| # | قابلیت | وضعیت |
|---|---|---|
| I1 | ماشین‌حساب امن بدون `eval` (AST) + ارقام فارسی | ✅ |
| I2 | QR | ✅ |
| I3 | PDF (ادغام/برش/اطلاعات) | ✅ |
| I4 | OCR | ✅ (کد) |
| I5 | پرسش از AI | 🔑 |
| I6 | پینگ / آی‌دی / ساعت | ✅ |
| I7 | امتیازهای بازی | ✅ |
| I8 | URL shortener / pastebin | ✅ (is.gd + paste.rs) |

## J — حریم خصوصی (۵ آیتم)

| # | قابلیت | وضعیت |
|---|---|---|
| J1 | بلک‌لیست چت (انتخاب با دکمه از لیست) | ✅ |
| J2 | Panic — توقف همه + لاگ | ✅ |
| J3 | قطع اتصال و حذف session | ✅ |
| J4 | ماسک شماره + عدم لاگ کد/رمز ۲FA | ✅ |
| J5 | خروجی/حذف داده (GDPR) | ✅ (HTML/JSON + `db.purge_user`) |

## K — تنظیمات (۲۲ کلید)

✅ سرعت تایپ، فاصله ادیت، مکان‌نما، جیتر، مکث کلمه، نشانگر تایپ، مدت اکشن، تیک اکشن،
شدت/حالت ایموجی، زبان، سبک، چرخش/ساعت/بیو/نام پروفایل، ذخیره خودکار، فقط چت مجاز،
ضدفلود، سقف اخطار، مجازات، ۹ قفل — همه با `➕/➖` و کلمپ خودکار.

## L — قابلیت‌های تازه تلگرام (۶ آیتم)

| # | قابلیت | وضعیت |
|---|---|---|
| L1 | افکت پیام (۱۸ effect id) | ✅ |
| L2 | اسپویلر | ✅ |
| L3 | ری‌اکشن بزرگ + ری‌اکشن پریمیوم (custom emoji) | ✅ |
| L4 | درافت زنده | ✅ |
| L5 | استوری (عکس + کپشن) | ✅ (پریمیوم لازم) |
| L6 | گیفت/استارز | ✅ (خواندن + ارتقا، با پیام روشن اگر نبود) |

---

## 🔬 تست‌ها (۲۵۱ مورد، همه سبز)

| فایل | چه چیزی را می‌سنجد |
|---|---|
| `test_gimmicks.py` | زمان‌بندی ادیت، متن نهایی، جیتر، لغو، FloodWait، قفل هم‌زمانی، هر ۱۱ اکشن |
| `test_games.py` | برد/باخت/مساوی دوز، شکست‌ناپذیری AI (۷۰ بازی)، نوبت دو نفره، وردل با حروف تکراری، حدس عدد |
| `test_dungeon.py` | ۱۱ سناریو: حمله، مرگ، برد، نوشدارو، فرار، رندر |
| `test_mafia.py` | ۱۶ سناریو موتور: ترکیب نقش‌ها، شب/دکتر/کارآگاه، رأی، تساوی، برنده |
| `test_mafia_ui.py` | ۱۴ سناریو رابط: لابی، نقش خصوصی، DM مسدود → صف و تحویل بعد از /start، پایان شب/روز، بردن شهر |
| `test_moderation.py` | کپچا: ۳ نوع، پاسخ درست/غلط، منقضی، سه‌خطا → اخراج، متن پیام + بن فدرالی |
| `test_backup.py` | جستجوی معنایی (با غلط املایی)، خروجی HTML/JSON، حذف پس‌زمینه، گیفت/استارز |
| `test_new_features.py` | انیمیشن ایموجی، گزارش تایپ (+ضدتکرار)، میم‌ساز، کوتاه‌کننده/پیست، پوستر، حذف کامل داده، رندر نشدن آینه‌ای فارسی |
| `test_grouptools.py` | ۱۲ تصمیم گروه: قفل، ضدلینک، ضدفلود، شب، اخطار، معافیت ادمین |
| `test_profile.py` | تاریخ شمسی (g2j)، قالب‌ها، چرخش بدون تکرار، کلون، revert |
| `test_extras.py` | ماشین‌حساب (۹ عبارت + ۷ حمله‌ی رد‌شده)، QR، PDF، افکت، اسپویلر |
| `test_texttools.py` | ایموجی، غلط‌گیری، سبک، آمار، نرمال‌سازی، خلاصه‌سازی استخراجی، کلیدواژه |
| `test_integration.py` | ۱۲ صفحه دسته، همه‌ی کیبوردها، رسانه، DB، تنظیمات |
| `test_worker.py` | ۱۷ سناریو: نگهبان گروه، کش ادمین، کپچا (ارسال/تأیید/اخراج)، اجرای بن فدرالی |

## 🧩 چه چیزی باقی مانده

**هیچ آیتم اسکلت‌داری باقی نمانده.** فقط این‌ها مانده‌اند که ماهیتشان «نیاز به کلید» است:

| آیتم | چرا |
|---|---|
| C8 بازنویسی هوشمند، I5 پرسش از AI | بازنویسی معنایی واقعی به LLM نیاز دارد (سبک‌های قاعده‌محور آفلاین کار می‌کنند)؛ بدون کلید پیام روشن می‌دهد |
| ترجمه و خلاصه | دیگر کلید لازم ندارند: ترجمه مسیر بدون کلید دارد، خلاصه استخراجی و آفلاین است |

## 🔍 بررسی دکمه‌ها

`python scripts/check_buttons.py` — هر دکمه‌ای که کد می‌سازد را با هندلرهای تعریف‌شده مقایسه می‌کند.
آخرین اجرا: **۸۷ دکمه‌ی تولیدشده، ۰ دکمه‌ی بدون هندلر**.

```


## `config.py`  (1582 بایت)

```python
# -*- coding: utf-8 -*-
"""تنظیمات سراسری ربات متین — از متغیرهای محیطی خوانده می‌شود."""
from __future__ import annotations

import os
from dataclasses import dataclass, field


def _id_set(raw: str) -> set[int]:
    return {int(x) for x in raw.replace(" ", "").split(",") if x.lstrip("-").isdigit()}


@dataclass
class Config:
    bot_token: str = os.getenv("BOT_TOKEN", "")
    api_id: int = int(os.getenv("API_ID", "0") or 0)
    api_hash: str = os.getenv("API_HASH", "")
    db_path: str = os.getenv("DB_PATH", "matin.db")
    vault_secret: str = os.getenv("VAULT_SECRET", "change-me-in-production")
    admin_ids: set[int] = field(default_factory=lambda: _id_set(os.getenv("ADMIN_IDS", "")))
    # اختیاری‌ها
    llm_key: str = os.getenv("OPENAI_API_KEY", "")
    llm_base: str = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    llm_model: str = os.getenv("LLM_MODEL", "gpt-4o-mini")
    translate_url: str = os.getenv("TRANSLATE_URL", "")   # مثلا http://localhost:5000/translate
    font_path: str = os.getenv("FONT_PATH", "")           # فونت فارسی برای متن روی عکس

    def check(self) -> list[str]:
        """فهرست چیزهای گم‌شده را برمی‌گرداند (برای پیام خطای واضح)."""
        miss = []
        if not self.bot_token:
            miss.append("BOT_TOKEN")
        if not self.api_id:
            miss.append("API_ID")
        if not self.api_hash:
            miss.append("API_HASH")
        return miss


cfg = Config()

```


## `main.py`  (1591 بایت)

```python
# -*- coding: utf-8 -*-
"""نقطه ورود ربات متین."""
from __future__ import annotations

import asyncio
import logging
import sys

from aiogram import Bot
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from bot.app import build_dispatcher
from config import cfg
from core.accounts import manager
from core.db import db, init_db

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
)
log = logging.getLogger("matin")


async def main() -> None:
    missing = cfg.check()
    if missing:
        print("❌ این مقادیر در .env تنظیم نشده‌اند: " + ", ".join(missing))
        print("   نمونه: cp .env.example .env  و بعد پر کن.")
        sys.exit(1)

    await init_db(cfg.db_path)          # دیتابیس
    bot = Bot(cfg.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = build_dispatcher()

    n = await manager.start_all()        # بالا آوردن اکانت‌های متصل
    me = await bot.get_me()
    log.info("ربات @%s آماده است | اکانت‌های فعال: %d", me.username, n)

    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        for uid in list(manager.workers):
            await manager.stop(uid)
        await db.close()
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        log.info("خداحافظ 👋")

```


## `demo.py`  (20255 بایت)

```python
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

```


## `requirements.txt`  (178 بایت)

```text
aiogram>=3.13,<4
telethon>=1.36
aiosqlite>=0.20
cryptography>=42
pillow>=10.3
arabic-reshaper>=3.0
python-bidi>=0.4.2
fonttools>=4.50
aiohttp>=3.9
pytest>=8
pytest-asyncio>=0.23

```


## `.env.example`  (832 بایت)

```text
# ── الزامی ──────────────────────────────────────────────────
BOT_TOKEN=123456:ABC-DEF...
API_ID=1234567
API_HASH=0123456789abcdef0123456789abcdef
VAULT_SECRET=یک-رشته-تصادفی-بلند-عوضش-کن

# ── اختیاری ────────────────────────────────────────────────
DB_PATH=matin.db
ADMIN_IDS=123456789
FONT_PATH=assets/fonts/Vazirmatn-Regular.ttf

# ترجمه و هوش مصنوعی (اگر نباشند، قابلیت‌های آفلاین کار می‌کنند)
# OPENAI_API_KEY=sk-...
# OPENAI_BASE_URL=https://api.openai.com/v1
# LLM_MODEL=gpt-4o-mini
# TRANSLATE_URL=http://localhost:5000/translate

```


## `core/__init__.py`  (0 بایت)

```python

```


## `core/db.py`  (17531 بایت)

```python
# -*- coding: utf-8 -*-
"""لایه دیتابیس (aiosqlite) — اسکیمای کامل و توابع کمکی."""
from __future__ import annotations

import json
import time
from typing import Any, Iterable

import aiosqlite

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    uid         INTEGER PRIMARY KEY,
    username    TEXT,
    plan        TEXT DEFAULT 'free',
    created_at  REAL DEFAULT (strftime('%s','now'))
);

CREATE TABLE IF NOT EXISTS accounts (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    uid         INTEGER NOT NULL,
    tg_id       INTEGER,
    username    TEXT,
    phone_mask  TEXT,
    session_enc BLOB,
    status      TEXT DEFAULT 'active',      -- active | revoked | banned
    created_at  REAL DEFAULT (strftime('%s','now')),
    UNIQUE(uid)
);

CREATE TABLE IF NOT EXISTS settings (
    uid   INTEGER NOT NULL,
    key   TEXT NOT NULL,
    value TEXT NOT NULL,
    PRIMARY KEY (uid, key)
);

-- آرشیو خودکار پیام‌ها (برای .جستجو / .خلاصه)
CREATE TABLE IF NOT EXISTS saved (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    uid      INTEGER, chat_id INTEGER, msg_id INTEGER,
    sender   TEXT, text TEXT, kind TEXT DEFAULT 'text',
    ts       REAL DEFAULT (strftime('%s','now'))
);
CREATE INDEX IF NOT EXISTS idx_saved_uid ON saved(uid, chat_id);

CREATE TABLE IF NOT EXISTS reminders (
    id     INTEGER PRIMARY KEY AUTOINCREMENT,
    uid    INTEGER, chat_id INTEGER, text TEXT, run_at REAL, done INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS blacklist (
    uid INTEGER, chat_id INTEGER, PRIMARY KEY (uid, chat_id)
);

CREATE TABLE IF NOT EXISTS warns (
    chat_id INTEGER, user_id INTEGER, count INTEGER DEFAULT 0,
    PRIMARY KEY (chat_id, user_id)
);

CREATE TABLE IF NOT EXISTS scores (
    uid INTEGER, game TEXT, wins INTEGER DEFAULT 0, losses INTEGER DEFAULT 0,
    draws INTEGER DEFAULT 0, best INTEGER, PRIMARY KEY (uid, game)
);

-- تنظیمات هر چت/گروه (مدیریت گروه)
CREATE TABLE IF NOT EXISTS group_cfg (
    uid INTEGER, chat_id INTEGER, key TEXT, value TEXT,
    PRIMARY KEY (uid, chat_id, key)
);

-- بن فدرالی (مشترک بین گروه‌های یک مدیر)
CREATE TABLE IF NOT EXISTS fed_bans (
    uid INTEGER NOT NULL, user_id INTEGER NOT NULL, reason TEXT DEFAULT '',
    ts REAL DEFAULT (strftime('%s','now')), PRIMARY KEY (uid, user_id)
);

-- اسنپ‌شات پروفایل برای revert
CREATE TABLE IF NOT EXISTS profile_snap (
    uid INTEGER PRIMARY KEY, data TEXT, ts REAL DEFAULT (strftime('%s','now'))
);

CREATE VIRTUAL TABLE IF NOT EXISTS saved_fts USING fts5(text, content='saved', content_rowid='id');

CREATE TABLE IF NOT EXISTS audit (
    id INTEGER PRIMARY KEY AUTOINCREMENT, uid INTEGER, action TEXT, detail TEXT,
    ts REAL DEFAULT (strftime('%s','now'))
);
"""


class DB:
    def __init__(self, path: str) -> None:
        self.path = path
        self._conn: aiosqlite.Connection | None = None

    async def init(self) -> None:
        self._conn = await aiosqlite.connect(self.path)
        self._conn.row_factory = aiosqlite.Row
        await self._conn.executescript(SCHEMA)
        await self._conn.execute("PRAGMA journal_mode=WAL")
        await self._conn.commit()

    async def close(self) -> None:
        if self._conn:
            await self._conn.close()
            self._conn = None

    # ---------- کاربر/اکانت ----------
    async def upsert_user(self, uid: int, username: str | None = None) -> None:
        assert self._conn
        await self._conn.execute(
            "INSERT INTO users(uid, username) VALUES(?,?) "
            "ON CONFLICT(uid) DO UPDATE SET username=excluded.username",
            (uid, username),
        )
        await self._conn.commit()

    async def save_account(self, uid: int, tg_id: int, username: str,
                           phone_mask: str, session_enc: bytes) -> None:
        assert self._conn
        await self._conn.execute(
            "INSERT INTO accounts(uid, tg_id, username, phone_mask, session_enc, status) "
            "VALUES(?,?,?,?,?,'active') "
            "ON CONFLICT(uid) DO UPDATE SET tg_id=excluded.tg_id,"
            " username=excluded.username, phone_mask=excluded.phone_mask,"
            " session_enc=excluded.session_enc, status='active'",
            (uid, tg_id, username, phone_mask, session_enc),
        )
        await self._conn.commit()

    async def get_account(self, uid: int) -> dict[str, Any] | None:
        assert self._conn
        cur = await self._conn.execute("SELECT * FROM accounts WHERE uid=?", (uid,))
        row = await cur.fetchone()
        return dict(row) if row else None

    async def set_account_status(self, uid: int, status: str) -> None:
        assert self._conn
        await self._conn.execute("UPDATE accounts SET status=? WHERE uid=?", (status, uid))
        await self._conn.commit()

    async def drop_account(self, uid: int) -> None:
        assert self._conn
        await self._conn.execute("DELETE FROM accounts WHERE uid=?", (uid,))
        await self._conn.commit()

    # ---------- تنظیمات ----------
    async def get_settings(self, uid: int) -> dict[str, Any]:
        assert self._conn
        cur = await self._conn.execute("SELECT key,value FROM settings WHERE uid=?", (uid,))
        out: dict[str, Any] = {}
        for row in await cur.fetchall():
            try:
                out[row["key"]] = json.loads(row["value"])
            except json.JSONDecodeError:
                out[row["key"]] = row["value"]
        return out

    async def set_setting(self, uid: int, key: str, value: Any) -> None:
        assert self._conn
        await self._conn.execute(
            "INSERT INTO settings(uid,key,value) VALUES(?,?,?) "
            "ON CONFLICT(uid,key) DO UPDATE SET value=excluded.value",
            (uid, key, json.dumps(value, ensure_ascii=False)),
        )
        await self._conn.commit()

    async def reset_settings(self, uid: int) -> None:
        assert self._conn
        await self._conn.execute("DELETE FROM settings WHERE uid=?", (uid,))
        await self._conn.commit()

    # ---------- آرشیو ----------
    async def save_msg(self, uid: int, chat_id: int, msg_id: int, sender: str,
                       text: str, kind: str = "text") -> None:
        assert self._conn
        if not text:
            return
        cur = await self._conn.execute(
            "INSERT OR IGNORE INTO saved(uid,chat_id,msg_id,sender,text,kind) VALUES(?,?,?,?,?,?)",
            (uid, chat_id, msg_id, sender, text[:4000], kind),
        )
        if cur.rowcount:
            try:
                await self._conn.execute(
                    "INSERT INTO saved_fts(rowid, text) VALUES(?,?)",
                    (cur.lastrowid, text[:4000]))
            except Exception:                                  # noqa: BLE001
                pass
        await self._conn.commit()

    async def search(self, uid: int, query: str, limit: int = 20) -> list[dict[str, Any]]:
        """اول FTS5 (سریع)، اگر نشد LIKE."""
        assert self._conn
        q = query.strip()
        if q and len(q) >= 2:
            try:
                cur = await self._conn.execute(
                    "SELECT s.chat_id,s.msg_id,s.sender,s.text,s.ts FROM saved_fts f "
                    "JOIN saved s ON s.id=f.rowid WHERE saved_fts MATCH ? AND s.uid=? "
                    "ORDER BY s.ts DESC LIMIT ?", (f'"{q}"', uid, limit))
                rows = [dict(r) for r in await cur.fetchall()]
                if rows:
                    return rows
            except Exception:                                  # noqa: BLE001
                pass
        cur = await self._conn.execute(
            "SELECT chat_id,msg_id,sender,text,ts FROM saved WHERE uid=? AND text LIKE ? "
            "ORDER BY ts DESC LIMIT ?",
            (uid, f"%{q}%", limit),
        )
        return [dict(r) for r in await cur.fetchall()]

    # ---------- حذف کامل داده‌های یک کاربر (GDPR) ----------
    async def purge_user(self, uid: int) -> dict[str, int]:
        """همه‌ی ردیف‌های مربوط به یک کاربر را پاک می‌کند و تعدادشان را برمی‌گرداند."""
        assert self._conn
        tables = {
            "accounts": "uid", "settings": "uid", "saved": "uid",
            "reminders": "uid", "blacklist": "uid", "scores": "uid",
            "group_cfg": "uid", "profile_snap": "uid", "audit": "uid",
            "fed_bans": "uid", "users": "uid",
        }
        out: dict[str, int] = {}
        for table, col in tables.items():
            try:
                cur = await self._conn.execute(
                    f"DELETE FROM {table} WHERE {col}=?", (uid,))
                out[table] = cur.rowcount or 0
            except Exception:                                  # noqa: BLE001
                continue
        # ایندکس جستجوی متنی هم پاک شود (اگر جدول سایه دارد)
        for sql in ("DELETE FROM saved_fts WHERE rowid NOT IN (SELECT id FROM saved)",
                    "INSERT INTO saved_fts(saved_fts) VALUES('rebuild')"):
            try:
                await self._conn.execute(sql)
            except Exception:                                  # noqa: BLE001
                pass
        await self._conn.commit()
        return out

    # ---------- آرشیو: خواندن برای خروجی و جستجوی معنایی ----------
    async def recent_msgs(self, uid: int, limit: int = 500) -> list[dict[str, Any]]:
        assert self._conn
        cur = await self._conn.execute(
            "SELECT chat_id,msg_id,sender,text,ts FROM saved WHERE uid=? "
            "ORDER BY ts DESC LIMIT ?", (uid, limit))
        return [dict(r) for r in await cur.fetchall()]

    async def chat_msgs(self, uid: int, chat_id: int,
                        limit: int = 500) -> list[dict[str, Any]]:
        assert self._conn
        cur = await self._conn.execute(
            "SELECT chat_id,msg_id,sender,text,ts FROM saved WHERE uid=? AND chat_id=? "
            "ORDER BY ts DESC LIMIT ?", (uid, chat_id, limit))
        return [dict(r) for r in await cur.fetchall()]

    # ---------- یادآور ----------
    async def add_reminder(self, uid: int, chat_id: int, text: str, run_at: float) -> int:
        assert self._conn
        cur = await self._conn.execute(
            "INSERT INTO reminders(uid,chat_id,text,run_at) VALUES(?,?,?,?)",
            (uid, chat_id, text, run_at),
        )
        await self._conn.commit()
        return int(cur.lastrowid or 0)

    async def due_reminders(self, now: float | None = None) -> list[dict[str, Any]]:
        assert self._conn
        now = now or time.time()
        cur = await self._conn.execute(
            "SELECT * FROM reminders WHERE done=0 AND run_at<=?", (now,)
        )
        return [dict(r) for r in await cur.fetchall()]

    async def mark_reminder_done(self, rid: int) -> None:
        assert self._conn
        await self._conn.execute("UPDATE reminders SET done=1 WHERE id=?", (rid,))
        await self._conn.commit()

    # ---------- بلک‌لیست ----------
    async def toggle_blacklist(self, uid: int, chat_id: int) -> bool:
        assert self._conn
        cur = await self._conn.execute(
            "SELECT 1 FROM blacklist WHERE uid=? AND chat_id=?", (uid, chat_id)
        )
        if await cur.fetchone():
            await self._conn.execute(
                "DELETE FROM blacklist WHERE uid=? AND chat_id=?", (uid, chat_id)
            )
            on = False
        else:
            await self._conn.execute(
                "INSERT INTO blacklist(uid,chat_id) VALUES(?,?)", (uid, chat_id)
            )
            on = True
        await self._conn.commit()
        return on

    async def is_blacklisted(self, uid: int, chat_id: int) -> bool:
        assert self._conn
        cur = await self._conn.execute(
            "SELECT 1 FROM blacklist WHERE uid=? AND chat_id=?", (uid, chat_id)
        )
        return bool(await cur.fetchone())

    # ---------- اخطار ----------
    async def add_warn(self, chat_id: int, user_id: int) -> int:
        assert self._conn
        await self._conn.execute(
            "INSERT INTO warns(chat_id,user_id,count) VALUES(?,?,1) "
            "ON CONFLICT(chat_id,user_id) DO UPDATE SET count=count+1",
            (chat_id, user_id),
        )
        await self._conn.commit()
        cur = await self._conn.execute(
            "SELECT count FROM warns WHERE chat_id=? AND user_id=?", (chat_id, user_id)
        )
        row = await cur.fetchone()
        return int(row["count"]) if row else 1

    async def reset_warn(self, chat_id: int, user_id: int) -> None:
        assert self._conn
        await self._conn.execute(
            "DELETE FROM warns WHERE chat_id=? AND user_id=?", (chat_id, user_id)
        )
        await self._conn.commit()

    # ---------- آمار بازی ----------
    async def record_score(self, uid: int, game: str, result: str,
                           best: int | None = None) -> None:
        assert self._conn
        col = {"win": "wins", "loss": "losses", "draw": "draws"}.get(result, "draws")
        await self._conn.execute(
            "INSERT INTO scores(uid,game) VALUES(?,?) ON CONFLICT(uid,game) DO NOTHING",
            (uid, game),
        )
        await self._conn.execute(
            f"UPDATE scores SET {col}={col}+1, best=COALESCE(?, best) WHERE uid=? AND game=?",
            (best, uid, game),
        )
        await self._conn.commit()

    async def my_scores(self, uid: int) -> list[dict[str, Any]]:
        assert self._conn
        cur = await self._conn.execute("SELECT * FROM scores WHERE uid=?", (uid,))
        return [dict(r) for r in await cur.fetchall()]

    # ---------- تنظیمات گروه ----------
    async def group_cfg(self, uid: int, chat_id: int) -> dict[str, Any]:
        assert self._conn
        cur = await self._conn.execute(
            "SELECT key,value FROM group_cfg WHERE uid=? AND chat_id=?", (uid, chat_id))
        out: dict[str, Any] = {}
        for row in await cur.fetchall():
            try:
                out[row["key"]] = json.loads(row["value"])
            except json.JSONDecodeError:
                out[row["key"]] = row["value"]
        return out

    async def set_group_cfg(self, uid: int, chat_id: int, key: str, value: Any) -> None:
        assert self._conn
        await self._conn.execute(
            "INSERT INTO group_cfg(uid,chat_id,key,value) VALUES(?,?,?,?) "
            "ON CONFLICT(uid,chat_id,key) DO UPDATE SET value=excluded.value",
            (uid, chat_id, key, json.dumps(value, ensure_ascii=False)))
        await self._conn.commit()

    async def all_group_chats(self, uid: int) -> list[int]:
        assert self._conn
        cur = await self._conn.execute(
            "SELECT DISTINCT chat_id FROM group_cfg WHERE uid=?", (uid,))
        return [int(r["chat_id"]) for r in await cur.fetchall()]

    # ---------- بن فدرالی ----------
    async def fed_ban(self, uid: int, user_id: int, reason: str = "") -> None:
        assert self._conn
        await self._conn.execute(
            "INSERT INTO fed_bans(uid,user_id,reason) VALUES(?,?,?) "
            "ON CONFLICT(uid,user_id) DO UPDATE SET reason=excluded.reason",
            (uid, user_id, reason))
        await self._conn.commit()

    async def fed_unban(self, uid: int, user_id: int) -> None:
        assert self._conn
        await self._conn.execute(
            "DELETE FROM fed_bans WHERE uid=? AND user_id=?", (uid, user_id))
        await self._conn.commit()

    async def fed_is_banned(self, uid: int, user_id: int) -> bool:
        assert self._conn
        cur = await self._conn.execute(
            "SELECT 1 FROM fed_bans WHERE uid=? AND user_id=?", (uid, user_id))
        return bool(await cur.fetchone())

    async def fed_list(self, uid: int, limit: int = 30) -> list[dict[str, Any]]:
        assert self._conn
        cur = await self._conn.execute(
            "SELECT user_id, reason, ts FROM fed_bans WHERE uid=? "
            "ORDER BY ts DESC LIMIT ?", (uid, limit))
        return [dict(r) for r in await cur.fetchall()]

    # ---------- اسنپ‌شات پروفایل ----------
    async def save_profile_snap(self, uid: int, data: dict[str, Any]) -> None:
        assert self._conn
        await self._conn.execute(
            "INSERT INTO profile_snap(uid,data) VALUES(?,?) "
            "ON CONFLICT(uid) DO UPDATE SET data=excluded.data, ts=strftime('%s','now')",
            (uid, json.dumps(data, ensure_ascii=False)))
        await self._conn.commit()

    async def get_profile_snap(self, uid: int) -> dict[str, Any] | None:
        assert self._conn
        cur = await self._conn.execute("SELECT data FROM profile_snap WHERE uid=?", (uid,))
        row = await cur.fetchone()
        return json.loads(row["data"]) if row else None

    async def audit(self, uid: int, action: str, detail: str = "") -> None:
        assert self._conn
        await self._conn.execute(
            "INSERT INTO audit(uid,action,detail) VALUES(?,?,?)", (uid, action, detail)
        )
        await self._conn.commit()


db = DB("matin.db")


async def init_db(path: str) -> DB:
    """همان شیء singleton را پیکربندی می‌کند تا همه‌ی importها معتبر بمانند."""
    db.path = path
    await db.init()
    return db

```


## `core/crypto.py`  (1886 بایت)

```python
# -*- coding: utf-8 -*-
"""گاوصندوق session — رمزنگاری AES-256-GCM با کلید مشتق‌شده از راز سرور + آی‌دی کاربر.

نکته امنیتی: کلید از VAULT_SECRET سرور مشتق می‌شود (HKDF). یعنی session روی دیسک
به‌صورت خام نیست، ولی سرور می‌تواند بازش کند. اگر می‌خواهی zero-knowledge باشد،
VAULT_SECRET را با رمز کاربر جایگزین کن (تابع seal_with_passphrase).
"""
from __future__ import annotations

import base64
import os

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

SALT = b"matin-vault-v1"


def _derive(secret: str, uid: int | str) -> bytes:
    return HKDF(
        algorithm=hashes.SHA256(), length=32, salt=SALT, info=str(uid).encode()
    ).derive(secret.encode())


def seal(plain: str, uid: int, secret: str) -> bytes:
    """رمزنگاری session برای ذخیره در دیتابیس."""
    nonce = os.urandom(12)
    ct = AESGCM(_derive(secret, uid)).encrypt(nonce, plain.encode(), str(uid).encode())
    return nonce + ct


def unseal(blob: bytes, uid: int, secret: str) -> str:
    """رمزگشایی session (خطای InvalidTag یعنی کلید اشتباه/دستکاری)."""
    nonce, ct = blob[:12], blob[12:]
    return AESGCM(_derive(secret, uid)).decrypt(nonce, ct, str(uid).encode()).decode()


def seal_with_passphrase(plain: str, uid: int, passphrase: str) -> bytes:
    """حالت zero-knowledge: کلید فقط از رمز خود کاربر ساخته می‌شود."""
    return seal(plain, uid, passphrase)


def to_b64(blob: bytes) -> str:
    return base64.b64encode(blob).decode()


def from_b64(s: str) -> bytes:
    return base64.b64decode(s.encode())

```


## `core/settings.py`  (5459 بایت)

```python
# -*- coding: utf-8 -*-
"""تنظیمات شخصی‌سازی‌پذیر برای هر کاربر (زمان، سرعت، شدت، ظاهر).

هر مقداری که «قابل تنظیم» است اینجا تعریف می‌شود تا هم در ربات دکمه داشته باشد
و هم در یوزربات با تنظیمات هر اکانت اجرا شود.
"""
from __future__ import annotations

from typing import Any

from core.db import db

# ساختار: کلید خام -> (مقدار پیش‌فرض، برچسب فارسی، حداقل، حداکثر، واحد، گام)
FIELDS: dict[str, tuple[Any, str, Any, Any, str, Any]] = {
    # ── تایپینگ (A) ───────────────────────────────
    "typing.cps": (12, "سرعت تایپ", 2, 40, "حرف/ثانیه", 2),
    "typing.interval_ms": (900, "فاصله ادیت", 800, 4000, "میلی‌ثانیه", 100),
    "typing.cursor": ("▌", "نشانگر مکان‌نما", None, None, "", None),
    "typing.jitter": (0.30, "تصادفی‌سازی (انسانی‌تر)", 0.0, 1.0, "", 0.1),
    "typing.keep_cursor": (False, "مکان‌نما بماند؟", None, None, "", None),
    # ── کلمه‌به‌کلمه ──────────────────────────────
    "words.delay_ms": (1800, "فاصله بین کلمه‌ها", 600, 10000, "میلی‌ثانیه", 200),
    "words.typing": (True, "نشان دادن «در حال نوشتن» قبل از هر کلمه", None, None, "", None),
    # ── اکشن‌های جعلی ─────────────────────────────
    "fake.duration": (60, "مدت پیش‌فرض اکشن جعلی", 5, 1800, "ثانیه", 5),
    "fake.tick_ms": (4500, "فاصله بازفرست اکشن", 3000, 8000, "میلی‌ثانیه", 500),
    # ── استایل/متن ────────────────────────────────
    "text.emoji_mode": ("both", "حالت ایموجی‌گذاری", None, None, "", None),
    "text.emoji_density": (0.35, "شدت ایموجی", 0.05, 1.0, "", 0.05),
    "text.lang": ("fa", "زبان مقصد ترجمه", None, None, "", None),
    "text.style": ("formal", "سبک بازنویسی", None, None, "", None),
    # ── پروفایل (C) ───────────────────────────────
    "profile.rotate_min": (60, "چرخش عکس پروفایل", 5, 1440, "دقیقه", 5),
    "profile.clock": (False, "ساعت روی عکس پروفایل", None, None, "", None),
    "profile.bio": ("🕒 {time} | {weekday} | متین", "قالب بیوی پویا", None, None, "", None),
    "profile.name": ("{name}", "قالب نام", None, None, "", None),
    "profile.story_daily": (False, "استوری خودکار روزانه", None, None, "", None),
    # ── عمومی ─────────────────────────────────────
    "general.autosave": (True, "ذخیره خودکار پیام‌ها برای جستجو", None, None, "", None),
    "general.blacklist_only": (False, "فقط چت‌های مجاز", None, None, "", None),
    "general.captcha_ttl": (90, "مهلت کپچای ورودی", 20, 300, "ثانیه", 10),
}

BOOL_KEYS = [k for k, v in FIELDS.items() if isinstance(v[0], bool)]


def defaults() -> dict[str, Any]:
    return {k: v[0] for k, v in FIELDS.items()}


async def load(uid: int) -> dict[str, Any]:
    """تنظیمات کاربر = پیش‌فرض + تغییرات ذخیره‌شده."""
    out = defaults()
    out.update(await db.get_settings(uid))
    return out


async def set_value(uid: int, key: str, value: Any) -> Any:
    """مقدار را با اعتبارسنجی ذخیره می‌کند و مقدار نهایی را برمی‌گرداند."""
    if key not in FIELDS:
        raise KeyError(key)
    default, _label, lo, hi, _unit, _step = FIELDS[key]
    if isinstance(default, bool):
        value = bool(value)
    elif isinstance(default, int):
        value = int(value)
        if lo is not None:
            value = max(int(lo), min(int(hi), value))
    elif isinstance(default, float):
        value = float(value)
        if lo is not None:
            value = max(float(lo), min(float(hi), value))
    await db.set_setting(uid, key, value)
    return value


async def bump(uid: int, key: str, direction: int = 1) -> Any:
    """برای دکمه‌های +/- : مقدار را یک گام جلو/عقب می‌برد."""
    cur = (await load(uid))[key]
    default, _l, lo, hi, _u, step = FIELDS[key]
    if isinstance(default, bool):
        return await set_value(uid, key, not cur)
    if isinstance(default, str):
        raise ValueError(f"«{key}» مقدار متنی است و با +/- تغییر نمی‌کند")
    step = step or 1
    return await set_value(uid, key, round(float(cur) + direction * float(step), 4))


def label(key: str, value: Any) -> str:
    """نمایش خوانا: «سرعت تایپ: ۱۲ حرف/ثانیه»."""
    _d, lbl, _lo, _hi, unit, _s = FIELDS[key]
    if isinstance(value, bool):
        return f"{'✅' if value else '❌'} {lbl}"
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return f"{lbl}: {value} {unit}".strip()

```


## `core/accounts.py`  (7660 بایت)

```python
# -*- coding: utf-8 -*-
"""مدیریت اتصال اکانت‌ها: شماره → کد → رمز دومرحله‌ای → session رمزنگاری‌شده."""
from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any

from telethon import TelegramClient
from telethon.errors import (AuthKeyUnregisteredError, FloodWaitError,
                             PhoneCodeInvalidError, SessionPasswordNeededError)
from telethon.sessions import StringSession

from config import cfg
from core.crypto import seal, unseal
from core.db import db

log = logging.getLogger("matin.accounts")


def mask_phone(phone: str) -> str:
    p = phone.strip()
    if len(p) <= 7:
        return p
    return f"{p[:5]}{'•' * (len(p) - 7)}{p[-2:]}"


@dataclass
class Pending:
    client: TelegramClient
    phone: str
    code_hash: str = ""
    need_password: bool = False
    extra: dict[str, Any] = field(default_factory=dict)


class AccountManager:
    """هر کاربر حداکثر یک اکانت متصل دارد (قابل توسعه به چند اکانت)."""

    def __init__(self) -> None:
        self.pending: dict[int, Pending] = {}
        self.workers: dict[int, Any] = {}

    # ── مرحله ۱: شماره ───────────────────────────────────────────────────────
    async def begin(self, uid: int, phone: str) -> tuple[bool, str]:
        if not (cfg.api_id and cfg.api_hash):
            return False, "❌ API_ID / API_HASH تنظیم نشده است."
        client = TelegramClient(StringSession(), cfg.api_id, cfg.api_hash)
        try:
            await client.connect()
            sent = await client.send_code_request(phone)
        except FloodWaitError as e:
            await client.disconnect()
            return False, f"⏳ تلگرام محدودم کرد؛ {e.seconds} ثانیه صبر کن."
        except Exception as e:                                   # noqa: BLE001
            await client.disconnect()
            return False, f"❌ خطا در ارسال کد: {type(e).__name__}"
        self.pending[uid] = Pending(client=client, phone=phone,
                                    code_hash=sent.phone_code_hash)
        return True, "📩 کد ورود به تلگرام همان شماره فرستاده شد.\nکد را با عدد انگلیسی بفرست:"

    # ── مرحله ۲: کد ─────────────────────────────────────────────────────────
    async def submit_code(self, uid: int, code: str) -> tuple[bool, str, str]:
        """برمی‌گرداند: (موفق, پیام, وضعیت) — وضعیت: ok | password | error"""
        p = self.pending.get(uid)
        if not p:
            return False, "جلسه‌ی ورود پیدا نشد. دوباره /start را بزن.", "error"
        code = code.strip().replace(" ", "").translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789"))
        try:
            await p.client.sign_in(phone=p.phone, code=code, phone_code_hash=p.code_hash)
        except SessionPasswordNeededError:
            p.need_password = True
            return True, "🔐 رمز دومرحله‌ای (Two-Step) را بفرست:", "password"
        except PhoneCodeInvalidError:
            return False, "❌ کد اشتباه است. دوباره بفرست.", "error"
        except FloodWaitError as e:
            return False, f"⏳ {e.seconds} ثانیه صبر کن.", "error"
        except Exception as e:                                    # noqa: BLE001
            return False, f"❌ خطا: {type(e).__name__}", "error"
        return await self._finish(uid)

    # ── مرحله ۳: رمز دو مرحله‌ای ────────────────────────────────────────────
    async def submit_password(self, uid: int, password: str) -> tuple[bool, str, str]:
        p = self.pending.get(uid)
        if not p:
            return False, "جلسه‌ی ورود پیدا نشد.", "error"
        try:
            await p.client.sign_in(password=password)
        except Exception as e:                                    # noqa: BLE001
            return False, f"❌ رمز پذیرفته نشد ({type(e).__name__})", "error"
        return await self._finish(uid)

    # ── ذخیره و راه‌اندازی ──────────────────────────────────────────────────
    async def _finish(self, uid: int) -> tuple[bool, str, str]:
        p = self.pending.pop(uid, None)
        if not p:
            return False, "جلسه پیدا نشد.", "error"
        client = p.client
        try:
            me = await client.get_me()
            session_str = client.session.save()
            await db.save_account(uid, me.id, me.username or "",
                                  mask_phone(p.phone), seal(session_str, uid, cfg.vault_secret))
            await db.audit(uid, "account.connect", f"@{me.username}")
            await client.disconnect()
        except Exception as e:                                    # noqa: BLE001
            log.exception("finish failed")
            return False, f"❌ خطا در ذخیره: {type(e).__name__}", "error"
        started, msg = await self.load(uid)
        return True, (f"✅ اکانت @{me.username or me.id} وصل شد!\n" + msg), "ok"

    async def load(self, uid: int) -> tuple[bool, str]:
        """session را باز می‌کند و ورکر اکانت را بالا می‌آورد."""
        row = await db.get_account(uid)
        if not row or not row.get("session_enc"):
            return False, "اکانتی ذخیره نشده."
        if uid in self.workers:
            return True, "از قبل فعال است."
        try:
            session_str = unseal(row["session_enc"], uid, cfg.vault_secret)
        except Exception:                                          # noqa: BLE001
            await db.set_account_status(uid, "revoked")
            return False, "🔒 session قابل بازگشایی نیست (کلید عوض شده؟)."
        from userbot.worker import AccountWorker
        worker = AccountWorker(uid=uid, session_str=session_str)
        ok, msg = await worker.start()
        if not ok:
            await db.set_account_status(uid, "banned")
            return False, msg
        self.workers[uid] = worker
        return True, "🤖 ابزارها روی اکانتت فعال شد."

    async def stop(self, uid: int) -> bool:
        w = self.workers.pop(uid, None)
        if w:
            await w.stop()
            return True
        return False

    async def disconnect(self, uid: int) -> None:
        await self.stop(uid)
        await db.drop_account(uid)

    def worker(self, uid: int) -> Any | None:
        return self.workers.get(uid)

    async def start_all(self) -> int:
        """در استارتاپ، اکانت‌های فعال همه‌ی کاربران را بالا می‌آورد."""
        n = 0
        if not db._conn:
            return 0
        cur = await db._conn.execute(
            "SELECT uid FROM accounts WHERE status='active' AND session_enc IS NOT NULL")
        for row in await cur.fetchall():
            ok, _ = await self.load(int(row["uid"]))
            n += 1 if ok else 0
        return n


manager = AccountManager()

```


## `core/gimmicks.py`  (16083 بایت)

```python
# -*- coding: utf-8 -*-
"""موتور گیمیک متین — قلب پروژه.

سه چیز اینجا درست پیاده شده و تست دارد:
 1) تایپینگ جعلی / اکشن‌های جعلی (۱۸ اکشن MTProto) با مدت دلخواه
 2) «تایپ‌کن»: متن آرام‌آرام با ویرایش همان پیام (بدون اسپم، بدون FloodWait)
 3) «کلمه‌به‌کلمه»: هر کلمه یک پیام جدا با مکث قابل تنظیم

نکته کلیدی که در نسخه‌های بد رعایت نمی‌شود:
 تلگرام برای هر پیام فقط چند ویرایش در ثانیه اجازه می‌دهد؛ اگر کاراکتر‌به‌کاراکتر
 ادیت کنی، بعد از ۲۰ ادیت FloodWait می‌گیری. راه‌حل: interval >= 0.8s و در هر ادیت
 به اندازه‌ی «cps × interval» کاراکتر جلو برو. نتیجه: همان حس تایپ آرام، بدون بن.
"""
from __future__ import annotations

import asyncio
import math
import random
import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Callable, Iterable, Sequence

from telethon.errors import FloodWaitError
from telethon.tl.functions.messages import SetTypingRequest
from telethon.tl.types import (
    SendMessageCancelAction,
    SendMessageChooseContactAction,
    SendMessageChooseStickerAction,
    SendMessageGamePlayAction,
    SendMessageGeoLocationAction,
    SendMessageHistoryImportAction,
    SendMessageRecordAudioAction,
    SendMessageRecordRoundAction,
    SendMessageRecordVideoAction,
    SendMessageTypingAction,
    SendMessageUploadDocumentAction,
    SendMessageUploadPhotoAction,
    SendMessageUploadVideoAction,
    SpeakingInGroupCallAction,
)

# ── نگاشت نام فارسی/انگلیسی اکشن‌ها ───────────────────────────────────────────
ACTION_FACTORY: dict[str, Callable[[], Any]] = {
    "typing": SendMessageTypingAction,
    "voice": SendMessageRecordAudioAction,
    "record-audio": SendMessageRecordAudioAction,
    "video": SendMessageRecordVideoAction,
    "round": SendMessageRecordRoundAction,
    "photo": SendMessageUploadPhotoAction,
    "upload-photo": SendMessageUploadPhotoAction,
    "video-upload": SendMessageUploadVideoAction,
    "document": SendMessageUploadDocumentAction,
    "sticker": SendMessageChooseStickerAction,
    "location": SendMessageGeoLocationAction,
    "contact": SendMessageChooseContactAction,
    "game": SendMessageGamePlayAction,
    "speaking": SpeakingInGroupCallAction,
    "import": SendMessageHistoryImportAction,
    "cancel": SendMessageCancelAction,
}

ACTION_LABELS: dict[str, str] = {
    "typing": "در حال نوشتن…", "voice": "در حال ضبط صدا…", "video": "در حال ضبط ویدیو…",
    "round": "در حال ضبط ویدیو گرد…", "photo": "در حال ارسال عکس…",
    "video-upload": "در حال ارسال ویدیو…", "document": "در حال ارسال فایل…",
    "sticker": "در حال انتخاب استیکر…", "location": "در حال انتخاب موقعیت…",
    "contact": "در حال انتخاب مخاطب…", "game": "در حال بازی…",
    "speaking": "در حال صحبت در ویس‌چت…", "import": "در حال ایمپورت تاریخچه…",
}

MIN_EDIT_INTERVAL = 0.8      # سقف تلگرام: ~۱ ویرایش در ثانیه برای هر پیام
MAX_SECONDS = 1800           # سقف ۳۰ دقیقه برای هر گیمیک


class GimmickBusy(RuntimeError):
    """در این چت یک گیمیک فعال است یا سقف اکانت پر شده."""


@dataclass
class Job:
    id: str
    chat_id: int
    name: str
    started: float
    task: asyncio.Task | None = None
    cancelled: bool = False
    meta: dict[str, Any] = field(default_factory=dict)

    def cancel(self) -> None:
        self.cancelled = True
        if self.task and not self.task.done():
            self.task.cancel()


@dataclass
class Trace:
    """برای تست: زمان‌بندی واقعی هر عملیات را ثبت می‌کند."""
    t0: float = field(default_factory=time.monotonic)
    events: list[tuple[float, str, str]] = field(default_factory=list)

    def add(self, kind: str, payload: str = "") -> None:
        self.events.append((round(time.monotonic() - self.t0, 3), kind, payload))


class GimmickEngine:
    """یک نمونه برای هر اکانت متصل."""

    MAX_PER_CHAT = 1
    MAX_PER_ACCOUNT = 3

    def __init__(self, client: Any, account_id: int, settings: dict[str, Any] | None = None,
                 trace: Trace | None = None) -> None:
        self.client = client
        self.account_id = account_id
        self.s = settings or {}
        self.jobs: dict[str, Job] = {}
        self.trace = trace

    # ── لایه انتقال (در تست‌ها override می‌شود) ──────────────────────────────
    async def _send(self, chat: Any, text: str, **kw: Any) -> Any:
        return await self.client.send_message(chat, text, **kw)

    async def _edit(self, msg: Any, text: str) -> Any:
        return await msg.edit(text)

    async def _delete(self, msg: Any) -> None:
        await msg.delete()

    async def _action(self, chat: Any, action: Any) -> None:
        await self.client(SetTypingRequest(peer=chat, action=action))

    # ── مدیریت جاب‌ها ────────────────────────────────────────────────────────
    def _guard(self, chat_id: int, name: str) -> None:
        active = [j for j in self.jobs.values()
                  if j.chat_id == chat_id and j.task and not j.task.done()]
        if len(active) >= self.MAX_PER_CHAT:
            raise GimmickBusy("در این چت یک گیمیک فعال است؛ اول `.خاموش` بزن.")
        if len([j for j in self.jobs.values() if j.task and not j.task.done()]) >= self.MAX_PER_ACCOUNT:
            raise GimmickBusy("سقف گیمیک‌های هم‌زمان اکانت پر است.")

    def _spawn(self, chat_id: int, name: str, coro: Any) -> Job:
        job = Job(id=uuid.uuid4().hex[:8], chat_id=chat_id, name=name, started=time.time())
        job.task = asyncio.create_task(coro, name=f"gimmick:{name}:{job.id}")
        self.jobs[job.id] = job
        job.task.add_done_callback(lambda _t: self.jobs.pop(job.id, None))
        return job

    def stop(self, chat_id: int | None = None) -> int:
        """لغو گیمیک یک چت یا همه. تعداد لغوشده‌ها را برمی‌گرداند."""
        n = 0
        for job in list(self.jobs.values()):
            if chat_id is None or job.chat_id == chat_id:
                job.cancel()
                n += 1
        return n

    def status(self) -> list[dict[str, Any]]:
        return [
            {"id": j.id, "name": j.name, "chat_id": j.chat_id,
             "elapsed": round(time.time() - j.started)}
            for j in self.jobs.values() if j.task and not j.task.done()
        ]

    # ── ۱) اکشن جعلی ─────────────────────────────────────────────────────────
    async def fake_action(self, chat: Any, action: str = "typing",
                          seconds: int | None = None, tick_ms: int | None = None,
                          chat_id: int | None = None) -> Job:
        """نمایش «در حال …» برای مدت دلخواه، بدون ارسال هیچ پیامی."""
        seconds = min(int(seconds or self.s.get("fake.duration", 60)), MAX_SECONDS)
        tick = max(3.0, (tick_ms or self.s.get("fake.tick_ms", 4500)) / 1000)
        cid = chat_id if chat_id is not None else self._chat_id(chat)
        self._guard(cid, "fake_action")
        if action not in ACTION_FACTORY:
            action = "typing"

        async def runner() -> None:
            end = time.monotonic() + seconds
            p = 0
            try:
                while time.monotonic() < end:
                    if action == "import":
                        p = min(100, p + 7)
                        act = SendMessageHistoryImportAction(progress=p)
                    else:
                        act = ACTION_FACTORY[action]()
                    await self._action(chat, act)
                    self._log("action", action)
                    if action == "cancel":
                        return
                    await asyncio.sleep(tick * random.uniform(0.9, 1.1))
            except FloodWaitError as e:
                await asyncio.sleep(min(e.seconds, 60))
            except asyncio.CancelledError:
                pass
            finally:
                try:
                    await self._action(chat, SendMessageCancelAction())
                except Exception:
                    pass

        return self._spawn(cid, f"fake:{action}", runner())

    # ── ۲) تایپینگ آرام (ماشین‌تحریر) ──────────────────────────────────────────
    async def typewriter(self, chat: Any, text: str, cps: int | None = None,
                         interval_ms: int | None = None, cursor: str | None = None,
                         jitter: float | None = None, chat_id: int | None = None,
                         keep_cursor: bool | None = None) -> Job:
        """متن را «آرام‌آرام» با ویرایش همان پیام می‌نویسد.

        سرعت هدف: cps حرف در ثانیه. فاصله ادیت هرگز < 0.8s نمی‌شود تا FloodWait نگیریم،
        پس در هر ادیت چند کاراکتر جلو می‌رویم.
        """
        cps = int(cps or self.s.get("typing.cps", 12))
        interval = max(MIN_EDIT_INTERVAL, (interval_ms or self.s.get("typing.interval_ms", 900)) / 1000)
        cursor = self.s.get("typing.cursor", "▌") if cursor is None else cursor
        jitter = self.s.get("typing.jitter", 0.3) if jitter is None else jitter
        keep_cursor = self.s.get("typing.keep_cursor", False) if keep_cursor is None else keep_cursor
        cid = chat_id if chat_id is not None else self._chat_id(chat)
        self._guard(cid, "typewriter")

        async def runner() -> None:
            msg = None
            try:
                await self._action(chat, SendMessageTypingAction())
                msg = await self._send(chat, cursor or "…")
                step = max(1, math.ceil(cps * interval))
                idx = 0
                while idx < len(text):
                    idx = min(len(text), idx + step)
                    shown = text[:idx] + (cursor or "")
                    await self._edit_safe(msg, shown)
                    self._log("edit", text[:idx])
                    if idx < len(text):
                        await asyncio.sleep(interval * (1 + random.uniform(-jitter, jitter)))
                final = text + (cursor if keep_cursor else "")
                await self._edit_safe(msg, final)
                self._log("done", text)
            except asyncio.CancelledError:
                if msg is not None:
                    # در لغو، متن کامل را بگذار تا نیمه‌کاره نماند
                    with_exc = getattr(runner, "_last", None)
                    try:
                        await self._edit_safe(msg, "❌ لغو شد")
                    except Exception:
                        pass
                raise
            finally:
                try:
                    await self._action(chat, SendMessageCancelAction())
                except Exception:
                    pass

        return self._spawn(cid, "typewriter", runner())

    # ── ۳) کلمه‌به‌کلمه ───────────────────────────────────────────────────────
    async def word_by_word(self, chat: Any, text: str, delay_ms: int | None = None,
                           typing: bool | None = None, chat_id: int | None = None) -> Job:
        """هر کلمه یک پیام جدا، با مکث قابل تنظیم (پیش‌فرض ۱.۸ ثانیه)."""
        delay = max(0.6, (delay_ms or self.s.get("words.delay_ms", 1800)) / 1000)
        typing = self.s.get("words.typing", True) if typing is None else typing
        words = [w for w in text.split() if w]
        cid = chat_id if chat_id is not None else self._chat_id(chat)
        self._guard(cid, "word_by_word")

        async def runner() -> None:
            try:
                for i, word in enumerate(words):
                    if typing:
                        await self._action(chat, SendMessageTypingAction())
                        await asyncio.sleep(min(0.7, delay * 0.4))
                    await self._send(chat, word)
                    self._log("word", word)
                    if i < len(words) - 1:
                        await asyncio.sleep(delay * random.uniform(0.9, 1.15))
            finally:
                try:
                    await self._action(chat, SendMessageCancelAction())
                except Exception:
                    pass

        return self._spawn(cid, "word_by_word", runner())

    # ── ۴) چند چت هم‌زمان ─────────────────────────────────────────────────────
    async def multitype(self, chats: Sequence[Any], seconds: int = 60,
                        action: str = "typing") -> list[Job]:
        jobs = []
        for chat in chats:
            try:
                jobs.append(await self.fake_action(chat, action, seconds))
            except GimmickBusy:
                continue
        return jobs

    # ── ۵) پیام خودتخریب ──────────────────────────────────────────────────────
    async def selfdestruct(self, chat: Any, text: str, seconds: int = 15,
                           chat_id: int | None = None) -> Job:
        cid = chat_id if chat_id is not None else self._chat_id(chat)
        self._guard(cid, "selfdestruct")

        async def runner() -> None:
            msg = await self._send(chat, f"{text}\n\n🔥 {seconds}s")
            await asyncio.sleep(max(1, seconds))
            try:
                await self._delete(msg)
            except Exception:
                pass

        return self._spawn(cid, "selfdestruct", runner())

    # ── کمکی‌ها ───────────────────────────────────────────────────────────────
    async def _edit_safe(self, msg: Any, text: str) -> None:
        for attempt in range(3):
            try:
                await self._edit(msg, text)
                return
            except FloodWaitError as e:
                self._log("floodwait", str(e.seconds))
                await asyncio.sleep(min(e.seconds, 30))
            except asyncio.CancelledError:
                raise
            except Exception:
                if attempt == 2:
                    raise
                await asyncio.sleep(0.5)

    @staticmethod
    def _chat_id(chat: Any) -> int:
        if isinstance(chat, int):
            return chat
        cid = getattr(chat, "id", None)
        if cid is None:
            cid = getattr(chat, "chat_id", None)
        return int(cid or 0)

    def _log(self, kind: str, payload: str) -> None:
        if self.trace is not None:
            self.trace.add(kind, payload)

```


## `core/games/__init__.py`  (19126 بایت)

```python
# -*- coding: utf-8 -*-
"""موتور بازی‌های متین — ایزوله، تست‌پذیر و مستقل از UI.

طراحی: هر بازی یک کلاس با سه متد است
    new(...)    → وضعیت اولیه
    render(g)   → (متن, دکمه‌ها)   [دکمه‌ها: list[list[(label, payload)]]]
    move(g,uid,payload) → (ok, پیام)

همین اینترفیس هم در ربات (aiogram) و هم در یوزربات (Telethon) استفاده می‌شود،
پس بازی‌ها یک بار نوشته می‌شوند و همه‌جا یکسان کار می‌کنند.
"""
from __future__ import annotations

import random
import re
import uuid
from dataclasses import dataclass, field
from typing import Any, Callable

ZWNJ = "\u200c"
EMPTY, X, O = 0, 1, 2
SYM = {EMPTY: "⬜", X: "❌", O: "⭕"}


@dataclass
class Game:
    key: str
    kind: str
    chat_key: str
    owner: int
    players: list[int] = field(default_factory=list)
    state: dict[str, Any] = field(default_factory=dict)
    finished: bool = False
    result: str = ""            # "win" | "loss" | "draw"

    @property
    def turn_uid(self) -> int | None:
        t = self.state.get("turn")
        return t if isinstance(t, int) else None


class GameBase:
    kind = "base"
    title = "بازی"
    min_players = 1
    max_players = 2

    def new(self, chat_key: str, owner: int, **opts: Any) -> Game:  # pragma: no cover
        raise NotImplementedError

    def render(self, g: Game) -> tuple[str, list[list[tuple[str, str]]]]:  # pragma: no cover
        raise NotImplementedError

    def move(self, g: Game, uid: int, payload: str) -> tuple[bool, str]:  # pragma: no cover
        raise NotImplementedError

    # کمکی
    @staticmethod
    def new_key() -> str:
        return uuid.uuid4().hex[:10]


# ─────────────────────────────────────────────────────────────────────────────
#  دوز (TicTacToe) — تک‌نفره با ربات (۳ سختی) یا دو نفره در گروه/چت
# ─────────────────────────────────────────────────────────────────────────────
WINS = ((0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6),
        (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6))


def _winner(board: list[int]) -> int:
    for a, b, c in WINS:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a]
    return 0


def _full(board: list[int]) -> bool:
    return all(board)


def _minimax(board: list[int], me: int, turn: int, depth: int = 0) -> int:
    w = _winner(board)
    if w == me:
        return 10 - depth
    if w and w != me:
        return depth - 10
    if _full(board):
        return 0
    scores = []
    for i in range(9):
        if board[i] == EMPTY:
            board[i] = turn
            scores.append(_minimax(board, me, O if turn == X else X, depth + 1))
            board[i] = EMPTY
    return max(scores) if turn == me else min(scores)


def best_move(board: list[int], me: int) -> int:
    best, best_score = -1, -999
    for i in range(9):
        if board[i] == EMPTY:
            board[i] = me
            sc = _minimax(board, me, O if me == X else X, 1)
            board[i] = EMPTY
            if sc > best_score:
                best, best_score = i, sc
    return best


class TicTacToe(GameBase):
    kind = "ttt"
    title = "دوز"
    min_players = 1
    max_players = 2

    def new(self, chat_key: str, owner: int, vs_ai: bool = True,
            difficulty: str = "hard", **_: Any) -> Game:
        return Game(
            key=self.new_key(), kind=self.kind, chat_key=chat_key, owner=owner,
            players=[] if not vs_ai else [owner],
            state={"board": [EMPTY] * 9, "turn": X, "vs_ai": vs_ai,
                   "difficulty": difficulty, "marks": {owner: X} if vs_ai else {},
                   "ai_mark": O, "started": not vs_ai and False},
        )

    # ——— کمکی ———
    @staticmethod
    def _mark_of(g: Game, uid: int) -> int:
        return g.state["marks"].get(uid, EMPTY)

    def _ai_turn(self, g: Game) -> None:
        board = g.state["board"]
        diff = g.state.get("difficulty", "hard")
        empties = [i for i in range(9) if board[i] == EMPTY]
        if not empties:
            return
        if diff == "easy":
            cell = random.choice(empties)
        elif diff == "medium":
            cell = best_move(board, O) if random.random() < 0.55 else random.choice(empties)
        else:
            cell = best_move(board, O)
        board[cell] = O

    def _finish_check(self, g: Game) -> str:
        board = g.state["board"]
        w = _winner(board)
        if w:
            g.finished = True
            if g.state["vs_ai"]:
                g.result = "win" if w == X else "loss"
                return "🎉 بردی!" if w == X else "❌ باختی!"
            winner_uid = next((u for u, m in g.state["marks"].items() if m == w), 0)
            g.result = "win"
            return f"🏆 @{winner_uid} برد!" if winner_uid else "🏆 یکی برد!"
        if _full(board):
            g.finished = True
            g.result = "draw"
            return "🤝 مساوی شد!"
        return ""

    # ——— اینترفیس ———
    def render(self, g: Game) -> tuple[str, list[list[tuple[str, str]]]]:
        board = g.state["board"]
        rows: list[list[tuple[str, str]]] = []
        for r in range(3):
            rows.append([(SYM[board[r * 3 + c]], f"ttt:{r * 3 + c}")
                         for c in range(3)])
        if g.finished:
            rows.append([("🔁 بازی جدید", "ttt:new"), ("🏠 منو", "menu:games")])
            return f"{self.title} — {g.result_text if hasattr(g, 'result_text') else ''}".strip(), rows

        if g.state["vs_ai"]:
            who = "نوبت تو (❌)" if g.state["turn"] == X else "نوبت ربات (⭕)…"
        else:
            need = self.max_players - len(g.players)
            if need > 0:
                who = f"منتظر بازیکن دوم… ({len(g.players)}/{self.max_players})"
            else:
                uid = next((u for u, m in g.state["marks"].items()
                            if m == g.state["turn"]), None)
                who = f"نوبت @{uid}" if uid else "نوبت بعدی"
        text = f"🎮 <b>{self.title}</b>\n{who}\n\n❌ = بازیکن ۱ · ⭕ = بازیکن ۲"
        if len(g.players) < self.max_players and not g.state["vs_ai"]:
            rows.append([("✋ من هم بازی می‌کنم", "ttt:join")])
        rows.append([("❌ لغو", "ttt:cancel")])
        return text, rows

    def join(self, g: Game, uid: int) -> tuple[bool, str]:
        if g.state["vs_ai"]:
            return False, "این بازی تک‌نفره است."
        if uid in g.players:
            return False, "تو الان بازیکنی."
        if len(g.players) >= self.max_players:
            return False, "بازی پر است."
        g.players.append(uid)
        g.state["marks"][uid] = X if len(g.players) == 1 else O
        if len(g.players) == self.max_players:
            first = g.players[0]
            g.state["turn"] = g.state["marks"][first]
        return True, "پیوستی!"

    def move(self, g: Game, uid: int, payload: str) -> tuple[bool, str]:
        if g.finished:
            return False, "بازی تمام شده."
        if payload == "join":
            return self.join(g, uid)
        if payload == "cancel":
            g.finished = True
            g.result = "draw"
            return True, "لغو شد."
        if not payload.startswith("ttt:") and not payload.isdigit():
            return False, "حرکت نامعتبر."
        idx = int(payload.replace("ttt:", ""))
        board = g.state["board"]
        if not (0 <= idx < 9) or board[idx] != EMPTY:
            return False, "این خانه پر است."

        if g.state["vs_ai"]:
            if uid not in g.state["marks"]:
                g.state["marks"][uid] = X
            if g.state["turn"] != X:
                return False, "صبر کن، نوبت ربات است."
            board[idx] = X
            msg = self._finish_check(g)
            if g.finished:
                return True, msg
            self._ai_turn(g)
            msg = self._finish_check(g)
            return True, msg or "حرکت ربات انجام شد."

        if len(g.players) < 2:
            return False, "بازیکن دوم هنوز نپیوسته."
        mark = g.state["marks"].get(uid)
        if mark is None:
            return False, "تو بازیکن این دسته نیستی."
        if mark != g.state["turn"]:
            return False, "نوبت تو نیست."
        board[idx] = mark
        g.state["turn"] = O if mark == X else X
        return True, self._finish_check(g)


# ─────────────────────────────────────────────────────────────────────────────
#  وردل فارسی — تک‌نفره
# ─────────────────────────────────────────────────────────────────────────────
WORDS = [
    "ستاره", "پنجره", "دقیقه", "آسمان", "شبانه", "باران", "دوستی", "سپیده",
    "پرنده", "خاطره", "لبخند", "گنجشک", "نقاشی", "نوازش", "آفتاب", "مهتاب",
    "پاییز", "یاسمن", "چکاوک", "کبوتر", "سنجاب", "روباه", "خرگوش", "چشمان",
    "دستان", "شکلات", "ماهور", "ترانه", "پرواز", "زمزمه", "شجاعت", "پیمان",
    "سوگند", "رازها", "سازها", "سفرها", "دلیری", "دفتری",
]
GREEN, YELLOW, GRAY = "🟩", "🟨", "⬛"


def _gn(word: str) -> str:
    """نرمال‌سازی مخصوص بازی: آ→ا، ی/ک عربی، حذف نیم‌فاصله."""
    return (word.strip().replace(ZWNJ, "").replace("آ", "ا")
            .replace("ي", "ی").replace("ك", "ک"))


def score_guess(guess: str, target: str) -> list[int]:
    """۲ = در جای درست، ۱ = در کلمه ولی جای دیگر، ۰ = نیست.

    الگوریتم دو پاسه تا حروف تکراری درست حساب شوند.
    """
    g, t = list(_gn(guess)), list(_gn(target))
    out = [0] * len(g)
    pool: dict[str, int] = {}
    for i in range(min(len(g), len(t))):
        if g[i] == t[i]:
            out[i] = 2
        else:
            pool[t[i]] = pool.get(t[i], 0) + 1
    for i in range(min(len(g), len(t))):
        if out[i] == 0 and pool.get(g[i], 0) > 0:
            out[i] = 1
            pool[g[i]] -= 1
    return out


class Wordle(GameBase):
    kind = "wordle"
    title = "وردل فارسی"
    min_players = 1
    max_players = 1
    MAX_TRIES = 6

    def new(self, chat_key: str, owner: int, word: str | None = None, **_: Any) -> Game:
        w = word or random.choice(WORDS)
        return Game(key=self.new_key(), kind=self.kind, chat_key=chat_key,
                    owner=owner, players=[owner],
                    state={"word": w, "guesses": [], "max": self.MAX_TRIES})

    def render(self, g: Game) -> tuple[str, list[list[tuple[str, str]]]]:
        st = g.state
        lines = []
        for gs in st["guesses"]:
            sc = score_guess(gs["w"], st["word"])
            lines.append("".join(GREEN if s == 2 else YELLOW if s == 1 else GRAY for s in sc)
                         + "  " + gs["w"])
        left = st["max"] - len(st["guesses"])
        body = "\n".join(lines) if lines else "هنوز حدسی نزدی."
        text = (f"🟩 <b>{self.title}</b> — یک کلمه‌ی ۵ حرفی\n{body}\n\n"
                f"باقی‌مانده: {left} از {st['max']}")
        if g.finished:
            return text + f"\n\n{g.state.get('final', '')}", [
                [("🔁 بازی جدید", "wordle:new")], [("🏠 منو", "menu:games")]]
        return text + "\n\n👉 کلمه‌ی ۵ حرفی را بنویس:", []

    def submit(self, g: Game, uid: int, text: str) -> tuple[bool, str]:
        if g.finished:
            return False, "بازی تمام شده."
        w = _gn(text)
        if len(w) != 5:
            return False, "باید دقیقاً ۵ حرف باشد."
        if not re.fullmatch(r"[\u0600-\u06FF]{5}", w):
            return False, "فقط حروف فارسی مجاز است."
        st = g.state
        st["guesses"].append({"w": text.strip()})
        sc = score_guess(text, st["word"])
        if all(s == 2 for s in sc):
            g.finished = True
            g.result = "win"
            st["final"] = f"🎉 در {len(st['guesses'])} حرکت بردی!"
            return True, st["final"]
        if len(st["guesses"]) >= st["max"]:
            g.finished = True
            g.result = "loss"
            st["final"] = f"😅 باختی! کلمه «{st['word']}» بود."
            return True, st["final"]
        # راهنمای حرف‌به‌حرف
        hint = " ".join(f"{c}{GREEN if s == 2 else YELLOW if s == 1 else GRAY}"
                        for c, s in zip(text.strip(), sc))
        return True, f"{hint}\n{st['max'] - len(st['guesses'])} حرکت مانده."


# ─────────────────────────────────────────────────────────────────────────────
#  حدس عدد — تک‌نفره با دکمه‌های بازه
# ─────────────────────────────────────────────────────────────────────────────
class GuessNumber(GameBase):
    kind = "guess"
    title = "حدس عدد"
    min_players = 1
    max_players = 1
    MAX_TRIES = 8

    def new(self, chat_key: str, owner: int, lo: int = 1, hi: int = 100, **_: Any) -> Game:
        return Game(key=self.new_key(), kind=self.kind, chat_key=chat_key,
                    owner=owner, players=[owner],
                    state={"target": random.randint(lo, hi), "lo": lo, "hi": hi,
                           "tries": 0, "max": self.MAX_TRIES})

    def render(self, g: Game) -> tuple[str, list[list[tuple[str, str]]]]:
        st = g.state
        if g.finished:
            return (f"🎯 <b>{self.title}</b>\n{st.get('final', '')}",
                    [[("🔁 بازی جدید", "guess:new"), ("🏠 منو", "menu:games")]])
        mid = (st["lo"] + st["hi"]) // 2
        rows = [[(str(mid), f"guess:{mid}")],
                [(f"کمتر از {mid}", f"guess:r<{mid}"), (f"بیشتر از {mid}", f"guess:r>{mid}")],
                [("❌ لغو", "guess:cancel")]]
        return (f"🎯 <b>{self.title}</b>\nعدد بین {st['lo']} تا {st['hi']} است.\n"
                f"تلاش: {st['tries']}/{st['max']}\n\nیک عدد بفرست یا دکمه بزن:", rows)

    def submit(self, g: Game, uid: int, text: str) -> tuple[bool, str]:
        if g.finished:
            return False, "بازی تمام شده."
        m = re.search(r"-?\d+", _gn(text))
        if not m:
            return False, "یک عدد بفرست."
        return self._check(g, int(m.group()))

    def _check(self, g: Game, n: int) -> tuple[bool, str]:
        st = g.state
        # حدس بیرون از بازه، تلاش حساب نمی‌شود
        if n < st["lo"] or n > st["hi"]:
            return False, f"بیرون بازه است ({st['lo']}..{st['hi']})."
        st["tries"] += 1
        if n == st["target"]:
            g.finished = True
            g.result = "win"
            st["final"] = f"🎉 درست بود! {n} — در {st['tries']} تلاش."
            return True, st["final"]
        if st["tries"] >= st["max"]:
            g.finished = True
            g.result = "loss"
            st["final"] = f"😅 تلاش‌ها تمام شد! عدد {st['target']} بود."
            return True, st["final"]
        if n < st["target"]:
            st["lo"] = n + 1
            return True, f"⬆️ بیشتر از {n} است. (بازه {st['lo']}..{st['hi']})"
        st["hi"] = n - 1
        return True, f"⬇️ کمتر از {n} است. (بازه {st['lo']}..{st['hi']})"

    def move(self, g: Game, uid: int, payload: str) -> tuple[bool, str]:
        if payload == "cancel":
            g.finished = True
            return True, "لغو شد."
        if payload.startswith("guess:r<"):
            g.state["hi"] = min(g.state["hi"], int(payload.split("<")[1]) - 1)
            return True, "باشه، بازه کوچک شد."
        if payload.startswith("guess:r>"):
            g.state["lo"] = max(g.state["lo"], int(payload.split(">")[1]) + 1)
            return True, "باشه، بازه کوچک شد."
        return self.submit(g, uid, payload.replace("guess:", ""))


# ─────────────────────────────────────────────────────────────────────────────
#  رجیستری
# ─────────────────────────────────────────────────────────────────────────────
from core.games.dungeon import Dungeon        # noqa: E402  (بعد از تعریف کلاس پایه)
from core.games.mafia import Mafia            # noqa: E402

GAMES: dict[str, GameBase] = {g.kind: g for g in
                              (TicTacToe(), Wordle(), GuessNumber(), Dungeon(),
                               Mafia())}
_active: dict[str, Game] = {}


def create(kind: str, chat_key: str, owner: int, **opts: Any) -> Game:
    if kind not in GAMES:
        raise KeyError(f"بازی ناشناخته: {kind}")
    g = GAMES[kind].new(chat_key, owner, **opts)
    _active[f"{chat_key}:{kind}"] = g
    return g


def get(kind: str, chat_key: str) -> Game | None:
    return _active.get(f"{chat_key}:{kind}")


def drop(kind: str, chat_key: str) -> None:
    _active.pop(f"{chat_key}:{kind}", None)


def handle(kind: str, g: Game, uid: int, payload: str, text: str = "") -> tuple[bool, str]:
    engine = GAMES[kind]
    if hasattr(engine, "submit") and text and not payload:
        return engine.submit(g, uid, text)          # type: ignore[attr-defined]
    return engine.move(g, uid, payload)


def render(kind: str, g: Game) -> tuple[str, list[list[tuple[str, str]]]]:
    return GAMES[kind].render(g)

```


## `core/games/dungeon.py`  (7971 بایت)

```python
# -*- coding: utf-8 -*-
"""دانجن‌کرالر — بازی تک‌نفره با وضعیت کامل (HP، دشمن، غارت، عمق).

با همان اینترفیس GameBase کار می‌کند: new / render / move
RNG تزریق‌شدنی است تا تست قطعی باشد.
"""
from __future__ import annotations

import random
from typing import Any

from core.games import Game, GameBase

MONSTERS = [
    ("🐀 موش صحرایی", 18, 3), ("🦇 خفاش", 22, 4), ("🕷 عنکبوت", 26, 5),
    ("🐺 گرگ", 34, 7), ("🧟 زامبی", 42, 9), ("👹 اورک", 55, 12),
    ("🐉 اژدهای کوچک", 70, 16),
]
LOOT = ["💰 کیسه سکه", "🗡 شمشیر زنگ‌زده", "🛡 سپر چوبی", "🧪 نوشدارو", "💎 سنگ درخشان"]
BOSS = ("🐲 اژدهای بزرگ", 120, 22)


class Dungeon(GameBase):
    kind = "dungeon"
    title = "دانجن‌کرالر"
    min_players = 1
    max_players = 1

    def new(self, chat_key: str, owner: int, seed: int | None = None, **_: Any) -> Game:
        rng = random.Random(seed)
        hp = 60
        return Game(
            key=self.new_key(), kind=self.kind, chat_key=chat_key, owner=owner,
            players=[owner],
            state={"hp": hp, "max_hp": hp, "depth": 1, "gold": 0, "potions": 2,
                   "enemy": None, "log": ["🏰 وارد سیاه‌چال شدی…"],
                   "over": False, "won": False, "rng": seed,
                   "atk": 8, "defense": 0, "kills": 0},
        )

    # ── کمکی‌ها ──────────────────────────────────────────────────────────────
    def _rng(self, g: Game) -> random.Random:
        # برای تست: seed ثابت؛ در بازی واقعی: تصادفی
        if g.state.get("_rng") is None:
            g.state["_rng"] = random.Random(g.state.get("rng"))
        return g.state["_rng"]

    def _spawn(self, g: Game) -> None:
        rng = self._rng(g)
        depth = g.state["depth"]
        if depth % 5 == 0:
            name, hp, atk = BOSS
            hp = int(hp * (1 + depth / 10))
            atk = int(atk * (1 + depth / 20))
        else:
            pool = [m for m in MONSTERS if m[1] <= 20 + depth * 9] or MONSTERS[:1]
            name, hp, atk = rng.choice(pool)
            hp += depth * 4
            atk += depth
        g.state["enemy"] = {"name": name, "hp": hp, "max_hp": hp, "atk": atk}

    def _log(self, g: Game, line: str) -> None:
        g.state["log"] = (g.state["log"] + [line])[-4:]

    def _die(self, g: Game) -> str:
        g.state["over"] = True
        g.finished = True
        g.result = "loss"
        return (f"💀 در عمق {g.state['depth']} شکست خوردی.\n"
                f"طلا: {g.state['gold']} · کشته‌ها: {g.state['kills']}")

    # ── اینترفیس ────────────────────────────────────────────────────────────
    def render(self, g: Game) -> tuple[str, list[list[tuple[str, str]]]]:
        st = g.state
        if g.finished:
            title = "🏆 پیروزی!" if st.get("won") else "💀 پایان بازی"
            body = (f"{title}\nعمق: {st['depth']} · طلا: {st['gold']} · "
                    f"کشته‌ها: {st['kills']}\n\n" + "\n".join(st["log"]))
            return body, [[("🔁 سیاه‌چال جدید", "dungeon:new")],
                          [("🏠 منو", "menu:games")]]

        lines = [f"🏰 <b>{self.title}</b> — عمق {st['depth']}",
                 f"❤️ جان: {st['hp']}/{st['max_hp']} · 🧪 {st['potions']} · 💰 {st['gold']}"]
        rows: list[list[tuple[str, str]]] = []
        enemy = st.get("enemy")
        if enemy:
            lines.append(f"\n⚔️ {enemy['name']} — {enemy['hp']}/{enemy['max_hp']} ❤️")
            rows.append([("⚔️ حمله", "dungeon:attack"), ("🧪 نوشدارو", "dungeon:potion")])
            rows.append([("🏃 فرار", "dungeon:flee")])
        else:
            lines.append("\nراهی برای ادامه انتخاب کن:")
            rows.append([("🚪 برو عمیق‌تر", "dungeon:next")])
            rows.append([("💤 استراحت", "dungeon:rest"), ("🧪 نوشدارو", "dungeon:potion")])
        lines.append("\n" + "\n".join(st["log"]))
        return "\n".join(lines), rows

    def move(self, g: Game, uid: int, payload: str) -> tuple[bool, str]:
        if g.finished:
            return False, "بازی تمام شده."
        cmd = payload.replace("dungeon:", "")
        st = g.state
        rng = self._rng(g)

        if cmd == "potion":
            if st["potions"] <= 0:
                return False, "🧪 نوشدارو نداری."
            st["potions"] -= 1
            heal = 25
            st["hp"] = min(st["max_hp"], st["hp"] + heal)
            self._log(g, f"🧪 {heal} جان بازیابی شد.")
            return True, "نوش جان!"

        if cmd == "rest":
            if st.get("enemy"):
                return False, "در جنگ نمی‌شود استراحت کرد."
            heal = rng.randint(6, 14)
            st["hp"] = min(st["max_hp"], st["hp"] + heal)
            if rng.random() < 0.25:
                self._spawn(g)
                self._log(g, "⚠️ در خواب غافلگیر شدی!")
                return True, "غافلگیر شدی!"
            self._log(g, f"💤 استراحت: +{heal} جان")
            return True, "استراحت کردی."

        if cmd == "next":
            if st.get("enemy"):
                return False, "اول این دشمن را شکست بده."
            st["depth"] += 1
            self._spawn(g)
            self._log(g, f"🚪 وارد عمق {st['depth']} شدی.")
            return True, "عجیب است… سکوت."

        if cmd == "flee":
            if not st.get("enemy"):
                return False, "دشمنی نیست."
            if rng.random() < 0.55:
                st["enemy"] = None
                self._log(g, "🏃 فرار کردی.")
                return True, "فرار کردی!"
            dmg = max(1, st["enemy"]["atk"] // 2)
            st["hp"] -= dmg
            self._log(g, f"❌ فرار شکست خورد، {dmg} آسیب.")
            if st["hp"] <= 0:
                return True, self._die(g)
            return True, "فرار ناکام ماند."

        if cmd == "attack":
            enemy = st.get("enemy")
            if not enemy:
                return False, "دشمنی نیست."
            dmg = rng.randint(max(1, st["atk"] - 3), st["atk"] + 4)
            enemy["hp"] -= dmg
            self._log(g, f"⚔️ {dmg} آسیب به {enemy['name']}")
            if enemy["hp"] <= 0:
                gold = rng.randint(5, 15) * st["depth"]
                st["gold"] += gold
                st["kills"] += 1
                loot = rng.choice(LOOT)
                st["enemy"] = None
                if loot.startswith("🧪"):
                    st["potions"] += 1
                self._log(g, f"🏆 {enemy['name']} شکست خورد! +{gold} طلا، {loot}")
                if st["depth"] >= 10:
                    g.finished = True
                    g.state["won"] = True
                    g.result = "win"
                    return True, "🎉 سیاه‌چال را فتح کردی!"
                return True, f"{enemy['name']} نابود شد!"
            taken = max(1, enemy["atk"] - st["defense"] + rng.randint(-2, 2))
            st["hp"] -= taken
            self._log(g, f"🩸 {taken} آسیب گرفتی.")
            if st["hp"] <= 0:
                return True, self._die(g)
            return True, f"دشمن {taken} آسیب زد."

        return False, "حرکت نامعتبر."

```


## `core/games/mafia.py`  (15647 بایت)

```python
# -*- coding: utf-8 -*-
"""مافیا — بازی چندنفره با نقش‌دهی در پیام خصوصی.

طراحی: موتور بازی کاملاً «خالص» است و هیچ پیامی نمی‌فرستد؛ فقط رویداد تولید می‌کند:
    [Event(uid, text, keyboard)]  →  لایه‌ی UI آن را به هر بازیکن می‌رساند.

چرخه: lobby → night → day → (night → day …) → end
نقش‌ها: مافیا، دکتر، کارآگاه، شهروند
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Any

from core.games import Game, GameBase

MAFIA, DOCTOR, DETECTIVE, CITIZEN = "mafia", "doctor", "detective", "citizen"
ROLE_FA = {MAFIA: "🕵️ مافیا", DOCTOR: "🩺 دکتر", DETECTIVE: "🔍 کارآگاه",
           CITIZEN: "👤 شهروند"}
CITY = "city"
TEAM_FA = {MAFIA: "تیم مافیا", DOCTOR: "شهر", DETECTIVE: "شهر", CITIZEN: "شهر",
           CITY: "شهر"}


@dataclass
class Event:
    """یک پیام که UI باید به کاربر بفرستد."""
    uid: int | None          # None = پیام عمومی در چت
    text: str
    buttons: list[list[tuple[str, str]]] = field(default_factory=list)
    alert: bool = False


def role_pool(n: int) -> list[str]:
    """ترکیب نقش‌ها بر اساس تعداد بازیکن (استاندارد و متعادل)."""
    if n < 4:
        raise ValueError("مافیا حداقل ۴ بازیکن می‌خواهد")
    mafia = 1 if n <= 6 else 2
    others = [MAFIA] * mafia + [DOCTOR]
    if n >= 5:
        others.append(DETECTIVE)
    others += [CITIZEN] * (n - len(others))
    return others


class Mafia(GameBase):
    kind = "mafia"
    title = "مافیا"
    min_players = 4
    max_players = 10
    NIGHT_SECONDS = 60

    # ── ساخت ────────────────────────────────────────────────────────────────
    def new(self, chat_key: str, owner: int, seed: int | None = None, **_: Any) -> Game:
        return Game(key=self.new_key(), kind=self.kind, chat_key=chat_key,
                    owner=owner, players=[owner],
                    state={"phase": "lobby",
                           "order": [], "roles": {}, "alive": {},
                           "day": 0, "night": {}, "votes": {},
                           "log": [], "winner": None, "seed": seed,
                           "names": {}})

    # ── کمکی‌ها ──────────────────────────────────────────────────────────────
    def _rng(self, g: Game) -> random.Random:
        if "_rng" not in g.state:
            g.state["_rng"] = random.Random(g.state.get("seed"))
        return g.state["_rng"]

    @staticmethod
    def _alive(g: Game) -> list[int]:
        return [u for u in g.state["order"] if g.state["alive"].get(u)]

    @staticmethod
    def _alive_mafia(g: Game) -> list[int]:
        return [u for u in Mafia._alive(g) if g.state["roles"].get(u) == MAFIA]

    def _name(self, g: Game, uid: int) -> str:
        return g.state["names"].get(uid) or f"@{uid}"

    # ── پیوستن ───────────────────────────────────────────────────────────────
    def join(self, g: Game, uid: int, name: str = "") -> tuple[bool, str, list[Event]]:
        st = g.state
        if st["phase"] != "lobby":
            return False, "بازی شروع شده؛ برای دسته‌ی بعد صبر کن.", []
        if uid in st["alive"]:
            return False, "قبلاً پیوستی.", []
        if len(st["order"]) >= self.max_players:
            return False, "ظرفیت پر است.", []
        st["order"].append(uid)
        st["alive"][uid] = True
        st["names"][uid] = name or f"@{uid}"
        if uid not in g.players:
            g.players.append(uid)
        return True, f"{st['names'][uid]} پیوست ({len(st['order'])}/{self.max_players})", []

    # ── شروع و نقش‌دهی ───────────────────────────────────────────────────────
    def start(self, g: Game, actor: int) -> tuple[bool, str, list[Event]]:
        st = g.state
        if st["phase"] != "lobby":
            return False, "بازی قبلاً شروع شده.", []
        if actor != g.owner and actor not in st["order"]:
            return False, "فقط سازنده می‌تواند شروع کند.", []
        n = len(st["order"])
        if n < self.min_players:
            return False, f"حداقل {self.min_players} بازیکن لازم است (الان {n}).", []

        roles = role_pool(n)
        self._rng(g).shuffle(roles)
        for uid, role in zip(st["order"], roles):
            st["roles"][uid] = role
        st["phase"] = "night"
        st["day"] = 1
        st["night"] = {}
        st["votes"] = {}

        events = [Event(None, f"🎭 <b>مافیا شروع شد!</b> ({n} بازیکن)\n"
                              f"نقش‌ها در پیام خصوصی فرستاده شد.\n"
                              f"🌙 شب اول — مافیا هدفش را انتخاب کند.")]
        for uid in st["order"]:
            role = st["roles"][uid]
            mates = ""
            if role == MAFIA and len(self._alive_mafia(g)) > 1:
                mates = "\nهم‌تیمی‌های تو: " + "، ".join(
                    self._name(g, m) for m in self._alive_mafia(g) if m != uid)
            events.append(Event(uid, f"🎭 نقش تو: <b>{ROLE_FA[role]}</b>\n"
                                     f"{self._role_hint(role)}{mates}", [], alert=True))
        return True, "بازی شروع شد.", events

    @staticmethod
    def _role_hint(role: str) -> str:
        return {
            MAFIA: "هر شب یک نفر را حذف کن؛ روزها پنهان بمان.",
            DOCTOR: "هر شب یک نفر را نجات بده (می‌توانی خودت را هم نجات دهی).",
            DETECTIVE: "هر شب نقش یک نفر را بپرس.",
            CITIZEN: "روزها با استدلال رأی بده و مافیا را پیدا کن.",
        }[role]

    # ── شب ───────────────────────────────────────────────────────────────────
    def night_action(self, g: Game, uid: int, target: int | None) -> tuple[bool, str]:
        st = g.state
        if st["phase"] != "night":
            return False, "الان شب نیست."
        if not st["alive"].get(uid):
            return False, "تو حذف شده‌ای."
        role = st["roles"].get(uid)
        if role == MAFIA:
            st["night"]["mafia"] = target
            return True, "هدف ثبت شد."
        if role == DOCTOR:
            st["night"]["doctor"] = target
            return True, "نجات ثبت شد."
        if role == DETECTIVE:
            if target is None or not st["alive"].get(target):
                return False, "هدف نامعتبر."
            st["night"]["detective"] = target
            return True, "نتیجه به پیام خصوصی می‌آید."
        return False, "نقش تو در شب کاری ندارد."

    def detective_result(self, g: Game) -> Event | None:
        st = g.state
        det = next((u for u, r in st["roles"].items() if r == DETECTIVE
                    and st["alive"].get(u)), None)
        target = st["night"].get("detective")
        if not det or not target:
            return None
        is_mafia = st["roles"].get(target) == MAFIA
        return Event(det, f"🔍 نتیجه‌ی تحقیق: {self._name(g, target)} "
                          f"{'مافیاست 🕵️' if is_mafia else 'شهروند است 👤'}", [], alert=True)

    def resolve_night(self, g: Game) -> tuple[str, list[Event]]:
        st = g.state
        if st["phase"] != "night":
            return "الان شب نیست.", []
        target = st["night"].get("mafia")
        saved = st["night"].get("doctor")
        events: list[Event] = []
        det_ev = self.detective_result(g)
        if det_ev:
            events.append(det_ev)

        killed = None
        if target and st["alive"].get(target):
            if target != saved:
                st["alive"][target] = False
                killed = target

        st["log"].append(f"🌙 شب {st['day']}: " +
                         (f"{self._name(g, killed)} حذف شد." if killed else "کسی حذف نشد."))
        head = (f"☀️ <b>صبح روز {st['day']}</b>\n" +
                (f"💀 {self._name(g, killed)} شب گذشته حذف شد."
                 if killed else "🎉 امشب کسی حذف نشد!"))

        winner = self._check_winner(g)
        if winner:
            st["phase"] = "end"
            st["winner"] = winner
            g.finished = True
            g.result = "win" if winner == CITY else "loss"
            roles = "، ".join(f"{self._name(g, u)}: {ROLE_FA[r]}"
                              for u, r in st["roles"].items())
            head += f"\n\n🏁 <b>پایان!</b> {TEAM_FA[MAFIA if winner == 'mafia' else CITY]} برد.\n{roles}"
            return head, events

        st["phase"] = "day"
        st["votes"] = {}
        head += "\n\n🗳 رأی‌گیری روز: چه کسی باید حذف شود؟"
        return head, events

    # ── روز و رأی ────────────────────────────────────────────────────────────
    def vote(self, g: Game, uid: int, target: int | None) -> tuple[bool, str]:
        st = g.state
        if st["phase"] != "day":
            return False, "الان وقت رأی نیست."
        if not st["alive"].get(uid):
            return False, "تو حذف شده‌ای."
        if target is not None and not st["alive"].get(target):
            return False, "این بازیکن حذف شده است."
        if target == uid:
            return False, "به خودت رأی نده."
        st["votes"][uid] = target
        return True, "رأی ثبت شد."

    def resolve_vote(self, g: Game) -> tuple[str, bool]:
        """نتیجه‌ی رأی‌گیری. خروجی: (متن, آیا بازی تمام شد)"""
        st = g.state
        if st["phase"] != "day":
            return "الان وقت رأی نیست.", False
        tally: dict[int | None, int] = {}
        for tgt in st["votes"].values():
            tally[tgt] = tally.get(tgt, 0) + 1
        if not tally:
            return "کسی رأی نداد؛ شب می‌شود.", False
        alive = self._alive(g)
        need = len(alive) // 2 + 1
        top = max(tally.values())
        winners = [t for t, c in tally.items() if c == top]
        if len(winners) != 1 or top < need:
            st["phase"] = "night"
            st["day"] += 1
            st["night"] = {}
            st["votes"] = {}
            return (f"🗳 رأی‌گیری بی‌نتیجه ماند (بیشترین {top} از {need} لازم).\n"
                    f"🌙 شب {st['day']} شروع شد."), False

        out = winners[0]
        if out is None:
            st["phase"] = "night"
            st["day"] += 1
            st["night"] = {}
            st["votes"] = {}
            return "اکثریت رأی به «حذف نکردن» داد.\n🌙 شب بعدی شروع شد.", False

        st["alive"][out] = False
        text = f"🗳 {self._name(g, out)} با {top} رأی حذف شد."
        winner = self._check_winner(g)
        if winner:
            st["phase"] = "end"
            st["winner"] = winner
            g.finished = True
            g.result = "win" if winner == CITY else "loss"
            roles = "، ".join(f"{self._name(g, u)}: {ROLE_FA[r]}"
                              for u, r in st["roles"].items())
            text += f"\n\n🏁 <b>پایان!</b> {TEAM_FA[MAFIA if winner == 'mafia' else CITY]} برد.\n{roles}"
            return text, True
        st["phase"] = "night"
        st["day"] += 1
        st["night"] = {}
        st["votes"] = {}
        text += f"\n🌙 شب {st['day']} شروع شد."
        return text, False

    def _check_winner(self, g: Game) -> str | None:
        alive = self._alive(g)
        mafia = self._alive_mafia(g)
        if not mafia:
            return CITY
        if len(mafia) >= len(alive) - len(mafia):
            return "mafia"
        return None

    # ── رندر عمومی ───────────────────────────────────────────────────────────
    def render(self, g: Game) -> tuple[str, list[list[tuple[str, str]]]]:
        st = g.state
        if st["phase"] == "lobby":
            names = "\n".join(f"{i + 1}. {self._name(g, u)}" for i, u in enumerate(st["order"]))
            text = (f"🎭 <b>لابی مافیا</b> ({len(st['order'])}/{self.max_players})\n"
                    f"{names or 'هنوز کسی نیست.'}\n\n"
                    f"حداقل {self.min_players} بازیکن لازم است.")
            rows: list[list[tuple[str, str]]] = [[("✋ پیوستن", "mafia:join")]]
            if len(st["order"]) >= self.min_players:
                rows.insert(0, [("▶️ شروع", "mafia:start")])
            rows.append([("❌ لغو", "mafia:cancel")])
            return text, rows

        alive = self._alive(g)
        if st["phase"] == "end":
            return (f"🏁 مافیا تمام شد — {TEAM_FA[MAFIA if st['winner'] == 'mafia' else CITY]} برد.\n"
                    + "\n".join(st["log"]),
                    [[("🔁 بازی جدید", "mafia:new")], [("🏠 منو", "menu:games")]])

        if st["phase"] == "night":
            rows = [[(self._name(g, u)[:16], f"mafia:night:{u}")] for u in alive]
            return (f"🌙 <b>شب {st['day']}</b>\nبازیکنان زنده: "
                    f"{', '.join(self._name(g, u) for u in alive)}\n\n"
                    f"مافیا/دکتر/کارآگاه از پیام خصوصی یا دکمه انتخاب کنند."
                    f"\n\n" + "\n".join(st["log"][-3:])), rows

        rows = [[(self._name(g, u)[:16], f"mafia:vote:{u}")] for u in alive]
        rows.append([("🤷 رأی نمی‌دهم", "mafia:vote:0")])
        return (f"☀️ <b>روز {st['day']}</b>\nزنده‌ها: "
                f"{', '.join(self._name(g, u) for u in alive)}\n"
                f"آرای ثبت‌شده: {len(st['votes'])}/{len(alive)}\n\n"
                + "\n".join(st["log"][-3:])), rows

    def move(self, g: Game, uid: int, payload: str) -> tuple[bool, str]:
        """حرکت از دکمه‌های چت عمومی (بدون نقش‌دهی)."""
        cmd = payload.replace("mafia:", "")
        if cmd == "join":
            ok, msg, _ev = self.join(g, uid)
            return ok, msg
        if cmd == "cancel":
            g.finished = True
            return True, "لغو شد."
        return False, "از دکمه‌های پیام خصوصی استفاده کن."



```


## `core/grouptools.py`  (7606 بایت)

```python
# -*- coding: utf-8 -*-
"""مدیریت گروه — منطق خالص و تست‌پذیر (بدون وابستگی به تلگرام).

هر «تصمیم» یک تابع خالص است، پس می‌شود دقیق تستش کرد؛ ورکر فقط اجرا می‌کند.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Literal

ActionKind = Literal["delete", "warn", "mute", "ban", "kick", "log", "reply", "allow"]

DEFAULTS: dict[str, Any] = {
    "enabled": True,
    "welcome": False,
    "welcome_text": "سلام {name}! 👋\nخوش آمدی به {chat}.",
    "welcome_buttons": "",
    "goodbye": False,
    "goodbye_text": "خداحافظ {name} 👋",
    "antilink": False,
    "antiforward": False,
    "antibot": False,
    "captcha": False,        # کپچای ورودی (توسط یوزربات اجرا می‌شود)
    "fed_enforce": False,    # اخراج خودکار اعضای بن‌شده در فدرال
    "typing_watch": False,   # گزارش «چه کسی دارد تایپ می‌کند»
    "antiflood": 0,          # ۰ = خاموش، وگرنه تعداد پیام در پنجره
    "flood_window": 10,      # ثانیه
    "warn_limit": 3,
    "warn_action": "mute",   # mute | ban | kick
    "night_start": 0,        # ۰ = خاموش
    "night_end": 0,
    "log_chat": 0,
    "locks": [],             # media|sticker|gif|forward|link|voice|video|photo|bot|username
}

LOCK_LABELS = {
    "media": "همه‌ی رسانه‌ها", "sticker": "استیکر", "gif": "گیف",
    "forward": "فوروارد", "link": "لینک", "voice": "ویس",
    "video": "ویدیو", "photo": "عکس", "bot": "ربات", "username": "منشن/یوزرنیم",
}
WARN_ACTIONS = {"mute": "سکوت", "ban": "بن", "kick": "اخراج"}

CAPTIONS = {
    "antilink": "🔗 لینک ممنوع است.",
    "antiforward": "↪️ فوروارد ممنوع است.",
    "antibot": "🤖 ربات‌ها مجاز نیستند.",
    "afk": "💤 مدیر در دسترس نیست؛ بعداً جواب می‌دهد.",
}


@dataclass
class Action:
    kind: ActionKind
    reason: str = ""
    text: str = ""
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass
class MsgMeta:
    """هر چیزی که برای تصمیم‌گیری لازم است (از رویداد تلگرام پر می‌شود)."""
    text: str = ""
    kind: str = "text"            # text|photo|video|voice|sticker|gif|document
    is_forward: bool = False
    is_bot: bool = False
    has_link: bool = False
    has_username: bool = False
    sender_id: int = 0
    sender_username: str = ""
    sender_name: str = ""
    is_admin: bool = False
    is_service: bool = False


def cfg_with_defaults(raw: dict[str, Any] | None) -> dict[str, Any]:
    out = dict(DEFAULTS)
    if raw:
        out.update({k: v for k, v in raw.items() if k in DEFAULTS})
        if not isinstance(out.get("locks"), list):
            out["locks"] = []
    return out


class RateTracker:
    """شمارش پیام در پنجره‌ی زمانی (برای antiflood) — ساعت تزریق‌شدنی برای تست."""

    def __init__(self) -> None:
        self.hits: dict[tuple[int, int], list[float]] = {}

    def hit(self, chat_id: int, user_id: int, now: float | None = None) -> int:
        now = time.time() if now is None else now
        key = (chat_id, user_id)
        arr = [t for t in self.hits.get(key, []) if now - t <= 60]
        arr.append(now)
        self.hits[key] = arr
        return len(arr)

    def count(self, chat_id: int, user_id: int, window: float,
              now: float | None = None) -> int:
        now = time.time() if now is None else now
        return len([t for t in self.hits.get((chat_id, user_id), []) if now - t <= window])

    def clear(self, chat_id: int, user_id: int) -> None:
        self.hits.pop((chat_id, user_id), None)


def in_night(cfg: dict[str, Any], hour: int) -> bool:
    s, e = int(cfg.get("night_start", 0)), int(cfg.get("night_end", 0))
    if not s and not e:
        return False
    if s == e:
        return False
    if s < e:
        return s <= hour < e
    return hour >= s or hour < e          # پنجره‌ی شبانه که از نیمه‌شب می‌گذرد


def render_welcome(template: str, meta: MsgMeta, chat_title: str = "") -> str:
    name = meta.sender_name or meta.sender_username or "دوست عزیز"
    return (template.replace("{name}", name)
                    .replace("{username}", meta.sender_username)
                    .replace("{id}", str(meta.sender_id))
                    .replace("{chat}", chat_title)
                    .replace("{mention}", f"[{name}](tg://user?id={meta.sender_id})"))


def check(cfg: dict[str, Any], meta: MsgMeta, rate: RateTracker | None = None,
          chat_id: int = 0, now: float | None = None) -> list[Action]:
    """تصمیم می‌گیرد چه کاری با این پیام بکنیم."""
    if not cfg.get("enabled", True) or meta.is_service:
        return [Action("allow")]
    if meta.is_admin:                      # مدیران همیشه معاف
        return [Action("allow")]

    actions: list[Action] = []
    locks = set(cfg.get("locks") or [])

    if meta.is_bot and (cfg.get("antibot") or "bot" in locks):
        actions.append(Action("delete", "antibot", CAPTIONS["antibot"]))
        actions.append(Action("kick", "antibot"))
        return actions

    if meta.has_link and (cfg.get("antilink") or "link" in locks):
        actions.append(Action("delete", "antilink", CAPTIONS["antilink"]))
        actions.append(Action("warn", "antilink"))

    if meta.is_forward and (cfg.get("antiforward") or "forward" in locks):
        actions.append(Action("delete", "antiforward", CAPTIONS["antiforward"]))

    kind = meta.kind
    if kind in ("photo", "video", "voice", "sticker", "gif", "document"):
        generic = "media"
        if generic in locks or kind in locks:
            actions.append(Action("delete", f"lock:{kind}",
                                  f"🔒 ارسال {LOCK_LABELS.get(kind, kind)} ممنوع است."))

    if meta.has_username and "username" in locks:
        actions.append(Action("delete", "lock:username", "🔒 منشن ممنوع است."))

    limit = int(cfg.get("antiflood") or 0)
    if limit and rate is not None:
        n = rate.count(chat_id, meta.sender_id, float(cfg.get("flood_window", 10)), now)
        if n >= limit:
            actions.append(Action("delete", "antiflood", "🌊 آرام‌تر! زیاد پیام می‌دهی."))
            actions.append(Action("warn", "antiflood"))

    if not actions:
        actions.append(Action("allow"))
    if cfg.get("log_chat"):
        actions.append(Action("log", "event", extra={"chat": cfg["log_chat"]}))
    return actions


def warn_outcome(cfg: dict[str, Any], new_count: int) -> Action | None:
    """وقتی تعداد اخطارها به سقف رسید چه کنیم؟"""
    if new_count < int(cfg.get("warn_limit", 3)):
        return None
    act = cfg.get("warn_action", "mute")
    label = WARN_ACTIONS.get(act, act)
    return Action(act, "warn_limit", f"⛔ به سقف اخطار رسیدی → {label}")


def toggle_lock(cfg: dict[str, Any], name: str) -> dict[str, Any]:
    locks = list(cfg.get("locks") or [])
    if name in locks:
        locks.remove(name)
    else:
        if name not in LOCK_LABELS:
            raise KeyError(name)
        locks.append(name)
    out = dict(cfg)
    out["locks"] = locks
    return out

```


## `core/moderation.py`  (5186 بایت)

```python
# -*- coding: utf-8 -*-
"""کپچا (ضد ربات/ضد اسپم ورودی) و بن فدرالی.

کپچا: کاربر تازه‌وارد باید در ۹۰ ثانیه یک سؤال ساده را حل کند، وگرنه اخراج می‌شود.
فدرال: لیست بن مشترک بین گروه‌های یک مدیر — یک‌جا بن، همه‌جا بن.
"""
from __future__ import annotations

import random
import time
from dataclasses import dataclass, field
from typing import Any, Literal

from core.db import db

CaptchaResult = Literal["ok", "wrong", "expired", "not_found"]
KINDS = ("math", "emoji", "button")


@dataclass
class Captcha:
    chat_id: int
    user_id: int
    kind: str
    answer: str
    created: float
    ttl: int = 90
    attempts: int = 0
    options: list[tuple[str, str]] = field(default_factory=list)

    def expired(self, now: float | None = None) -> bool:
        return (now or time.time()) - self.created > self.ttl


EMOJI_QUESTIONS = [
    ("کدام یکی گربه است؟", "🐱", ["🐱", "🐶", "🐭"]),
    ("کدام یکی سیب است؟", "🍎", ["🍎", "🍌", "🍇"]),
    ("کدام یکی ماشین است؟", "🚗", ["🚗", "✈️", "🚲"]),
    ("کدام یکی ماه است؟", "🌙", ["🌙", "☀️", "⭐"]),
]


class CaptchaManager:
    def __init__(self) -> None:
        self.pending: dict[tuple[int, int], Captcha] = {}

    def new(self, chat_id: int, user_id: int, kind: str = "random",
            ttl: int = 90, now: float | None = None,
            rng: random.Random | None = None) -> Captcha:
        rng = rng or random.Random()
        kind = rng.choice(KINDS) if kind == "random" else kind
        if kind == "math":
            a, b = rng.randint(2, 9), rng.randint(2, 9)
            answer = str(a + b)
            text = f"🧮 {a} + {b} = ?"
            wrongs = [str(int(answer) + rng.choice([-2, -1, 1, 2, 3])) for _ in range(2)]
            options = [(answer, f"cap:{answer}")] + [(w, f"cap:{w}") for w in set(wrongs)]
        elif kind == "emoji":
            q, answer, choices = rng.choice(EMOJI_QUESTIONS)
            text = q
            options = [(c, f"cap:{c}") for c in choices]
        else:
            answer = "✅"
            text = "برای تأیید، دکمه‌ی زیر را بزن."
            options = [("✅ من ربات نیستم", "cap:✅")]

        rng.shuffle(options)
        cap = Captcha(chat_id=chat_id, user_id=user_id, kind=kind, answer=answer,
                      created=now or time.time(), ttl=ttl, options=options)
        self.pending[(chat_id, user_id)] = cap
        return cap

    def check(self, chat_id: int, user_id: int, payload: str,
              now: float | None = None) -> tuple[CaptchaResult, Captcha | None]:
        cap = self.pending.get((chat_id, user_id))
        if not cap:
            return "not_found", None
        if cap.expired(now):
            self.pending.pop((chat_id, user_id), None)
            return "expired", cap
        value = payload.replace("cap:", "").strip()
        if value == cap.answer:
            self.pending.pop((chat_id, user_id), None)
            return "ok", cap
        cap.attempts += 1
        if cap.attempts >= 3:
            self.pending.pop((chat_id, user_id), None)
            return "expired", cap
        return "wrong", cap

    def expired_now(self, now: float | None = None) -> list[Captcha]:
        now = now or time.time()
        dead = [c for c in self.pending.values() if c.expired(now)]
        for c in dead:
            self.pending.pop((c.chat_id, c.user_id), None)
        return dead

    def prompt(self, cap: Captcha, name: str = "") -> str:
        return (f"👋 {name}، خوش آمدی!\n\n{self.question(cap)}\n\n"
                f"⏳ {cap.ttl} ثانیه فرصت داری، وگرنه اخراج می‌شوی.")

    @staticmethod
    def question(cap: Captcha) -> str:
        if cap.kind == "math":
            return "برای تأیید، حاصل جمع را انتخاب کن:"
        if cap.kind == "emoji":
            return "برای تأیید، پاسخ درست را انتخاب کن:"
        return "برای تأیید دکمه را بزن:"


# ── بن فدرالی ───────────────────────────────────────────────────────────────
async def fed_ban(uid: int, user_id: int, reason: str = "") -> None:
    await db.fed_ban(uid, user_id, reason)


async def fed_unban(uid: int, user_id: int) -> None:
    await db.fed_unban(uid, user_id)


async def fed_check(uid: int, user_id: int) -> bool:
    return await db.fed_is_banned(uid, user_id)


async def fed_list(uid: int, limit: int = 30) -> list[dict[str, Any]]:
    return await db.fed_list(uid, limit)


def fed_summary(rows: list[dict[str, Any]]) -> str:
    if not rows:
        return "🕊 لیست فدرال خالی است."
    lines = [f"⛔ {r['user_id']}" + (f" — {r['reason']}" if r.get("reason") else "")
             for r in rows]
    return f"🌐 <b>بن فدرالی</b> ({len(rows)} نفر)\n" + "\n".join(lines)

```


## `core/backup.py`  (5408 بایت)

```python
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


def export_html(rows: Iterable[dict[str, Any]], title: str = "آرشیو متین") -> str:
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
<div class="sub">{len(items)} پیام · ساخته‌شده با ربات متین</div>
{"".join(cards) if cards else '<div class="sub">آرشیو خالی است.</div>'}
</body></html>"""


def stats(rows: list[dict[str, Any]]) -> dict[str, Any]:
    senders: Counter = Counter((r.get("sender") or "?") for r in rows)
    chats = len({r.get("chat_id") for r in rows})
    chars = sum(len(r.get("text") or "") for r in rows)
    return {"messages": len(rows), "chats": chats, "chars": chars,
            "top_senders": senders.most_common(5)}

```


## `core/gifts.py`  (3702 بایت)

```python
# -*- coding: utf-8 -*-
"""گیفت و استارز (فقط‌خواندنی + ارتقا با تأیید).

تلگرام این بخش را مرتب تغییر می‌دهد؛ همه‌ی فراخوانی‌ها با try/except امن شده‌اند
و در صورت نبود قابلیت، پیام روشن برمی‌گردانند (نه کرش).
"""
from __future__ import annotations

from typing import Any


class StarsUnavailable(RuntimeError):
    pass


MSG_UNAVAILABLE = ("💫 این بخش روی این اکانت/نسخه‌ی تلگرام در دسترس نیست.\n"
                   "گیفت و استارز معمولاً به Telegram Premium و لایه‌ی جدید نیاز دارد.")


async def stars_balance(client) -> int:
    """موجودی استار اکانت."""
    from telethon.tl.functions.payments import GetStarsStatusRequest
    from telethon.tl.types import InputPeerSelf
    try:
        res = await client(GetStarsStatusRequest(peer=InputPeerSelf()))
        bal = getattr(res, "balance", None)
        if bal is None:
            raise StarsUnavailable(MSG_UNAVAILABLE)
        return int(getattr(bal, "amount", bal))
    except StarsUnavailable:
        raise
    except Exception as e:                                     # noqa: BLE001
        raise StarsUnavailable(MSG_UNAVAILABLE) from e


async def my_gifts(client, limit: int = 20) -> list[dict[str, Any]]:
    """فهرست گیفت‌های دریافتی."""
    from telethon.tl.functions.payments import GetSavedStarGiftsRequest
    from telethon.tl.types import InputPeerSelf
    try:
        res = await client(GetSavedStarGiftsRequest(peer=InputPeerSelf(), offset="",
                                                    limit=limit))
    except Exception as e:                                     # noqa: BLE001
        raise StarsUnavailable(MSG_UNAVAILABLE) from e
    out: list[dict[str, Any]] = []
    for g in getattr(res, "gifts", []) or []:
        gift = getattr(g, "gift", None)
        title = getattr(gift, "title", None) or getattr(gift, "id", "گیفت")
        stars = getattr(gift, "stars", None)
        out.append({"title": str(title), "stars": stars,
                    "unique": bool(getattr(gift, "limited", False))})
    return out


async def upgrade_gift(client, msg_id: int) -> bool:
    """ارتقای گیفت معمولی به یونیک (نیاز به استار)."""
    from telethon.tl.functions.payments import UpgradeStarGiftRequest
    from telethon.tl.types import InputSavedStarGiftUser
    try:
        await client(UpgradeStarGiftRequest(stargift=InputSavedStarGiftUser(msg_id=msg_id),
                                            keep_original_details=True))
        return True
    except Exception:                                          # noqa: BLE001
        return False


# ── نمایش ──────────────────────────────────────────────────────────────────
def format_balance(amount: int) -> str:
    return f"⭐ موجودی استار: <b>{amount:,}</b>".replace(",", "٬")


def format_gifts(rows: list[dict[str, Any]]) -> str:
    if not rows:
        return "🎁 هنوز گیفتی نگرفته‌ای."
    lines = []
    for r in rows[:15]:
        star = f" ({r['stars']}⭐)" if r.get("stars") else ""
        uniq = " 💎" if r.get("unique") else ""
        lines.append(f"• {r['title']}{star}{uniq}")
    return f"🎁 <b>گیفت‌های تو</b> ({len(rows)})\n" + "\n".join(lines)


def capabilities() -> dict[str, bool]:
    return {"stars": True, "gifts": True, "upgrade": True}

```


## `core/media.py`  (15113 بایت)

```python
# -*- coding: utf-8 -*-
"""ابزارهای تصویری: استیکر، متن روی عکس، فیلترها، پروفایل با ساعت."""
from __future__ import annotations

import io
import os
from datetime import datetime
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps, features

from config import cfg

# ── فونت فارسی ───────────────────────────────────────────────────────────────
_ROOT = Path(__file__).resolve().parent.parent
FONT_CANDIDATES = [
    str(_ROOT / "assets" / "fonts" / "Vazirmatn-Regular.ttf"),
    "/usr/share/fonts/truetype/vazirmatn/Vazirmatn-Regular.ttf",
    "/usr/share/fonts/truetype/Vazirmatn/Vazirmatn-Regular.ttf",
    "/usr/share/fonts/opentype/vazirmatn/Vazirmatn-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]

try:                       # شکل‌دهی حروف فارسی (اختیاری)
    import arabic_reshaper
    from bidi.algorithm import get_display
    _RTL = True
except Exception:          # pragma: no cover
    _RTL = False


def _supports_arabic(path: str) -> bool:
    """آیا فونت واقعاً حروف فارسی دارد؟ (DejaVu ندارد و متن را مربع نشان می‌دهد)"""
    try:
        from fontTools.ttLib import TTFont
        cmap = TTFont(path, fontNumber=0).getBestCmap()
        return 0x0633 in cmap and 0x06CC in cmap
    except Exception:                                             # noqa: BLE001
        return True          # اگر fontTools نبود، خوش‌بین باش


_font_cache: dict[str, str | None] = {}


def font_path() -> str | None:
    """اولویت: فونت فارسی معتبر → هر فونت موجود (با هشدار)."""
    if "p" in _font_cache:
        return _font_cache["p"]
    cands = ([cfg.font_path] if cfg.font_path else []) + FONT_CANDIDATES
    existing = [c for c in cands if c and Path(c).exists()]
    chosen = next((c for c in existing if _supports_arabic(c)), None)
    if chosen is None and existing:
        chosen = existing[0]
    _font_cache["p"] = chosen
    return chosen


def font_ok() -> bool:
    """آیا فونت فعلی فارسی را درست نشان می‌دهد؟"""
    fp = font_path()
    return bool(fp and _supports_arabic(fp))


# Pillow اگر با raqm کامپایل شده باشد، خودش bidi و شکل‌دهی را انجام می‌دهد؛
# در آن حالت اعمال get_display یک‌بارِ اضافه است و متن را آینه می‌کند.
HAS_RAQM = bool(features.check("raqm"))


def shape(text: str) -> str:
    """شکل‌دهی حروف فارسی برای رندر در Pillow.

    • raqm موجود  → فقط reshape (چسباندن حروف)؛ ترتیب را Pillow می‌چیند.
    • raqm نبود   → reshape + get_display تا ترتیب دیداری درست شود.
    """
    if not _RTL:
        return text
    reshaped = arabic_reshaper.reshape(text)
    return reshaped if HAS_RAQM else get_display(reshaped)


def _font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    fp = font_path()
    if fp:
        try:
            return ImageFont.truetype(fp, size)
        except Exception:
            pass
    return ImageFont.load_default()


def _open(data: bytes | str) -> Image.Image:
    src = io.BytesIO(data) if isinstance(data, (bytes, bytearray)) else data
    img = Image.open(src)
    return img.convert("RGBA")


def _save(img: Image.Image, fmt: str = "PNG", quality: int = 92) -> bytes:
    out = io.BytesIO()
    if fmt.upper() == "JPEG":
        img.convert("RGB").save(out, "JPEG", quality=quality)
    else:
        img.save(out, fmt)
    return out.getvalue()


# ── استیکر ───────────────────────────────────────────────────────────────────
def to_sticker(data: bytes, size: int = 512) -> bytes:
    img = _open(data)
    img.thumbnail((size, size), Image.LANCZOS)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.paste(img, ((size - img.width) // 2, (size - img.height) // 2), img)
    return _save(canvas, "WEBP")


def square(data: bytes, size: int = 512, bg=(255, 255, 255, 255)) -> bytes:
    img = _open(data)
    img = ImageOps.pad(img, (size, size), color=bg, method=Image.LANCZOS)
    return _save(img)


# ── متن روی عکس (میم) ────────────────────────────────────────────────────────
def text_on_image(data: bytes, text: str, *, top: bool = False,
                  size_ratio: float = 0.09) -> bytes:
    img = _open(data)
    w, h = img.size
    font = _font(max(14, int(h * size_ratio)))
    draw = ImageDraw.Draw(img)
    lines = _wrap(shape(text), draw, font, int(w * 0.92))
    line_h = int(font.size * 1.25) if hasattr(font, "size") else 24
    total_h = line_h * len(lines) + 20
    box_y = 0 if top else h - total_h
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.rectangle([0, box_y, w, box_y + total_h], fill=(0, 0, 0, 120))
    img = Image.alpha_composite(img, overlay)
    draw = ImageDraw.Draw(img)
    y = box_y + 10
    for line in lines:
        tw = draw.textlength(line, font=font)
        draw.text(((w - tw) / 2, y), line, font=font, fill=(255, 255, 255, 255),
                  stroke_width=2, stroke_fill=(0, 0, 0, 255))
        y += line_h
    return _save(img, "PNG")


def _wrap(text: str, draw: ImageDraw.ImageDraw, font, max_w: int) -> list[str]:
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines[:6] or [""]


# ── فیلترها ──────────────────────────────────────────────────────────────────
def _glitch(img: Image.Image, strength: int = 4) -> Image.Image:
    w, h = img.size
    out = img.copy()
    for _ in range(strength * 6):
        y = int.from_bytes(os.urandom(2), "big") % max(1, h - 8)
        band = img.crop((0, y, w, min(h, y + 6)))
        dx = (int.from_bytes(os.urandom(1), "big") % 40) - 20
        out.paste(band, (dx, y))
    return out


def _fry(img: Image.Image) -> Image.Image:
    img = ImageEnhance.Color(img).enhance(2.4)
    img = ImageEnhance.Contrast(img).enhance(1.9)
    img = ImageEnhance.Sharpness(img).enhance(3.0)
    return _glitch(img, 2)


FILTERS: dict[str, Callable[[Image.Image], Image.Image]] = {
    "gray": lambda i: ImageOps.grayscale(i).convert("RGBA"),
    "invert": lambda i: ImageOps.invert(i.convert("RGB")).convert("RGBA"),
    "mirror": lambda i: ImageOps.mirror(i),
    "flip": lambda i: ImageOps.flip(i),
    "zoom": lambda i: i.crop((int(i.width * .15), int(i.height * .15),
                              int(i.width * .85), int(i.height * .85)))
                       .resize(i.size, Image.LANCZOS),
    "frame": lambda i: ImageOps.expand(i, border=max(4, i.width // 25), fill=(255, 255, 255, 255)),
    "glitch": _glitch,
    "fry": _fry,
    "sun": lambda i: ImageEnhance.Brightness(i).enhance(1.4),
}


def apply_filter(data: bytes, name: str) -> bytes:
    fn = FILTERS.get(name)
    if not fn:
        raise KeyError(name)
    return _save(fn(_open(data)), "PNG")


# ── پروفایل با ساعت زنده ─────────────────────────────────────────────────────
def clock_pfp(base: bytes | None, now: datetime | None = None,
              size: int = 640) -> bytes:
    """عکس پروفایل با ساعت و تاریخ روی آن (برای F-C03)."""
    now = now or datetime.now()
    if base:
        img = _open(base)
        img = ImageOps.fit(img, (size, size), Image.LANCZOS)
    else:
        img = Image.new("RGBA", (size, size), (20, 26, 46, 255))
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.rectangle([0, size * 0.62, size, size], fill=(0, 0, 0, 135))
    img = Image.alpha_composite(img, overlay)
    draw = ImageDraw.Draw(img)
    clock = now.strftime("%H:%M")
    date = shape(now.strftime("%Y/%m/%d"))
    f1 = _font(int(size * 0.26))
    f2 = _font(int(size * 0.075))
    tw = draw.textlength(clock, font=f1)
    draw.text(((size - tw) / 2, size * 0.60), clock, font=f1,
              fill=(255, 255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0, 220))
    tw2 = draw.textlength(date, font=f2)
    draw.text(((size - tw2) / 2, size * 0.86), date, font=f2, fill=(220, 230, 255, 255))
    return _save(img, "PNG")


def thumbnail(data: bytes, size: int = 320) -> bytes:
    img = _open(data)
    img.thumbnail((size, size), Image.LANCZOS)
    return _save(img, "JPEG")


# ── حذف پس‌زمینه (بدون سرویس بیرونی) ────────────────────────────────────────
def remove_bg(data: bytes, tolerance: int = 34, size: int | None = 512) -> bytes:
    """حذف پس‌زمینه‌ی یکدست با flood-fill از لبه‌ها.

    برای عکس‌هایی که پس‌زمینه‌ی نسبتاً یکرنگ دارند (عکس محصول، اسکرین‌شات،
    کارتون) خیلی خوب کار می‌کند. برای عکس‌های شلوغ، سرویس/مدل لازم است.
    """
    from collections import Counter, deque

    img = _open(data).convert("RGBA")
    if size:
        img.thumbnail((size, size), Image.LANCZOS)
    w, h = img.size
    px = img.load()

    # رنگ غالب حاشیه
    border = [px[x, 0] for x in range(0, w, max(1, w // 40))]
    border += [px[x, h - 1] for x in range(0, w, max(1, w // 40))]
    border += [px[0, y] for y in range(0, h, max(1, h // 40))]
    border += [px[w - 1, y] for y in range(0, h, max(1, h // 40))]
    ref = Counter((r, g, b) for r, g, b, _a in border).most_common(1)[0][0]

    def near(c: tuple[int, int, int, int]) -> bool:
        return (abs(c[0] - ref[0]) + abs(c[1] - ref[1]) + abs(c[2] - ref[2])) <= tolerance * 3

    seen = bytearray(w * h)
    q: deque[tuple[int, int]] = deque()
    for x in range(w):
        for y in (0, h - 1):
            if not seen[y * w + x] and near(px[x, y]):
                seen[y * w + x] = 1
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if not seen[y * w + x] and near(px[x, y]):
                seen[y * w + x] = 1
                q.append((x, y))

    while q:
        x, y = q.popleft()
        px[x, y] = (0, 0, 0, 0)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and not seen[ny * w + nx] and near(px[nx, ny]):
                seen[ny * w + nx] = 1
                q.append((nx, ny))
    return _save(img, "PNG")


def alpha_ratio(data: bytes) -> float:
    """درصد پیکسل‌های شفاف (برای نمایش «چقدر پس‌زمینه رفت»)."""
    img = _open(data).convert("RGBA")
    hist = img.getchannel("A").histogram()
    total = sum(hist)
    if not total:
        return 0.0
    return round(hist[0] / total, 3)


# ── F8: میم‌ساز (متن بالا/پایین به سبک impact) ─────────────────────────────
def meme(data: bytes, top: str = "", bottom: str = "",
         size: int = 1024) -> bytes:
    """متن سفید با حاشیه‌ی مشکی، بالا و پایین عکس — کلاسیک میم."""
    img = _open(data).convert("RGB")
    img.thumbnail((size, size), Image.LANCZOS)
    d = ImageDraw.Draw(img)
    w, h = img.size
    fs = max(18, int(w / max(10, min(len(top or "x"), len(bottom or "x")) * 0.9)))
    fs = min(fs, int(h / 6))
    font = _font(fs)
    stroke = max(2, fs // 14)

    def draw_block(text: str, y: int) -> None:
        if not text.strip():
            return
        lines = _wrap(shape(text.upper() if text.isascii() else text), d, font, w - 20)
        total = len(lines) * (fs + 6)
        yy = y if y == 10 else y - total
        for line in lines:
            tw = d.textlength(line, font=font)
            d.text(((w - tw) / 2, yy), line, font=font, fill=(255, 255, 255),
                   stroke_width=stroke, stroke_fill=(0, 0, 0))
            yy += fs + 6

    draw_block(top, 10)
    draw_block(bottom, h - 10)
    return _save(img, "PNG")


# ── E9: پوستر پروفایل (رنگ/شمارنده/متن) — بدون هیچ API ────────────────────
POSTER_COLORS: dict[str, tuple[int, int, int]] = {
    "شب": (16, 20, 38), "اقیانوس": (12, 46, 84), "جنگل": (18, 52, 40),
    "غروب": (86, 34, 52), "زغال": (28, 28, 30), "طلایی": (96, 74, 24),
}


def poster_pfp(big: str, small: str = "", bg: str | tuple[int, int, int] = "شب",
               size: int = 640, accent: tuple[int, int, int] = (255, 255, 255)) -> bytes:
    """عکس پروفایل ساده و تمیز: یک متن بزرگ در مرکز و یک زیرنویس.

    کاربردها: شمارنده (۱۲ روز)، نقل‌قول، اسم، حالت روحی. آفلاین و بدون سرویس.
    """
    color = POSTER_COLORS.get(bg, bg) if isinstance(bg, str) else bg
    img = Image.new("RGB", (size, size), color)
    d = ImageDraw.Draw(img)
    # گرادیان ملایم برای اینکه تخت نباشد
    for y in range(size):
        k = y / size
        d.line([(0, y), (size, y)],
               fill=(int(color[0] * (1 - 0.35 * k)), int(color[1] * (1 - 0.35 * k)),
                     int(color[2] * (1 - 0.35 * k))))

    big = (big or "").strip()
    if len(big) <= 4:
        fs = int(size * 0.42)
    elif len(big) <= 12:
        fs = int(size * 0.20)
    else:
        fs = int(size * 0.11)
    font_big = _font(fs)
    lines = _wrap(shape(big), d, font_big, int(size * 0.9))
    yy = (size - len(lines) * (fs + 8)) // 2
    for line in lines:
        tw = d.textlength(line, font=font_big)
        d.text(((size - tw) / 2, yy), line, font=font_big, fill=accent)
        yy += fs + 8

    if small.strip():
        fs2 = max(16, int(size * 0.055))
        font_small = _font(fs2)
        tw = d.textlength(shape(small), font=font_small)
        d.text(((size - tw) / 2, yy + 10), shape(small), font=font_small,
               fill=(210, 214, 230))
    return _save(img, "PNG")

```


## `core/extras.py`  (13260 بایت)

```python
# -*- coding: utf-8 -*-
"""قابلیت‌های تازه تلگرام + ابزارهای تکمیلی.

• افکت پیام (🎉🔥❤️💩) با effect id
• ری‌اکشن (معمولی و پریمیوم) و ری‌اکشن بزرگ
• اسپویلر
• «درافت زنده» (تایپ با متن واقعی، بدون ارسال پیام)
• استوری
• ماشین‌حساب امن، QR، PDF، OCR
"""
from __future__ import annotations

import ast
import io
import math
import operator
import random
import shutil

# ── افکت‌های پیام (فقط در چت خصوصی) ────────────────────────────────────────
EFFECTS: dict[str, int] = {
    "🔥": 5104841245755180586, "👍": 5107584321108051014,
    "👎": 5104858069142078462, "❤️": 5159385139981059251,
    "🎉": 5046509860389126442, "💩": 5046589136895476101,
    "🎊": 5041819580008236993, "🎈": 5046284769743077765,
    "🎆": 5044101728060834560, "🙏": 5066712811023894584,
    "👌": 5066947642655769508, "🕊": 5095856784057303751,
    "🤡": 4988252812317033130, "🍾": 4961122255527478034,
    "💋": 4963232093787128618, "😈": 4960944078809203417,
    "🎂": 5055413967543861653, "🦄": 5089416218603946547,
}

REACTIONS = ["❤️", "👍", "🔥", "🎉", "😂", "😍", "🤯", "🙏", "👏", "💯",
             "🤔", "😢", "😡", "🕊", "🍾", "🤩", "😴", "💔"]


def effect_id(emoji: str) -> int | None:
    return EFFECTS.get(emoji)


async def send_with_effect(client, chat, text: str, emoji: str = "🎉",
                           silent: bool = False) -> bool:
    """پیام با افکت. اگر لایه/کلاینت پشتیبانی نکند، پیام معمولی می‌فرستد."""
    eid = effect_id(emoji)
    if eid:
        try:
            await client.send_message(chat, text, effect=eid, silent=silent)
            return True
        except TypeError:
            pass
        except Exception:                                      # noqa: BLE001
            pass
    await client.send_message(chat, text, silent=silent)
    return False


async def react(client, chat, msg_id: int, emoji: str = "🔥", big: bool = False,
                custom_doc_id: int | None = None) -> None:
    """ری‌اکشن روی پیام؛ با custom_doc_id ری‌اکشن پریمیوم (ایموجی سفارشی)."""
    from telethon.tl.functions.messages import SendReactionRequest
    from telethon.tl.types import ReactionCustomEmoji, ReactionEmoji

    reaction = ([ReactionCustomEmoji(document_id=custom_doc_id)] if custom_doc_id
                else [ReactionEmoji(emoticon=emoji)])
    await client(SendReactionRequest(peer=chat, msg_id=msg_id, reaction=reaction, big=big))


def spoiler(text: str) -> str:
    """متن مخفی تا کلیک (HTML)."""
    return f"<tg-spoiler>{text}</tg-spoiler>"


async def ghost_draft(client, chat, text: str, seconds: float = 6.0) -> bool:
    """«درافت زنده»: متن در چت مخاطب دیده می‌شود بدون ارسال پیام.

    در برخی نسخه‌های کلاینت فقط برای ربات‌ها فعال است؛ در صورت خطا False برمی‌گردد.
    """
    from telethon.tl.functions.messages import SetTypingRequest
    from telethon.tl.types import (SendMessageCancelAction,
                                   SendMessageTextDraftAction, TextWithEntities)
    try:
        act = SendMessageTextDraftAction(
            text=TextWithEntities(text=text, entities=[]),
            can_stop=True, keep_on_stop=False, random_id=random.getrandbits(63))
        await client(SetTypingRequest(peer=chat, action=act))
        import asyncio
        await asyncio.sleep(seconds)
        return True
    except Exception:                                          # noqa: BLE001
        return False
    finally:
        try:
            await client(SetTypingRequest(peer=chat, action=SendMessageCancelAction()))
        except Exception:                                      # noqa: BLE001
            pass


async def post_story(client, photo: bytes, caption: str = "", hours: int = 24) -> bool:
    """استوری عکس روی اکانت خودت."""
    from telethon.tl.functions.stories import SendStoryRequest
    from telethon.tl.types import InputMediaUploadedPhoto, InputPrivacyValueAllowAll
    try:
        uploaded = await client.upload_file(io.BytesIO(photo))
        await client(SendStoryRequest(
            peer="me",
            media=InputMediaUploadedPhoto(file=uploaded),
            privacy_rules=[InputPrivacyValueAllowAll()],
            caption=caption, period=hours * 3600))
        return True
    except Exception:                                          # noqa: BLE001
        return False


# ── ماشین‌حساب امن ─────────────────────────────────────────────────────────
_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod,
        ast.FloorDiv: operator.floordiv, ast.USub: operator.neg, ast.UAdd: operator.pos}
_FUNCS = {"sqrt": math.sqrt, "sin": math.sin, "cos": math.cos, "tan": math.tan,
          "log": math.log, "log10": math.log10, "abs": abs, "round": round,
          "floor": math.floor, "ceil": math.ceil, "pi": math.pi, "e": math.e}


def calc(expr: str) -> float:
    """ماشین‌حساب بدون eval — فقط عملیات ریاضی مجاز."""
    digits = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
    expr = (expr.translate(digits).replace("×", "*").replace("÷", "/")
                .replace("^", "**").replace("٫", ".").strip())
    if not expr or len(expr) > 200:
        raise ValueError("عبارت نامعتبر")
    tree = ast.parse(expr, mode="eval")

    def ev(node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
            return _OPS[type(node.op)](ev(node.left), ev(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
            return _OPS[type(node.op)](ev(node.operand))
        if isinstance(node, ast.Name) and node.id in _FUNCS:
            return float(_FUNCS[node.id])
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) \
                and node.func.id in _FUNCS:
            return float(_FUNCS[node.func.id](*[ev(a) for a in node.args]))
        raise ValueError("عملیات مجاز نیست")

    try:
        out = ev(tree)
    except OverflowError as e:
        raise ValueError("عدد خیلی بزرگ است") from e
    if abs(out) > 1e15:
        raise ValueError("عدد خیلی بزرگ است")
    return out


def fmt_num(x: float) -> str:
    return str(int(x)) if float(x).is_integer() else f"{x:,.6g}"


# ── QR ─────────────────────────────────────────────────────────────────────
def qr_png(text: str, box: int = 8) -> bytes:
    import qrcode
    qr = qrcode.QRCode(box_size=box, border=2)
    qr.add_data(text)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


# ── PDF ────────────────────────────────────────────────────────────────────
def pdf_merge(files: list[bytes]) -> bytes:
    from pypdf import PdfReader, PdfWriter
    writer = PdfWriter()
    for raw in files:
        reader = PdfReader(io.BytesIO(raw))
        for page in reader.pages:
            writer.add_page(page)
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


def pdf_split(raw: bytes, page: int) -> bytes:
    """صفحه‌ی n (از ۱) را جدا می‌کند."""
    from pypdf import PdfReader, PdfWriter
    reader = PdfReader(io.BytesIO(raw))
    if not 1 <= page <= len(reader.pages):
        raise IndexError(f"این PDF {len(reader.pages)} صفحه دارد")
    writer = PdfWriter()
    writer.add_page(reader.pages[page - 1])
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


def pdf_info(raw: bytes) -> dict[str, int]:
    from pypdf import PdfReader
    r = PdfReader(io.BytesIO(raw))
    return {"pages": len(r.pages), "size": len(raw)}


# ── OCR ────────────────────────────────────────────────────────────────────
def ocr_available() -> bool:
    return shutil.which("tesseract") is not None


def ocr(raw: bytes, lang: str = "fas+eng") -> str:
    if not ocr_available():
        raise RuntimeError("موتور OCR نصب نیست: sudo apt install tesseract-ocr tesseract-ocr-fas")
    import pytesseract
    from PIL import Image
    return pytesseract.image_to_string(Image.open(io.BytesIO(raw)), lang=lang).strip()


def capabilities() -> dict[str, bool]:
    return {
        "effects": True,
        "reactions": True,
        "spoiler": True,
        "draft": True,
        "story": True,
        "qr": True,
        "pdf": True,
        "ocr": ocr_available(),
    }


# ── A16: انیمیشن تمام‌صفحه‌ی ایموجی (SendMessageEmojiInteraction) ─────────────
def interaction_json(emoji: str = "🎉", count: int = 1) -> str:
    """ساخت payload انیمیشن؛ ساختار رسمی تلگرام: {"v":1,"a":[{"t":ms,"i":emoji}]}."""
    import json
    frames = [{"t": i * 250, "i": emoji} for i in range(count)]
    return json.dumps({"v": 1, "a": frames}, ensure_ascii=False)


async def emoji_interaction(client, chat, msg_id: int, emoji: str = "🎉",
                            count: int = 1) -> bool:
    """انیمیشن ایموجی روی یک پیام مشخص (همان چیزی که با «❤» توی چت می‌بینی).

    تلگرام این متد را بین لایه‌ها جابه‌جا/حذف کرده است، پس دو مسیر امتحان می‌شود:
    ۱) RPC  messages.sendMessageEmojiInteraction  (اگر لایه‌ی فعلی داشته باشد)
    ۲) فرستادن همان ساختار به‌عنوان «اکشن» چت (راه سازگار با لایه‌های تازه)
    """
    from telethon.tl import functions as F
    from telethon.tl.types import DataJSON, SendMessageEmojiInteraction as Action
    payload = DataJSON(data=interaction_json(emoji, count))

    rpc = getattr(getattr(F, "messages", None), "SendMessageEmojiInteractionRequest", None)
    if rpc is not None:
        try:
            await client(rpc(peer=chat, msg_id=msg_id, emoticon=emoji,
                             interaction=payload))
            return True
        except Exception:                                      # noqa: BLE001
            pass
    try:
        await client.action(chat, Action(emoticon=emoji, msg_id=msg_id,
                                         interaction=payload))
        return True
    except Exception:                                          # noqa: BLE001
        return False


# ── I8: کوتاه‌کننده لینک و پیست‌بین ────────────────────────────────────────
def is_url(text: str) -> bool:
    t = text.strip()
    return t.startswith(("http://", "https://")) and " " not in t


def _http(url: str, data: bytes | None = None, timeout: float = 12.0) -> str:
    import urllib.request
    req = urllib.request.Request(url, data=data,
                                 headers={"User-Agent": "matin-bot/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:   # noqa: S310
        return r.read().decode("utf-8", "replace")


def shorten(url: str) -> str:
    """کوتاه‌کردن لینک با is.gd (بدون کلید)."""
    if not is_url(url):
        raise ValueError("لینک باید با http:// یا https:// شروع شود")
    from urllib.parse import quote
    out = _http("https://is.gd/create.php?format=simple&url=" + quote(url, safe=""))
    out = out.strip()
    if not out.startswith("http"):
        raise RuntimeError("سرویس کوتاه‌کننده پاسخ نداد")
    return out


def pastebin(text: str) -> str:
    """گذاشتن متن روی paste.rs و برگرداندن لینک."""
    if not text.strip():
        raise ValueError("متن خالی است")
    out = _http("https://paste.rs", data=text.encode("utf-8")).strip()
    if not out.startswith("http"):
        raise RuntimeError("سرویس پیست پاسخ نداد")
    return out

```


## `core/texttools.py`  (17147 بایت)

```python
# -*- coding: utf-8 -*-
"""ابزارهای متنی متین: ایموجی‌گذاری، غلط‌گیری، بازنویسی سبک، ترجمه، آمار.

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
    "poetic": ("🌙 ", "\n\n— از دفتر دل، با مهرِ متین"),
    "news": ("📰 خبرگزاری متین | ", "\n\n(پایان خبر)"),
    "meme": ("😂 ", " 😂😂 خب که چی"),
    "child": ("مامانی می‌گه: ", " 🍼"),
    "formal": ("", "\n\nبا احترام، متین"),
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

```


## `core/profile.py`  (9243 بایت)

```python
# -*- coding: utf-8 -*-
"""پروفایل پویا: بیو با ساعت، نام چرخشی، عکس با ساعت، چرخش خودکار،
کلون کردن پروفایل یک نفر و بازگشت (revert).

همه‌ی توابع «خالص» (render_*) تست دارند و توابع اجرایی با client تزریقی کار می‌کنند.
"""
from __future__ import annotations

import io
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from core import media
from core.db import db

WEEKDAYS_FA = ["دوشنبه", "سه‌شنبه", "چهارشنبه", "پنجشنبه", "جمعه", "شنبه", "یکشنبه"]
MONTHS_FA = ["فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
             "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند"]


def _weekday(now: datetime) -> str:
    return WEEKDAYS_FA[now.weekday()]


def g2j(gy: int, gm: int, gd: int) -> tuple[int, int, int]:
    """تبدیل میلادی → شمسی (الگوریتم استاندارد، بدون وابستگی)."""
    g_d_m = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    if gy > 1600:
        jy, gy = 979, gy - 1600
    else:
        jy, gy = 0, gy - 621
    gy2 = gy + 1 if gm > 2 else gy
    days = (365 * gy + (gy2 + 3) // 4 - (gy2 + 99) // 100 + (gy2 + 399) // 400
            - 80 + gd + g_d_m[gm - 1])
    jy += 33 * (days // 12053)
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365
    if days < 186:
        return jy, 1 + days // 31, 1 + days % 31
    return jy, 7 + (days - 186) // 30, 1 + (days - 186) % 30


def jdate(now: datetime) -> str:
    """۱۴۰۵/۰۹/۰۱"""
    jy, jm, jd = g2j(now.year, now.month, now.day)
    return f"{jy}/{jm:02d}/{jd:02d}"


def render_bio(template: str, now: datetime | None = None, name: str = "",
               username: str = "") -> str:
    """{time} {date} {weekday} {name} {username} {month}"""
    now = now or datetime.now()
    _jy, jm, _jd = g2j(now.year, now.month, now.day)
    return (template
            .replace("{time}", now.strftime("%H:%M"))
            .replace("{date}", jdate(now))
            .replace("{weekday}", _weekday(now))
            .replace("{month}", MONTHS_FA[jm - 1])
            .replace("{name}", name)
            .replace("{username}", username))[:70]      # سقف بیوی تلگرام


def render_name(template: str, now: datetime | None = None, base_name: str = "") -> str:
    now = now or datetime.now()
    out = (template.replace("{time}", now.strftime("%H:%M"))
                   .replace("{hh}", now.strftime("%H"))
                   .replace("{name}", base_name)
                   .replace("{weekday}", _weekday(now))
                   .replace("{date}", jdate(now)))
    return out.strip()[:64]                            # سقف نام تلگرام


# ── اجرا روی اکانت ──────────────────────────────────────────────────────────
async def apply_bio(client, bio: str) -> bool:
    from telethon.tl.functions.account import UpdateProfileRequest
    await client(UpdateProfileRequest(about=bio[:70]))
    return True


async def apply_name(client, first_name: str, last_name: str = "") -> bool:
    from telethon.tl.functions.account import UpdateProfileRequest
    await client(UpdateProfileRequest(first_name=first_name[:64],
                                      last_name=last_name[:64]))
    return True


async def apply_photo(client, png: bytes) -> bool:
    from telethon.tl.functions.photos import UploadProfilePhotoRequest
    uploaded = await client.upload_file(io.BytesIO(png))
    await client(UploadProfilePhotoRequest(file=uploaded))
    return True


async def snapshot(client) -> dict[str, Any]:
    """از پروفایل فعلی عکس می‌گیرد تا revert ممکن باشد."""
    from telethon.tl.functions.users import GetFullUserRequest
    me = await client.get_me()
    about = ""
    try:
        full = await client(GetFullUserRequest(me.id))
        about = getattr(full.full_user, "about", "") or ""
    except Exception:                                          # noqa: BLE001
        pass
    photo = None
    try:
        raw = await client.download_profile_photo("me", file=bytes)
        photo = raw.hex() if raw else None            # برای ذخیره در JSON
    except Exception:                                          # noqa: BLE001
        pass
    snap = {"first_name": me.first_name or "", "last_name": me.last_name or "",
            "about": about, "photo_hex": photo}
    await db.save_profile_snap(int(me.id), snap)
    return snap


async def revert(client, uid: int) -> tuple[bool, str]:
    snap = await db.get_profile_snap(uid)
    if not snap:
        return False, "اسنپ‌شاتی از پروفایل قبلی ندارم."
    await apply_name(client, snap["first_name"], snap["last_name"])
    if snap.get("about"):
        await apply_bio(client, snap["about"])
    if snap.get("photo_hex"):
        await apply_photo(client, bytes.fromhex(snap["photo_hex"]))
    return True, "✅ پروفایل به حالت قبل برگشت."


async def clone(client, uid: int, target: Any) -> tuple[bool, str]:
    """نام/بیو/عکس یک نفر را روی اکانت خودت کپی می‌کند (اول اسنپ‌شات)."""
    from telethon.tl.functions.users import GetFullUserRequest
    await snapshot(client)
    try:
        full = await client(GetFullUserRequest(target))
        about = getattr(full.full_user, "about", "") or ""
        user = full.users[0]
    except Exception as e:                                     # noqa: BLE001
        return False, f"❌ اطلاعات طرف خوانده نشد ({type(e).__name__})"
    await apply_name(client, user.first_name or "", user.last_name or "")
    if about:
        await apply_bio(client, about)
    try:
        photo = await client.download_profile_photo(target, file=bytes)
        if photo:
            await apply_photo(client, media.square(photo, 640))
    except Exception:                                          # noqa: BLE001
        pass
    return True, "🎭 پروفایل کپی شد. با «revert» برمی‌گردی."


# ── چرخش خودکار ─────────────────────────────────────────────────────────────
@dataclass
class RotateState:
    last_minute: str = ""
    last_photo: float = 0.0
    last_story: str = ""        # تاریخ شمسی آخرین استوری خودکار


async def rotate_once(client, settings: dict[str, Any], uid: int,
                      state: RotateState, now: datetime | None = None) -> list[str]:
    """هر دقیقه صدا زده می‌شود؛ فقط وقتی لازم است تغییر می‌دهد.

    خروجی: فهرست کارهایی که انجام شد (برای لاگ/تست).
    """
    now = now or datetime.now()
    done: list[str] = []
    minute_key = now.strftime("%Y%m%d%H%M")

    bio_tpl = settings.get("profile.bio") or ""
    name_tpl = settings.get("profile.name") or "{name}"

    if bio_tpl and state.last_minute != minute_key:
        new_bio = render_bio(bio_tpl, now)
        try:
            await apply_bio(client, new_bio)
            done.append(f"bio={new_bio}")
        except Exception:                                      # noqa: BLE001
            pass

    if "{time}" in name_tpl or "{hh}" in name_tpl:
        me = await client.get_me()
        base = (me.first_name or "").split("|")[0].strip()
        new_name = render_name(name_tpl, now, base)
        if new_name and new_name != (me.first_name or ""):
            try:
                await apply_name(client, new_name, me.last_name or "")
                done.append(f"name={new_name}")
            except Exception:                                  # noqa: BLE001
                pass

    if settings.get("profile.story_daily"):
        from core import extras
        day_key = now.strftime("%Y%m%d")
        if state.last_story != day_key:
            try:
                ok = await extras.post_story(client, media.clock_pfp(None, now),
                                             "🤖 استوری روزانه‌ی متین")
                if ok:
                    state.last_story = day_key
                    done.append("story=daily")
            except Exception:                                  # noqa: BLE001
                pass

    if settings.get("profile.clock"):
        import time
        every = max(900, int(settings.get("profile.rotate_min", 60)) * 60)
        if time.time() - state.last_photo >= every:
            try:
                await apply_photo(client, media.clock_pfp(None, now))
                state.last_photo = time.time()
                done.append("photo=clock")
            except Exception:                                  # noqa: BLE001
                pass

    state.last_minute = minute_key
    return done

```


## `core/llm.py`  (5687 بایت)

```python
# -*- coding: utf-8 -*-
"""پل اتصال به سرویس هوش مصنوعی/ترجمه (اختیاری).

بدون کلید هم ربات کار می‌کند: امکانات قاعده‌محور (ایموجی، غلط‌گیری ساده، سبک‌های
آماده) آفلاین اجرا می‌شوند؛ فقط ترجمه‌ی واقعی و بازنویسی هوشمند به کلید نیاز دارند.
"""
from __future__ import annotations

import json
from typing import Any

import aiohttp

from config import cfg


class NotConfigured(RuntimeError):
    """سرویس بیرونی تنظیم نشده است."""


FA_HINT = ("🔌 این قابلیت به سرویس بیرونی نیاز دارد.\n"
           "کلید `OPENAI_API_KEY` (برای بازنویسی/خلاصه) یا `TRANSLATE_URL` "
           "(مثلاً LibreTranslate) را در `.env` بگذار.")


async def _post(url: str, payload: dict[str, Any], headers: dict[str, str],
                timeout: int = 45) -> dict[str, Any]:
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=timeout)) as s:
        async with s.post(url, json=payload, headers=headers) as r:
            if r.status != 200:
                raise NotConfigured(f"سرویس خطا داد: HTTP {r.status}")
            return await r.json()


async def chat(prompt: str, system: str = "", temperature: float = 0.7,
               max_tokens: int = 700) -> str:
    """فراخوانی مدل سازگار با OpenAI."""
    if not cfg.llm_key:
        raise NotConfigured(FA_HINT)
    msgs = ([{"role": "system", "content": system}] if system else []) + \
           [{"role": "user", "content": prompt}]
    data = await _post(
        f"{cfg.llm_base.rstrip('/')}/chat/completions",
        {"model": cfg.llm_model, "messages": msgs,
         "temperature": temperature, "max_tokens": max_tokens},
        {"Authorization": f"Bearer {cfg.llm_key}"},
    )
    try:
        return data["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError) as e:
        raise NotConfigured("پاسخ نامعتبر از مدل") from e


def translate_sync_free(text: str, target: str = "en", source: str = "auto",
                        timeout: float = 12.0) -> str:
    """ترجمه‌ی بدون کلید با نقطه‌ی عمومی translate.googleapis.com (gtx).

    این مسیر به کلید نیاز ندارد و به‌عنوان «حداقل کارکرد» استفاده می‌شود؛ اگر
    شبکه بسته باشد استثنا می‌دهد و لایه‌ی بالا پیام روشن نشان می‌دهد.
    """
    import urllib.parse
    import urllib.request
    q = urllib.parse.quote(text[:4000])
    url = ("https://translate.googleapis.com/translate_a/single"
           f"?client=gtx&sl={source}&tl={target}&dt=t&q={q}")
    req = urllib.request.Request(url, headers={"User-Agent": "matin-bot/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:      # noqa: S310
        data = json.loads(r.read().decode("utf-8", "replace"))
    parts = [seg[0] for seg in (data[0] or []) if seg and seg[0]]
    out = "".join(parts).strip()
    if not out:
        raise NotConfigured("سرویس ترجمه پاسخ خالی داد")
    return out


async def translate(text: str, target: str = "fa", source: str = "auto") -> str:
    """ترجمه: LibreTranslate → مدل → مسیر بدون کلید (gtx) → پیشنهاد کلید."""
    if cfg.translate_url:
        data = await _post(cfg.translate_url,
                           {"q": text, "source": source, "target": target, "format": "text"},
                           {"Content-Type": "application/json"})
        if "translatedText" in data:
            return data["translatedText"]
    if cfg.llm_key:
        try:
            return await chat(
                f"این متن را به زبان «{target}» ترجمه کن، فقط ترجمه را بنویس:\n\n{text}",
                "تو یک مترجم حرفه‌ای هستی.")
        except NotConfigured:
            pass
    try:
        import asyncio
        return await asyncio.to_thread(translate_sync_free, text, target, source)
    except Exception:                                          # noqa: BLE001
        raise NotConfigured(FA_HINT)


async def rewrite(text: str, style: str) -> str:
    if not cfg.llm_key:
        raise NotConfigured(FA_HINT)
    return await chat(
        f"متن زیر را به سبک «{style}» بازنویسی کن، فقط متن نهایی را بنویس:\n\n{text}",
        "تو نویسنده‌ی خلاق فارسی هستی.")


async def correct(text: str) -> str:
    if not cfg.llm_key:
        raise NotConfigured(FA_HINT)
    return await chat(
        f"متن زیر را از نظر املا، نیم‌فاصله و نقطه‌گذاری تصحیح کن و فقط نسخه‌ی "
        f"درست را بنویس:\n\n{text}",
        "تو ویراستار فارسی هستی.")


async def summarize(text: str, max_words: int = 120) -> str:
    if not cfg.llm_key:
        raise NotConfigured(FA_HINT)
    return await chat(
        f"این گفتگو را در حداکثر {max_words} کلمه خلاصه کن؛ تصمیم‌ها و کارهای "
        f"معلوم را جدا بنویس:\n\n{text}",
        "تو دستیار تحلیل گفتگو هستی.")


def available() -> dict[str, bool]:
    return {"llm": bool(cfg.llm_key),
            "translate": True,          # مسیر بدون کلید همیشه هست (اگر شبکه باز باشد)
            "translate_keyed": bool(cfg.translate_url or cfg.llm_key)}

```


## `bot/app.py`  (64209 بایت)

```python
# -*- coding: utf-8 -*-
"""ربات متین — رابط دکمه‌ای کامل (aiogram 3).

اصل طراحی: هیچ‌جا کاربر آی‌دی نمی‌زند. یا دکمه می‌زند، یا از لیست چت‌های
خودش انتخاب می‌کند، یا متن را می‌فرستد.
"""
from __future__ import annotations

import asyncio
import io
import logging
from datetime import datetime

from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (BufferedInputFile, CallbackQuery, Message,
                           ReplyKeyboardRemove)

from bot import keyboards as K, mafia_ui
from config import cfg
from core import backup, extras, games, gifts, grouptools, llm, media, profile
from core import settings as S
from core import texttools
from core.accounts import manager
from core.db import db

log = logging.getLogger("matin.bot")
router = Router()


class Flow(StatesGroup):
    phone = State()
    code = State()
    password = State()
    text = State()          # ورودی متنی برای ابزارها
    game = State()          # ورودی بازی (وردل/حدس عدد)
    bio = State()


# ── متن دسته‌ها ─────────────────────────────────────────────────────────────
def cat_text(code: str) -> tuple[str, "K.KB | None"]:
    s_pick = "👉 اول اکشن را انتخاب کن، بعد چت مقصد را از لیست خودت."
    table = {
        "A": ("⌨️ <b>اکشن‌های جعلی</b>\n\nتلگرام ۱۸ نوع اکشن دارد؛ متین همه را بدون "
              "انجام کار واقعی نشان می‌دهد.\n" + s_pick, K.fake_menu()),
        "B": ("✍️ <b>نوشتن آرام</b>\n\n• <b>حرف‌به‌حرف</b>: یک پیام می‌فرستد و "
              "آرام‌آرام کاملش می‌کند (بدون اسپم).\n• <b>کلمه‌به‌کلمه</b>: هر کلمه "
              "یک پیام جدا با مکث دلخواه.\n\nسرعت در «تنظیمات» قابل تغییر است.",
              K.kb([[("✍️ حرف‌به‌حرف (تایپ‌کن)", "slow:tw")],
                    [("💬 کلمه‌به‌کلمه", "slow:wbw")],
                    [("⚙️ سرعت و مکث", "cat:K")], K.HOME])),
        "C": ("🎭 <b>متن</b>\n\nمتن را بفرست، بعد دکمه‌ی عمل را بزن.\n"
              "ایموجی‌گذاری و غلط‌گیری آفلاین کار می‌کنند؛ ترجمه و بازنویسی هوشمند "
              "به کلید سرویس نیاز دارند.",
              K.kb([[("😄 ایموجی‌گذاری", "tool:emoji"), ("✅ غلط‌گیری", "tool:correct")],
                    [("🌐 ترجمه", "tool:translate"), ("🎨 بازنویسی سبک", "tool:style")],
                    [("📊 آمار متن", "tool:stats")], K.HOME])),
        "D": ("🎮 <b>بازی</b>\n\nدوز با هوش مصنوعی (۳ سطح)، دوز دو نفره، وردل فارسی و "
              "حدس عدد. امتیازها ذخیره می‌شوند.", K.games_menu()),
        "E": ("👤 <b>پروفایل</b>\n\n• عکس با ساعت زنده\n• بیو پویا با {time} و {weekday}\n"
              "• چرخش خودکار (هر N دقیقه روی اکانت اجرا می‌شود)\n"
              "• کلون پروفایل یک نفر + بازگشت\n\n"
              "⚠️ تلگرام تعداد تغییر پروفایل را محدود می‌کند (FloodWait).",
              K.profile_menu()),
        "F": ("🖼 <b>عکس و استیکر</b>\n\nعکس را بفرست تا تبدیل شود.",
              K.kb([[("🗿 تبدیل به استیکر", "img:sticker"), ("🔤 متن روی عکس", "img:text")],
                    [("🎨 فیلترها", "img:filters")], K.HOME])),
        "G": ("🛡 <b>مدیریت گروه</b>\n\nاول گروه را انتخاب کن (از لیست خودت).\n"
              "بعد ضدلینک، ضدفوروارد، ضدفلود، خوش‌آمد، قفل‌ها و سقف اخطار را "
              "با دکمه روشن/خاموش کن.",
              K.kb([[("👥 انتخاب گروه", "grp:pick")], K.HOME])),
        "H": ("🧠 <b>آرشیو و جستجو</b>\n\nمتین پیام‌های اکانتت را ذخیره می‌کند تا "
              "بعداً جستجو کنی.\n• <b>جستجوی ساده</b>: عین کلمه را پیدا می‌کند.\n"
              "• <b>جستجوی معنایی</b>: با غلط املایی و شکل‌های دیگر کلمه هم می‌گیرد "
              "(n-gram + TF-IDF، بدون اینترنت).",
              K.kb([[("🔎 جستجو در آرشیو", "arch:search")],
                    [("🧠 جستجوی معنایی", "arch:sem")],
                    [("📦 خروجی HTML از آرشیو", "arch:export")],
                    [("🧾 خلاصه‌ی گفتگو (آفلاین)", "arch:sum")], K.HOME])),
        "I": ("🧰 <b>ابزار</b>\n\nماشین‌حساب (بدون eval، امن)، QR، PDF، OCR، "
              "پرسش از AI و امتیازها.", K.tools_menu()),
        "J": ("🔒 <b>حریم خصوصی</b>\n\nچت‌های مسدود (هیچ کاری در آن‌ها انجام نشود)، "
              "توقف اضطراری و قطع اتصال.", K.privacy_menu()),
        "K": ("⚙️ <b>تنظیمات و شخصی‌سازی</b>\n\nهر چیزی که «زمان» یا «شدت» دارد "
              "از همین‌جا با دکمه تغییر می‌کند.", K.settings_menu()),
        "L": ("🎁 <b>قابلیت‌های تازه تلگرام</b>\n\nافکت پیام (🎉🔥❤️💩)، اسپویلر، "
              "درافت زنده، ری‌اکشن و استوری.", K.effects_menu()),
    }
    return table.get(code, ("؟", K.back()))


# ── شروع ────────────────────────────────────────────────────────────────────
@router.message(CommandStart())
async def cmd_start(msg: Message) -> None:
    await db.upsert_user(msg.from_user.id, msg.from_user.username)  # type: ignore[union-attr]
    acc = await db.get_account(msg.from_user.id)
    txt = (
        "سلام! من <b>متین</b> هستم 🤖\n\n"
        "اول اکانتت را وصل کن؛ بعد همه‌ی ابزارها روی اکانت خودت فعال می‌شوند و "
        "می‌توانی از همین‌جا یا از داخل چت‌هایت با دکمه و دستور استفاده کنی.\n\n"
        "<i>توصیه‌ی امنیتی: برای این کار از اکانت دوم استفاده کن.</i>"
        if not acc else
        f"سلام {msg.from_user.first_name}! 👋\nاکانت <b>@{acc['username'] or acc['tg_id']}</b> "
        "متصل است. یکی از دسته‌ها را انتخاب کن:"
    )
    await msg.answer(txt, reply_markup=K.home(bool(acc),
                                              acc["username"] if acc else ""),
                     parse_mode="HTML")
    if await mafia_ui.flush_pending(msg.bot, msg.from_user.id):
        await msg.answer("🎭 نقش معطل‌مانده‌ی مافیا برایت فرستاده شد (بالا 👆)")


@router.callback_query(F.data == "home")
async def cb_home(cq: CallbackQuery) -> None:
    acc = await db.get_account(cq.from_user.id)
    await show(cq, "🏠 <b>منوی متین</b>\nیک دسته را انتخاب کن:",
               K.home(bool(acc), acc["username"] if acc else ""))


async def show(cq: CallbackQuery, text: str, kb=None) -> None:
    await cq.answer()
    try:
        await cq.message.edit_text(text, reply_markup=kb, parse_mode="HTML")  # type: ignore[union-attr]
    except Exception:                                             # noqa: BLE001
        try:
            await cq.message.answer(text, reply_markup=kb, parse_mode="HTML")  # type: ignore[union-attr]
        except Exception:                                         # noqa: BLE001
            log.exception("show failed")


# ── اتصال اکانت ─────────────────────────────────────────────────────────────
@router.callback_query(F.data == "acc:connect")
async def acc_connect(cq: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(Flow.phone)
    await show(cq, "🔗 <b>اتصال اکانت</b>\n\nشماره را با کد کشور بفرست (مثال: "
                   "<code>+4915123456789</code>).\n\n"
                   "⚠️ کد ورود را هیچ‌جا جز خود تلگرام وارد نکن.", K.back())


@router.message(Flow.phone)
async def acc_phone(msg: Message, state: FSMContext) -> None:
    phone = (msg.text or "").strip()
    if not phone.startswith("+") or len(phone) < 8:
        await msg.answer("شماره باید با + شروع شود. دوباره بفرست:")
        return
    ok, text = await manager.begin(msg.from_user.id, phone)
    try:
        await msg.delete()
    except Exception:                                             # noqa: BLE001
        pass
    if not ok:
        await msg.answer(text)
        return
    await state.set_state(Flow.code)
    await msg.answer(text)


@router.message(Flow.code)
async def acc_code(msg: Message, state: FSMContext) -> None:
    ok, text, status = await manager.submit_code(msg.from_user.id, msg.text or "")
    try:
        await msg.delete()
    except Exception:                                             # noqa: BLE001
        pass
    if status == "password":
        await state.set_state(Flow.password)
        await msg.answer(text)
        return
    await state.clear()
    await msg.answer(text, reply_markup=K.home(ok))


@router.message(Flow.password)
async def acc_password(msg: Message, state: FSMContext) -> None:
    ok, text, _ = await manager.submit_password(msg.from_user.id, msg.text or "")
    try:
        await msg.delete()
    except Exception:                                             # noqa: BLE001
        pass
    await state.clear()
    await msg.answer(text, reply_markup=K.home(ok))


@router.callback_query(F.data == "acc:info")
async def acc_info(cq: CallbackQuery) -> None:
    acc = await db.get_account(cq.from_user.id)
    if not acc:
        await show(cq, "اکانتی وصل نیست.", K.no_account())
        return
    w = manager.worker(cq.from_user.id)
    alive = "🟢 فعال" if w and w.running else "🔴 خاموش"
    await show(cq, f"👤 اکانت: <b>@{acc['username'] or acc['tg_id']}</b>\n"
                   f"وضعیت: {alive}\nشماره: <code>{acc['phone_mask']}</code>",
               K.kb([[("🔌 قطع اتصال", "acc:disconnect")], K.HOME]))


@router.callback_query(F.data == "acc:disconnect")
async def acc_disconnect(cq: CallbackQuery) -> None:
    await manager.disconnect(cq.from_user.id)
    await show(cq, "🔌 اکانت قطع و session حذف شد.", K.home(False))


# ── منوی دسته‌ها ───────────────────────────────────────────────────────────
@router.callback_query(F.data.startswith("cat:"))
async def cb_cat(cq: CallbackQuery) -> None:
    code = (cq.data or "cat:A").split(":")[1]
    text, kb = cat_text(code)
    await show(cq, text, kb)


@router.callback_query(F.data.startswith("todo:"))
async def cb_todo(cq: CallbackQuery) -> None:
    code = (cq.data or "todo:A").split(":")[1]
    await show(cq, f"🧩 بخش <b>{code}</b> در این نسخه اسکلت آماده دارد و قابلیت‌های "
                   f"اصلی‌اش پیاده شده‌اند؛ بقیه در فاز بعد اضافه می‌شود "
                   f"(نقشه راه در <code>FEATURES.md</code>).", K.back(f"cat:{code}"))


# ── A: اکشن جعلی ────────────────────────────────────────────────────────────
@router.callback_query(F.data.startswith("fake:"))
async def fake_pick(cq: CallbackQuery, state: FSMContext) -> None:
    action = (cq.data or "fake:typing").split(":")[1]
    w = manager.worker(cq.from_user.id)
    if not w:
        await show(cq, "اول اکانتت را وصل کن.", K.no_account())
        return
    chats = await w.recent_chats(10)
    await state.update_data(action=action)
    await show(cq, f"👀 اکشن: <b>{action}</b>\nچت مقصد را انتخاب کن:",
               K.chat_picker(chats, f"fake:{action}"))


def parse_pick(data: str) -> tuple[str, int]:
    """«pick:fake:typing:-100123» → («fake:typing», -100123)

    نکته: action خودش می‌تواند «:» داشته باشد، پس فقط آخرین بخش chat_id است.
    """
    rest = data.split(":", 1)[1]
    action, chat_id = rest.rsplit(":", 1)
    return action, int(chat_id)


@router.callback_query(F.data.startswith("pick:"))
async def pick_chat(cq: CallbackQuery, state: FSMContext) -> None:
    action, cid = parse_pick(cq.data or "")
    w = manager.worker(cq.from_user.id)
    if not w:
        await show(cq, "اکانت وصل نیست.", K.no_account())
        return
    if action.startswith("fake:"):
        act = action.split(":")[1]
        dur = int(w.settings.get("fake.duration", 60))
        try:
            await w.engine.fake_action(cid, act, dur, chat_id=cid)
            await show(cq, f"✅ «{act}» برای {dur} ثانیه در آن چت فعال شد.\n"
                           f"برای توقف: دکمه‌ی توقف یا دستور <code>.خاموش</code>.",
                       K.kb([[("🛑 توقف همه", "gimmick:stop")], K.HOME]))
        except Exception as e:                                    # noqa: BLE001
            await show(cq, f"⛔ نشد: {type(e).__name__}", K.back("cat:A"))
        return
    if action == "grp":
        await state.update_data(group_chat=cid)
        await refresh_group(cq, cid)
        return
    if action.startswith("eff:") or action in ("spoil", "draft"):
        mode = "effect" if action.startswith("eff:") else action
        await state.update_data(chat=cid, mode=mode)
        await state.set_state(Flow.text)
        label = {"effect": "متن پیام (با افکت ارسال می‌شود)",
                 "spoil": "متن مخفی (اسپویلر)", "draft": "متنِ درافت زنده"}[mode]
        await show(cq, f"✍️ {label} را بفرست:", K.back("cat:L"))
        return
    if action.startswith("slow:"):
        action = action.split(":", 1)[1]
        await state.update_data(chat=cid, mode=action)
        await state.set_state(Flow.text)
        await show(cq, "✍️ متن را بفرست؛ آرام‌آرام نوشته می‌شود.", K.back("cat:B"))
        return
    await show(cq, "؟", K.HOME)


@router.callback_query(F.data == "gimmick:stop")
async def gimmick_stop(cq: CallbackQuery) -> None:
    w = manager.worker(cq.from_user.id)
    n = w.engine.stop() if w and w.engine else 0
    await show(cq, f"🛑 {n} گیمیک متوقف شد." if n else "چیزی فعال نبود.", K.HOME)


# ── B: نوشتن آرام ───────────────────────────────────────────────────────────
@router.callback_query(F.data.startswith("slow:"))
async def slow_pick(cq: CallbackQuery, state: FSMContext) -> None:
    mode = (cq.data or "slow:tw").split(":")[1]
    w = manager.worker(cq.from_user.id)
    if not w:
        await show(cq, "اول اکانتت را وصل کن.", K.no_account())
        return
    chats = await w.recent_chats(10)
    await state.update_data(mode=mode)
    label = "حرف‌به‌حرف" if mode == "tw" else "کلمه‌به‌کلمه"
    await show(cq, f"✍️ {label} — چت مقصد:", K.chat_picker(chats, f"slow:{mode}"))


@router.message(Flow.text)
async def flow_text(msg: Message, state: FSMContext) -> None:
    data = await state.get_data()
    text = (msg.text or "").strip()
    if not text:
        return
    mode = data.get("mode")

    # ورودی متنی ابزارهای متن
    if mode in ("emoji", "correct", "translate", "style", "stats"):
        await state.update_data(last=text)
        await run_text_tool(msg, mode, text)
        return

    # ابزارهای متنی جدید (یک‌بارمصرف → بعدش state پاک می‌شود)
    if mode in ("calc", "qr", "ask", "effect", "spoil", "draft"):
        await state.clear()
        await run_text_extras(msg, mode, text, data)
        return

    # تایپینگ روی اکانت
    if mode in ("tw", "wbw"):
        w = manager.worker(msg.from_user.id)
        if not w:
            await state.clear()
            await msg.answer("اکانت وصل نیست.", reply_markup=K.no_account())
            return
        cid = int(data.get("chat") or 0)
        try:
            if mode == "tw":
                await w.engine.typewriter(cid, text, chat_id=cid)
                await msg.answer("✅ شروع شد: حرف‌به‌حرف در حال نوشتن است "
                                 "(همان پیام آرام‌آرام کامل می‌شود).",
                                 reply_markup=K.kb([[("🛑 توقف", "gimmick:stop")], K.HOME]))
            else:
                await w.engine.word_by_word(cid, text, chat_id=cid)
                await msg.answer("✅ شروع شد: هر کلمه یک پیام، با مکث تنظیم‌شده.",
                                 reply_markup=K.kb([[("🛑 توقف", "gimmick:stop")], K.HOME]))
        except Exception as e:                                    # noqa: BLE001
            await msg.answer(f"⛔ نشد: {type(e).__name__}",
                             reply_markup=K.back("cat:B"))
        await state.clear()
        return

    if mode == "arch":
        rows = await db.search(msg.from_user.id, text, 8)
        await state.clear()
        if not rows:
            await msg.answer("چیزی پیدا نشد.", reply_markup=K.back("cat:H"))
            return
        body = "\n\n".join(f"• {r['text'][:90]}" for r in rows)
        await msg.answer(f"🔎 {len(rows)} نتیجه:\n\n{body}",
                         reply_markup=K.back("cat:H"))
        return

    if mode == "sum":
        await state.clear()
        out = texttools.summarize(text, 3)
        await msg.answer(f"🧾 <b>خلاصه</b>\n\n{out}\n\n"
                         f"<i>کلیدواژه‌ها: {'، '.join(texttools.keywords(text, 5))}</i>",
                         reply_markup=K.back("cat:I"))
        return

    if mode == "poster":
        await state.clear()
        big, _, small = text.partition("|")
        png = media.poster_pfp(big.strip(), small.strip())
        await msg.answer_photo(BufferedInputFile(png, filename="poster.png"),
                               caption="🔢 آماده شد. برای قالب رنگی دیگر: "
                                       "«🎨 عکس رنگی».",
                               reply_markup=K.back("cat:E"))
        return

    if mode in ("short", "paste"):
        await state.clear()
        try:
            if mode == "short":
                out = await asyncio.to_thread(extras.shorten, text)
                body = f"🔗 <code>{out}</code>\n<i>{len(text)} → {len(out)} کاراکتر</i>"
            else:
                out = await asyncio.to_thread(extras.pastebin, text)
                body = f"📋 {out}\n<i>{len(text)} کاراکتر آپلود شد</i>"
            await msg.answer(body, reply_markup=K.back("cat:I"))
        except ValueError as e:
            await msg.answer(f"❌ {e}", reply_markup=K.back("cat:I"))
        except Exception as e:                                   # noqa: BLE001
            await msg.answer(f"❌ سرویس پاسخ نداد ({type(e).__name__}).",
                             reply_markup=K.back("cat:I"))
        return

    if mode == "sem":
        rows = await db.recent_msgs(msg.from_user.id, 800)
        await state.clear()
        if not rows:
            await msg.answer("آرشیوی نیست. اول کمی چت کن 😉", reply_markup=K.back("cat:H"))
            return
        docs = [r["text"] for r in rows]
        hits = backup.search(text, docs, top_k=6)
        if not hits:
            await msg.answer("چیزی نزدیک به این پیدا نشد.", reply_markup=K.back("cat:H"))
            return
        body = "\n\n".join(f"• <b>{round(sc * 100)}%</b> — {docs[i][:110]}"
                            for sc, i in hits)
        await msg.answer(f"🧠 <b>نزدیک‌ترین‌ها</b> به «{text}»:\n\n{body}",
                         reply_markup=K.back("cat:H"))
        return

    if mode == "bio":
        await S.set_value(msg.from_user.id, "profile.bio", text)
        await state.clear()
        await msg.answer("✅ قالب بیو ذخیره شد. جاهای خالی: "
                         "<code>{time}</code> <code>{date}</code> <code>{weekday}</code> "
                         "<code>{name}</code>", reply_markup=K.back("cat:E"))
        return

    await state.clear()


# ── C: ابزارهای متن ────────────────────────────────────────────────────────
@router.callback_query(F.data.startswith("tool:"))
async def tool_router(cq: CallbackQuery, state: FSMContext) -> None:
    tool = (cq.data or "tool:ping").split(":")[1]
    uid = cq.from_user.id
    if tool == "ping":
        await show(cq, "🏓 پونگ! ربات سالم است.", K.HOME)
        return
    if tool == "sum":
        await state.update_data(mode="sum")
        await state.set_state(Flow.text)
        await show(cq, "🧾 متن (یا چند پیام) را بفرست تا خلاصه‌اش کنم.\n"
                       "<i>آفلاین و بدون کلید کار می‌کند.</i>", K.back("cat:I"))
        return
    if tool == "short":
        await state.update_data(mode="short")
        await state.set_state(Flow.text)
        await show(cq, "🔗 لینک را بفرست تا کوتاه شود.", K.back("cat:I"))
        return
    if tool == "paste":
        await state.update_data(mode="paste")
        await state.set_state(Flow.text)
        await show(cq, "📋 متنی که می‌خواهی پیست شود را بفرست.", K.back("cat:I"))
        return
    if tool == "id":
        await show(cq, f"🆔 آی‌دی تو: <code>{uid}</code>", K.HOME)
        return
    if tool == "time":
        await show(cq, f"🕐 {datetime.now():%Y-%m-%d %H:%M}", K.HOME)
        return
    if tool in ("emoji", "correct", "translate", "style", "stats"):
        await state.update_data(mode=tool)
        await state.set_state(Flow.text)
        await show(cq, "✍️ متن را بفرست:", K.back("cat:C"))
        return
    # ── ابزارهای تکمیلی ──
    if tool in ("calc", "qr", "ask"):
        await state.update_data(mode=tool)
        await state.set_state(Flow.text)
        prompts = {"calc": "🧮 عبارت را بفرست (مثال: <code>(2+3)*4^2</code>)",
                   "qr": "🔳 متن یا لینک را بفرست تا QR بسازم.",
                   "ask": "🤖 سوالت را بفرست (نیاز به OPENAI_API_KEY)."}
        await show(cq, prompts[tool], K.back("cat:I"))
        return
    if tool == "ocr":
        await state.update_data(mode="ocr_photo")
        await show(cq, "🔤 عکس حاوی متن را بفرست (OCR).", K.back("cat:I"))
        return
    if tool == "pdf":
        await state.update_data(mode="pdf")
        await show(cq, "📄 فایل PDF را بفرست تا اطلاعات و صفحه‌ی اولش را بدهم.",
                   K.back("cat:I"))
        return
    await show(cq, "؟", K.HOME)


async def run_text_tool(msg: Message, tool: str, text: str) -> None:
    uid = msg.from_user.id
    s = await S.load(uid)
    if tool == "emoji":
        out = texttools.emojify(text, s["text.emoji_density"], s["text.emoji_mode"])
        await msg.answer(f"😄 {out}", reply_markup=K.kb(
            [[("➕ شدت بیشتر", "set:text.emoji_density:+1"),
              ("➖ شدت کمتر", "set:text.emoji_density:-1")],
             [("✅ غلط‌گیری همین متن", "tool:correct")], K.HOME]))
    elif tool == "correct":
        fixed, fixes = texttools.autocorrect(text)
        body = f"✅ <b>نسخه درست:</b>\n{fixed}"
        if fixes:
            body += "\n\n<b>تغییرات:</b>\n" + "\n".join(f"• {f}" for f in fixes[:8])
        await msg.answer(body, reply_markup=K.kb([[("🎨 بازنویسی سبک", "tool:style")], K.HOME]))
    elif tool == "translate":
        try:
            out = await llm.translate(text, s["text.lang"])
            await msg.answer(f"🌐 {out}", reply_markup=K.HOME)
        except llm.NotConfigured as e:
            await msg.answer(str(e), reply_markup=K.HOME)
    elif tool == "style":
        rows = [[(label, f"style:{code}")] for code, label in texttools.STYLE_LABELS.items()]
        await msg.answer("🎨 سبک را انتخاب کن:", reply_markup=K.kb(rows + [K.HOME]))
    elif tool == "stats":
        st = texttools.stats(text)
        await msg.answer("📊 " + " · ".join(f"{k}: {v}" for k, v in st.items()),
                         reply_markup=K.HOME)
    await state_clear_if_any(msg)





@router.callback_query(F.data.startswith("style:"))
async def style_apply(cq: CallbackQuery, state: FSMContext) -> None:
    style = (cq.data or "style:formal").split(":")[1]
    data = await state.get_data()
    src = data.get("last")
    if not src:
        await show(cq, "اول یک متن بفرست (بخش متن).", K.back("cat:C"))
        return
    out = texttools.restyle(src, style)
    await show(cq, f"🎨 <b>{texttools.STYLE_LABELS.get(style, style)}</b>\n\n{out}",
               K.kb([[("🔁 سبک دیگر", "tool:style")], K.HOME]))


# ── D: بازی ────────────────────────────────────────────────────────────────
@router.callback_query(F.data.startswith("game:"))
async def game_new(cq: CallbackQuery, state: FSMContext) -> None:
    parts = (cq.data or "").split(":")
    kind = parts[1]
    chat_key = f"bot:{cq.message.chat.id}"                        # type: ignore[union-attr]
    uid = cq.from_user.id
    if kind == "ttt":
        vs_ai = (parts[2] if len(parts) > 2 else "ai") == "ai"
        g = games.create("ttt", chat_key, uid, vs_ai=vs_ai, difficulty="hard")
        if not vs_ai:
            games.GAMES["ttt"].join(g, uid)
        await draw_game(cq, g)
        return
    g = games.create(kind, chat_key, uid)
    if kind in ("wordle", "guess"):        # این‌ها ورودی متنی می‌خواهند
        await state.set_state(Flow.game)
        await state.update_data(kind=kind, chat_key=chat_key)
    text, kb = games.render(kind, g)
    await show(cq, text, K.kb(kb) if kb else None)


async def draw_game(cq: CallbackQuery, g: games.Game, note: str = "") -> None:
    text, rows = games.render(g.kind, g)
    if note:
        text = f"{note}\n\n{text}"
    await show(cq, text, K.kb(rows) if rows else None)


@router.callback_query(F.data.startswith(("ttt:", "wordle:", "guess:", "dungeon:")))
async def game_move(cq: CallbackQuery, state: FSMContext) -> None:
    kind = (cq.data or "").split(":")[0]
    chat_key = f"bot:{cq.message.chat.id}"                        # type: ignore[union-attr]
    g = games.get(kind, chat_key)
    if not g:
        await cq.answer("بازی فعال نیست.", show_alert=True)
        return
    if (cq.data or "").endswith(":new"):
        data = await state.get_data()
        g = games.create(kind, chat_key, cq.from_user.id)
        await state.set_state(Flow.game)
        await state.update_data(kind=kind, chat_key=chat_key)
        await draw_game(cq, g)
        return
    ok, msg = games.handle(kind, g, cq.from_user.id, cq.data or "")
    if not ok:
        await cq.answer(msg, show_alert=True)
        return
    if g.finished:
        res = {"win": "win", "loss": "loss", "draw": "draw"}.get(g.result, "draw")
        await db.record_score(cq.from_user.id, kind, res)
    await draw_game(cq, g, msg)


@router.message(Flow.game)
async def game_input(msg: Message, state: FSMContext) -> None:
    data = await state.get_data()
    kind = data.get("kind")
    chat_key = data.get("chat_key")
    g = games.get(kind, chat_key)
    if not g:
        await state.clear()
        return
    ok, note = games.handle(kind, g, msg.from_user.id, "", msg.text or "")
    if not ok:
        await msg.answer(f"❌ {note}")
        return
    text, rows = games.render(kind, g)
    await msg.answer(f"{note}\n\n{text}",
                     reply_markup=K.kb(rows) if rows else K.games_menu())
    if g.finished:
        await db.record_score(msg.from_user.id, kind, g.result or "draw")
        await state.clear()


@router.callback_query(F.data == "scores")
async def scores(cq: CallbackQuery) -> None:
    rows = await db.my_scores(cq.from_user.id)
    if not rows:
        await show(cq, "هنوز بازی‌ای ثبت نشده.", K.back("cat:D"))
        return
    body = "\n".join(f"🎮 {r['game']}: برد {r['wins']} · باخت {r['losses']} · "
                     f"مساوی {r['draws']}" for r in rows)
    await show(cq, f"📊 <b>امتیازهای تو</b>\n{body}", K.back("cat:D"))


# ── E: پروفایل ─────────────────────────────────────────────────────────────
@router.callback_query(F.data == "prof:clock")
async def prof_clock(cq: CallbackQuery) -> None:
    png = media.clock_pfp(None)
    await cq.answer()
    await cq.message.answer_photo(                                # type: ignore[union-attr]
        BufferedInputFile(png, filename="clock.png"),
        caption="🕒 عکس پروفایل با ساعت زنده ساخته شد.\n"
                "برای گذاشتن روی اکانت: اتصال اکانت لازم است.",
        reply_markup=K.kb([[("🔁 ساخت دوباره", "prof:clock")], K.HOME]))


@router.callback_query(F.data == "prof:bio")
async def prof_bio(cq: CallbackQuery, state: FSMContext) -> None:
    await state.update_data(mode="bio")
    await state.set_state(Flow.text)
    s = await S.load(cq.from_user.id)
    await show(cq, f"📝 قالب فعلی:\n<code>{s['profile.bio']}</code>\n\n"
                   "قالب جدید را بفرست. متغیرها: {time} {date} {weekday} {name}",
               K.back("cat:E"))


@router.callback_query(F.data == "prof:rotate")
async def prof_rotate(cq: CallbackQuery) -> None:
    s = await S.load(cq.from_user.id)
    await show(cq, f"🔁 چرخش عکس هر <b>{s['profile.rotate_min']}</b> دقیقه تنظیم شده.\n"
                   "برای تغییر از دکمه‌های زیر استفاده کن.",
               K.kb([[("➖ کمتر", "set:profile.rotate_min:-1"),
                      ("➕ بیشتر", "set:profile.rotate_min:+1")], K.HOME]))


# ── K: تنظیمات ─────────────────────────────────────────────────────────────
@router.callback_query(F.data.startswith("setg:"))
async def settings_group(cq: CallbackQuery) -> None:
    grp = (cq.data or "setg:").split(":", 1)[1]
    uid = cq.from_user.id
    if grp == "reset":
        await db.reset_settings(uid)
        w = manager.worker(uid)
        if w:
            await w.reload_settings()
        await show(cq, "🔄 همه‌ی تنظیمات به پیش‌فرض برگشت.", K.settings_menu())
        return
    s = await S.load(uid)
    grp = grp or None
    if grp is None:
        await show(cq, "⚙️ دسته‌ی تنظیمات:", K.settings_menu())
        return
    lines = [f"• {S.label(k, s[k])}" for k in S.FIELDS if k.startswith(grp + ".")]
    await show(cq, f"⚙️ <b>تنظیمات {K.GROUP_TITLES.get(grp, grp)}</b>\n"
                   + "\n".join(lines) + "\n\nبا ➕/➖ تغییر بده:",
               K.settings_menu(grp))


@router.callback_query(F.data.startswith("set:"))
async def settings_set(cq: CallbackQuery) -> None:
    _, key, what = (cq.data or "").split(":", 2)
    uid = cq.from_user.id
    try:
        if what == "cycle" and key == "text.emoji_mode":
            modes = ["both", "inline", "end"]
            cur = (await S.load(uid))[key]
            await S.set_value(uid, key, modes[(modes.index(cur) + 1) % len(modes)])
        else:
            await S.bump(uid, key, 1 if what == "+1" else -1)
    except (KeyError, ValueError, IndexError):
        await cq.answer("این کلید با دکمه تغییر نمی‌کند (مقدار متنی است).", show_alert=True)
        return
    w = manager.worker(uid)
    if w:
        await w.reload_settings()
    s = await S.load(uid)
    grp = key.split(".")[0]
    lines = [f"• {S.label(k, s[k])}" for k in S.FIELDS if k.startswith(grp + ".")]
    await show(cq, f"⚙️ <b>{K.GROUP_TITLES.get(grp, grp)}</b>\n" + "\n".join(lines),
               K.settings_menu(grp))


# ── H: آرشیو ───────────────────────────────────────────────────────────────
@router.callback_query(F.data == "arch:search")
async def arch_search(cq: CallbackQuery, state: FSMContext) -> None:
    await state.update_data(mode="arch")
    await state.set_state(Flow.text)
    await show(cq, "🔎 چه چیزی را جستجو کنم؟", K.back("cat:H"))


# ── J: Panic ───────────────────────────────────────────────────────────────
@router.callback_query(F.data == "panic")
async def panic(cq: CallbackQuery) -> None:
    w = manager.worker(cq.from_user.id)
    if w and w.engine:
        w.engine.stop()
    await db.audit(cq.from_user.id, "panic")
    await show(cq, "🚨 همه‌ی گیمیک‌ها متوقف شد.\nبرای قطع کامل اکانت دکمه‌ی زیر را بزن.",
               K.kb([[("🔌 قطع اتصال", "acc:disconnect")], K.HOME]))


# ── تصاویر ─────────────────────────────────────────────────────────────────
@router.message(F.photo | F.sticker)
async def on_image(msg: Message, state: FSMContext) -> None:
    data = await state.get_data()
    if data.get("mode") == "story":
        w = manager.worker(msg.from_user.id)
        buf = io.BytesIO()
        await msg.bot.download(msg.photo[-1] if msg.photo else msg.sticker, buf)  # type: ignore[arg-type]
        if not w:
            await msg.answer("اکانت وصل نیست.", reply_markup=K.no_account())
            return
        ok = await extras.post_story(w.client, buf.getvalue(), "")
        await msg.answer("📸 استوری گذاشته شد." if ok else "❌ استوری نشد (پریمیوم لازم است؟).",
                         reply_markup=K.back("cat:L"))
        await state.clear()
        return
    if data.get("mode") == "ocr_photo":
        buf = io.BytesIO()
        await msg.bot.download(msg.photo[-1] if msg.photo else msg.sticker, buf)  # type: ignore[arg-type]
        try:
            out = extras.ocr(buf.getvalue())
            await msg.answer(f"🔤 {out[:3500] or 'متنی پیدا نشد.'}", reply_markup=K.back("cat:I"))
        except RuntimeError as e:
            await msg.answer(f"❌ {e}", reply_markup=K.back("cat:I"))
        await state.clear()
        return
    mode = data.get("img")
    if not mode:
        await msg.answer("عکس را دریافت کردم. اول از منوی «عکس و استیکر» یک عمل "
                         "انتخاب کن.", reply_markup=K.back("cat:F"))
        return
    buf = io.BytesIO()
    await msg.bot.download(msg.photo[-1] if msg.photo else msg.sticker, buf)  # type: ignore[arg-type]
    raw = buf.getvalue()
    try:
        if mode == "sticker":
            out = media.to_sticker(raw)
            await msg.answer_sticker(BufferedInputFile(out, filename="s.webp"))
        elif mode == "text":
            out = media.text_on_image(raw, data.get("caption") or "متین")
            await msg.answer_photo(BufferedInputFile(out, filename="meme.png"))
        elif mode == "filt":
            out = media.apply_filter(raw, data.get("filt") or "grayscale")
            await msg.answer_photo(BufferedInputFile(out, filename="filter.png"))
        elif mode == "meme":
            cap = (msg.caption or "").strip()
            top, _, bottom = cap.partition("|")
            out = media.meme(raw, top.strip(), bottom.strip())
            await msg.answer_photo(BufferedInputFile(out, filename="meme.png"),
                                   caption="😂 میم ساخته شد. برای قالب دیگر: «بالا | پایین»",
                                   reply_markup=K.back("cat:F"))
        elif mode == "bg":
            out = media.remove_bg(raw)
            pct = round(media.alpha_ratio(out) * 100)
            await msg.answer_document(
                BufferedInputFile(out, filename="no-bg.png"),
                caption=f"🪄 پس‌زمینه حذف شد — {pct}٪ عکس شفاف شد.\n"
                        f"<i>PNG شفاف؛ در استیکر/عکس پروفایل استفاده کن.</i>",
                reply_markup=K.back("cat:F"))
    except Exception as e:                                       # noqa: BLE001
        await msg.answer(f"❌ نشد: {type(e).__name__}")


@router.callback_query(F.data.startswith("img:"))
async def img_menu(cq: CallbackQuery, state: FSMContext) -> None:
    what = (cq.data or "img:").split(":")[1]
    await state.update_data(img=what)
    if what == "meme":
        await show(cq, "😂 <b>میم‌ساز</b>\n\nعکس را با این کپشن بفرست:\n"
                       "<code>متن بالا | متن پایین</code>\n"
                       "اگر فقط یک متن بدهی، بالای عکس می‌نشیند.",
                   K.back("cat:F"))
        return
    if what == "filters":
        rows = [[(n, f"filt:{n}")] for n in media.FILTERS]
        await show(cq, "🎨 فیلتر:", K.kb(rows + [K.HOME]))
        return
    await show(cq, "📷 حالا عکس را بفرست:", K.back("cat:F"))


@router.callback_query(F.data.startswith("filt:"))
async def filt(cq: CallbackQuery, state: FSMContext) -> None:
    name = (cq.data or "").split(":")[1]
    await state.update_data(img="filt", filt=name)
    await show(cq, f"🎨 فیلتر «{name}» — عکس را بفرست.", K.back("cat:F"))


# ── سقوط آزاد ──────────────────────────────────────────────────────────────
@router.message(Command("cancel"))
async def cancel(msg: Message, state: FSMContext) -> None:
    await state.clear()
    await msg.answer("لغو شد.", reply_markup=K.home(True))



# ═══════════════════════════════════════════════════════════════════════════
#  G — مدیریت گروه (با انتخاب گروه از لیست خودِ کاربر)
# ═══════════════════════════════════════════════════════════════════════════
@router.callback_query(F.data == "grp:pick")
async def group_pick(cq: CallbackQuery) -> None:
    w = manager.worker(cq.from_user.id)
    if not w:
        await show(cq, "اول اکانتت را وصل کن.", K.no_account())
        return
    chats = [c for c in await w.recent_chats(20) if c["is_group"]]
    if not chats:
        await show(cq, "گروهی در لیست تو پیدا نشد.", K.back("cat:G"))
        return
    await show(cq, "👥 کدام گروه؟", K.chat_picker(chats, "grp"))


async def refresh_group(cq: CallbackQuery, chat_id: int) -> None:
    cfg = grouptools.cfg_with_defaults(await db.group_cfg(cq.from_user.id, chat_id))
    on = {k: bool(cfg.get(k)) for k in ("antilink", "antiforward", "antibot",
                                       "welcome", "captcha", "typing_watch",
                                       "fed_enforce")}
    text = (f"🛡 <b>مدیریت گروه</b> <code>{chat_id}</code>\n"
            f"ضدفلود: {cfg['antiflood']} پیام/۱۰ثانیه · سقف اخطار: {cfg['warn_limit']} "
            f"· مجازات: {grouptools.WARN_ACTIONS.get(cfg['warn_action'], cfg['warn_action'])}\n"
            f"قفل‌ها: {', '.join(cfg['locks']) or 'هیچ'}")
    await show(cq, text, K.group_menu(str(chat_id), on, cfg["locks"]))


@router.callback_query(F.data.startswith("gset:"))
async def group_set(cq: CallbackQuery, state: FSMContext) -> None:
    key = (cq.data or "").split(":", 1)[1]
    data = await state.get_data()
    chat_id = int(data.get("group_chat") or 0)
    if not chat_id:
        await show(cq, "اول گروه را انتخاب کن.", K.back("cat:G"))
        return
    cfg = grouptools.cfg_with_defaults(await db.group_cfg(cq.from_user.id, chat_id))
    if key == "warn_action":
        order = ["mute", "ban", "kick"]
        nxt = order[(order.index(cfg["warn_action"]) + 1) % 3] if cfg["warn_action"] in order else "mute"
        await db.set_group_cfg(cq.from_user.id, chat_id, "warn_action", nxt)
    else:
        await db.set_group_cfg(cq.from_user.id, chat_id, key, not cfg.get(key))
    await refresh_group(cq, chat_id)


@router.callback_query(F.data.startswith("glock:"))
async def group_lock(cq: CallbackQuery, state: FSMContext) -> None:
    name = (cq.data or "").split(":", 1)[1]
    data = await state.get_data()
    chat_id = int(data.get("group_chat") or 0)
    if not chat_id:
        await show(cq, "اول گروه را انتخاب کن.", K.back("cat:G"))
        return
    cfg = grouptools.cfg_with_defaults(await db.group_cfg(cq.from_user.id, chat_id))
    try:
        cfg = grouptools.toggle_lock(cfg, name)
    except KeyError:
        await cq.answer("قفل ناشناخته", show_alert=True)
        return
    await db.set_group_cfg(cq.from_user.id, chat_id, "locks", cfg["locks"])
    await refresh_group(cq, chat_id)


@router.callback_query(F.data.startswith("setgflood:"))
async def group_flood(cq: CallbackQuery, state: FSMContext) -> None:
    data = await state.get_data()
    chat_id = int(data.get("group_chat") or 0)
    if not chat_id:
        await show(cq, "اول گروه را انتخاب کن.", K.back("cat:G"))
        return
    cfg = grouptools.cfg_with_defaults(await db.group_cfg(cq.from_user.id, chat_id))
    d = 1 if (cq.data or "").endswith("+1") else -1
    val = max(0, min(20, int(cfg["antiflood"]) + d))
    await db.set_group_cfg(cq.from_user.id, chat_id, "antiflood", val)
    await refresh_group(cq, chat_id)


@router.callback_query(F.data.startswith("setgwarn:"))
async def group_warn(cq: CallbackQuery, state: FSMContext) -> None:
    data = await state.get_data()
    chat_id = int(data.get("group_chat") or 0)
    if not chat_id:
        await show(cq, "اول گروه را انتخاب کن.", K.back("cat:G"))
        return
    cfg = grouptools.cfg_with_defaults(await db.group_cfg(cq.from_user.id, chat_id))
    d = 1 if (cq.data or "").endswith("+1") else -1
    await db.set_group_cfg(cq.from_user.id, chat_id, "warn_limit",
                           max(1, min(10, int(cfg["warn_limit"]) + d)))
    await refresh_group(cq, chat_id)


# ═══════════════════════════════════════════════════════════════════════════
#  L — افکت، اسپویلر، درافت، استوری
# ═══════════════════════════════════════════════════════════════════════════
@router.callback_query(F.data.startswith("eff:"))
async def effect_pick(cq: CallbackQuery, state: FSMContext) -> None:
    emoji = (cq.data or "eff:🎉").split(":", 1)[1]
    w = manager.worker(cq.from_user.id)
    if not w:
        await show(cq, "اول اکانتت را وصل کن.", K.no_account())
        return
    await state.update_data(emoji=emoji)
    await show(cq, f"🎆 افکت {emoji} — چت مقصد:", 
               K.chat_picker(await w.recent_chats(10), f"eff:{emoji}"))


@router.callback_query(F.data.in_({"spoil", "draft"}))
async def spoil_draft_pick(cq: CallbackQuery, state: FSMContext) -> None:
    w = manager.worker(cq.from_user.id)
    if not w:
        await show(cq, "اول اکانتت را وصل کن.", K.no_account())
        return
    action = cq.data or "spoil"
    await show(cq, "چت مقصد:", K.chat_picker(await w.recent_chats(10), action))


@router.callback_query(F.data == "story")
async def story_info(cq: CallbackQuery, state: FSMContext) -> None:
    await state.update_data(mode="story")
    await show(cq, "📸 عکسی که می‌خواهی استوری شود را بفرست.", K.back("cat:L"))


@router.callback_query(F.data == "react_info")
async def react_info(cq: CallbackQuery) -> None:
    await show(cq, "🔥 ری‌اکشن روی یک پیام خاص فقط از داخل چت ممکن است:\n"
                   "روی پیام ریپلای کن و بزن <code>.ری‌اکشن 🔥</code>\n"
                   "در ربات امکان انتخاب پیام وجود ندارد (محدودیت Bot API نیست، "
                   "محدودیت انتخاب هدف است).", K.back("cat:L"))


# ═══════════════════════════════════════════════════════════════════════════
#  I — ابزارها
# ═══════════════════════════════════════════════════════════════════════════
async def run_text_extras(msg: Message, mode: str, text: str, data: dict) -> None:
    uid = msg.from_user.id
    if mode == "calc":
        try:
            await msg.answer(f"🧮 = <b>{extras.fmt_num(extras.calc(text))}</b>",
                             reply_markup=K.back("cat:I"))
        except (ValueError, SyntaxError):
            await msg.answer("❌ عبارت معتبر نیست.", reply_markup=K.back("cat:I"))
    elif mode == "qr":
        png = extras.qr_png(text)
        await msg.answer_photo(BufferedInputFile(png, filename="qr.png"),
                               reply_markup=K.back("cat:I"))
    elif mode == "ask":
        try:
            out = await llm.chat(text)
            await msg.answer(f"🤖 {out[:3500]}", reply_markup=K.back("cat:I"))
        except llm.NotConfigured as e:
            await msg.answer(str(e), reply_markup=K.back("cat:I"))
    elif mode == "ocr_text":
        await msg.answer("؟", reply_markup=K.back("cat:I"))
    elif mode in ("effect", "spoil", "draft"):
        w = manager.worker(uid)
        cid = int(data.get("chat") or 0)
        if not w or not cid:
            await msg.answer("اکانت یا چت انتخاب نشده.", reply_markup=K.back("cat:L"))
            return
        try:
            if mode == "effect":
                ok = await extras.send_with_effect(w.client, cid, text,
                                                   data.get("emoji") or "🎉")
                note = "🎆 با افکت ارسال شد." if ok else "ارسال شد (افکت پشتیبانی نشد)."
            elif mode == "spoil":
                await w.client.send_message(cid, extras.spoiler(text), parse_mode="html")
                note = "🙈 اسپویلر ارسال شد."
            else:
                ok = await extras.ghost_draft(w.client, cid, text, 6)
                note = "🖋 درافت زنده اجرا شد." if ok else "کلاینت درافت را نپذیرفت."
            await msg.answer(note, reply_markup=K.back("cat:L"))
        except Exception as e:                                  # noqa: BLE001
            await msg.answer(f"❌ {type(e).__name__}", reply_markup=K.back("cat:L"))


# ═══════════════════════════════════════════════════════════════════════════
#  J — بلک‌لیست چت‌ها
# ═══════════════════════════════════════════════════════════════════════════
@router.callback_query(F.data == "bl:list")
async def bl_list(cq: CallbackQuery) -> None:
    w = manager.worker(cq.from_user.id)
    if not w:
        await show(cq, "اول اکانتت را وصل کن.", K.no_account())
        return
    chats = await w.recent_chats(10)
    rows = []
    for c in chats:
        blocked = await db.is_blacklisted(cq.from_user.id, c["id"])
        rows.append([(("🚫 " if blocked else "✅ ") + (c["name"] or str(c["id"])),
                      f"bl:tog:{c['id']}")])
    rows.append([("⬅️ بازگشت", "cat:J"), ("🏠 منو", "home")])
    await show(cq, "🚫 هر چتی که علامت 🚫 دارد، متین در آن هیچ کاری نمی‌کند.", K.kb(rows))


@router.callback_query(F.data.startswith("bl:tog:"))
async def bl_toggle(cq: CallbackQuery) -> None:
    chat_id = int((cq.data or "").split(":")[2])
    on = await db.toggle_blacklist(cq.from_user.id, chat_id)
    await cq.answer("مسدود شد 🚫" if on else "آزاد شد ✅")
    await bl_list(cq)


# ═══════════════════════════════════════════════════════════════════════════
#  E — پروفایل: چرخش، کلون، بازگشت
# ═══════════════════════════════════════════════════════════════════════════
@router.callback_query(F.data == "prof:toggle_clock")
async def prof_toggle_clock(cq: CallbackQuery) -> None:
    s = await S.load(cq.from_user.id)
    await S.set_value(cq.from_user.id, "profile.clock", not s["profile.clock"])
    w = manager.worker(cq.from_user.id)
    if w:
        await w.reload_settings()
    s2 = await S.load(cq.from_user.id)
    await show(cq, "🕒 ساعت روی پروفایل " + ("روشن شد." if s2["profile.clock"] else "خاموش شد."),
               K.profile_menu(bool(s2["profile.clock"])))


@router.callback_query(F.data == "prof:poster")
async def prof_poster(cq: CallbackQuery, state: FSMContext) -> None:
    await state.update_data(mode="poster")
    await state.set_state(Flow.text)
    await show(cq, "🔢 <b>عکس شمارنده</b>\n\nیک خط بفرست؛ بخش اول بزرگ می‌شود:\n"
                   "<code>۱۲ | روز تا کنکور</code>\n"
                   "یا فقط <code>۴۲</code>.",
               K.back("cat:E"))


@router.callback_query(F.data == "prof:color")
async def prof_color(cq: CallbackQuery) -> None:
    rows = [[(n, f"pcol:{n}") for n in K.POSTER_COLORS_FA[:3]],
            [(n, f"pcol:{n}") for n in K.POSTER_COLORS_FA[3:]],
            [("⬅️ بازگشت", "cat:E")]]
    await show(cq, "🎨 یک رنگ انتخاب کن؛ عکس پروفایل با اسم فعلی‌ات ساخته می‌شود.",
               K.kb(rows))


@router.callback_query(F.data.startswith("pcol:"))
async def prof_color_pick(cq: CallbackQuery, state: FSMContext) -> None:
    color = (cq.data or "").split(":", 1)[1]
    data = await state.get_data()
    me_name = data.get("my_name") or "متین"
    png = media.poster_pfp(me_name, "متین", color)
    await cq.message.answer_photo(BufferedInputFile(png, filename="pfp.png"),
                                  caption=f"🎨 رنگ «{color}» — اگر پسندیدی، "
                                          "با `.پروفایل` روی اکانتت بگذار.",
                                  reply_markup=K.back("cat:E"))
    await cq.answer("ساخته شد")


@router.callback_query(F.data == "purge:ask")
async def purge_ask(cq: CallbackQuery) -> None:
    await show(cq, "🗑 <b>حذف کامل داده‌ها</b>\n\nاین کار همه‌ی پیام‌های ذخیره‌شده، "
                   "تنظیمات، امتیازها، لیست فدرال، اسنپ‌شات پروفایل و اتصال اکانت "
                   "را پاک می‌کند. <b>برگشت‌پذیر نیست.</b>",
               K.kb([[("⚠️ بله، همه‌چیز را پاک کن", "purge:go")],
                     [("⬅️ نه، برگرد", "cat:J")]]))


@router.callback_query(F.data == "purge:go")
async def purge_go(cq: CallbackQuery) -> None:
    uid = cq.from_user.id
    w = manager.worker(uid)
    if w:
        await manager.stop(uid)
    counts = await db.purge_user(uid)
    total = sum(counts.values())
    await show(cq, f"🧹 {total} ردیف پاک شد و اکانت قطع شد.\n"
                   "اگر دوباره خواستی، از اول اتصال بزن.",
               K.home(False))


@router.callback_query(F.data == "prof:clone")
async def prof_clone_info(cq: CallbackQuery) -> None:
    await show(cq, "🎭 کلون پروفایل: از داخل چت روی پروفایل طرف ریپلای کن و "
                   "<code>.کلون</code> را بزن. با <code>.بازگشت</code> به حالت قبل "
                   "برمی‌گردی (اسنپ‌شات خودکار گرفته می‌شود).", K.back("cat:E"))


@router.callback_query(F.data == "prof:revert")
async def prof_revert(cq: CallbackQuery) -> None:
    w = manager.worker(cq.from_user.id)
    if not w:
        await show(cq, "اکانت وصل نیست.", K.no_account())
        return
    ok, msg = await profile.revert(w.client, cq.from_user.id)
    await show(cq, msg, K.back("cat:E"))


# ═══════════════════════════════════════════════════════════════════════════
#  مستندات (PDF / OCR / استوری)
# ═══════════════════════════════════════════════════════════════════════════
@router.message(F.document)
async def on_document(msg: Message, state: FSMContext) -> None:
    data = await state.get_data()
    if data.get("mode") != "pdf":
        await msg.answer("فایل را گرفتم. اول از منوی 🧰 «اطلاعات PDF» را انتخاب کن.",
                         reply_markup=K.back("cat:I"))
        return
    buf = io.BytesIO()
    await msg.bot.download(msg.document, buf)                     # type: ignore[arg-type]
    raw = buf.getvalue()
    try:
        info = extras.pdf_info(raw)
        one = extras.pdf_split(raw, 1)
        await msg.answer(f"📄 {info['pages']} صفحه · {info['size']//1024}KB\n"
                         f"صفحه‌ی اول جدا شد 👇",
                         reply_markup=K.back("cat:I"))
        await msg.answer_document(BufferedInputFile(one, filename="page1.pdf"))
    except Exception as e:                                        # noqa: BLE001
        await msg.answer(f"❌ PDF خوانده نشد: {type(e).__name__}", reply_markup=K.back("cat:I"))
    await state.clear()


# ═══════════════════════════════════════════════════════════════════════════
#  جستجوی معنایی و خروجی آرشیو (H)
# ═══════════════════════════════════════════════════════════════════════════
@router.callback_query(F.data == "arch:sem")
async def arch_semantic(cq: CallbackQuery, state: FSMContext) -> None:
    await state.update_data(mode="sem")
    await state.set_state(Flow.text)
    await show(cq, "🧠 چه چیزی را (حتی با غلط املایی) پیدا کنم؟",
               K.back("cat:H"))


@router.callback_query(F.data == "arch:sum")
async def arch_summary(cq: CallbackQuery) -> None:
    rows = await db.recent_msgs(cq.from_user.id, 120)
    if len(rows) < 2:
        await show(cq, "برای خلاصه‌کردن حداقل چند پیام لازم است.", K.back("cat:H"))
        return
    texts = [r["text"] for r in reversed(rows)]
    out = texttools.summarize_chat(texts, 4)
    kw = "، ".join(texttools.keywords(" ".join(texts), 6))
    await show(cq, f"🧾 <b>خلاصه‌ی {len(rows)} پیام آخر</b>\n\n{out}\n\n"
                   f"<i>کلیدواژه‌ها: {kw}</i>", K.back("cat:H"))


@router.callback_query(F.data == "arch:export")
async def arch_export(cq: CallbackQuery, state: FSMContext) -> None:
    rows = await db.recent_msgs(cq.from_user.id, 2000)
    if not rows:
        await show(cq, "آرشیو خالی است؛ اول چند پیام رد و بدل کن.",
                   K.back("cat:H"))
        return
    st = backup.stats(rows)
    page = backup.export_html(rows, "آرشیو متین")
    data = backup.export_json(rows)
    await cq.message.answer_document(
        BufferedInputFile(page.encode("utf-8"), filename="matin-archive.html"),
        caption=(f"📦 <b>آرشیو HTML</b> — {st['messages']} پیام از "
                 f"{st['chats']} چت\n{st['chars']} کاراکتر\n"
                 f"فایل را در مرورگر باز کن؛ کامل آفلاین است."),
        parse_mode="HTML")
    await cq.message.answer_document(
        BufferedInputFile(data.encode("utf-8"), filename="matin-archive.json"),
        caption="🗂 همان آرشیو به شکل JSON (برای بکاپ/بازیابی).",
        reply_markup=K.back("cat:H"))
    await cq.answer("ساخته شد ✅")


@router.callback_query(F.data == "anim:info")
async def anim_info(cq: CallbackQuery) -> None:
    await show(cq, "✨ <b>انیمیشن تمام‌صفحه‌ی ایموجی</b>\n\n"
                   "همان چیزی که با زدن «❤» روی یک پیام ظاهر می‌شود.\n\n"
                   "از داخل چت روی پیام مورد نظر ریپلای کن و بزن:\n"
                   "<code>.انیمیشن 🎉</code>\n\n"
                   "ایموجی‌های پشتیبانی‌شده: " + " ".join(extras.EFFECTS.keys()),
               K.back("cat:L"))


# ═══════════════════════════════════════════════════════════════════════════
#  L — استارز و گیفت
# ═══════════════════════════════════════════════════════════════════════════
@router.callback_query(F.data == "stars:show")
async def stars_show(cq: CallbackQuery) -> None:
    w = manager.worker(cq.from_user.id)
    if not w:
        await show(cq, "اول اکانتت را وصل کن.", K.no_account())
        return
    await cq.answer("در حال خواندن از تلگرام…")
    try:
        bal = await gifts.stars_balance(w.client)
        rows = await gifts.my_gifts(w.client)
        body = gifts.format_balance(bal) + "\n\n" + gifts.format_gifts(rows)
    except gifts.StarsUnavailable as e:
        body = str(e)
    except Exception as e:                                       # noqa: BLE001
        body = f"❌ خواندن استارز نشد: {type(e).__name__}"
    await show(cq, "💫 <b>استارز و گیفت</b>\n\n" + body, K.back("cat:L"))


# ═══════════════════════════════════════════════════════════════════════════
#  G/J — بن فدرالی (فهرست و آزادسازی)
# ═══════════════════════════════════════════════════════════════════════════
@router.callback_query(F.data == "fed:list")
async def fed_list(cq: CallbackQuery) -> None:
    rows = await db.fed_list(cq.from_user.id, 40)
    kb_rows = [[(f"♻️ آزاد کردن {r['user_id']}", f"fed:unban:{r['user_id']}")]
               for r in rows[:15]]
    kb_rows.append([("⬅️ بازگشت", "cat:G"), K.HOME[0]])
    await show(cq, db_fed_text(rows),
               K.kb(kb_rows))


def db_fed_text(rows: list[dict]) -> str:
    head = ("🌐 <b>بن فدرالی</b>\n\nیک لیست مشترک بین همه‌ی گروه‌های تو: هر که "
            "اینجا باشد، در همه‌ی گروه‌ها اخراج می‌شود.\n\n"
            "برای افزودن: در چت روی پیام طرف ریپلای کن و بزن "
            "<code>.فدرال بن دلیل</code>\n\n")
    return head + ("🕊 لیست خالی است." if not rows else
                   f"⛔ {len(rows)} نفر:\n" + "\n".join(
                       f"• <code>{r['user_id']}</code>"
                       + (f" — {r['reason']}" if r.get("reason") else "")
                       for r in rows))


@router.callback_query(F.data.startswith("fed:unban:"))
async def fed_unban_click(cq: CallbackQuery) -> None:
    target = int((cq.data or "").split(":")[2])
    await db.fed_unban(cq.from_user.id, target)
    await cq.answer(f"{target} آزاد شد ✅")
    await fed_list(cq)


def build_dispatcher() -> Dispatcher:
    dp = Dispatcher()
    dp.include_router(mafia_ui.router)     # قبل از router: game:mafia و mafia:* را می‌گیرد
    dp.include_router(router)
    return dp

```


## `bot/keyboards.py`  (10922 بایت)

```python
# -*- coding: utf-8 -*-
"""همه‌ی کیبوردهای ربات متین — یک‌جا و دسته‌بندی‌شده."""
from __future__ import annotations

from typing import Iterable

from aiogram.types import InlineKeyboardButton as B
from aiogram.types import InlineKeyboardMarkup as KB

from core import settings as S

Row = list[tuple[str, str]]


def kb(rows: Iterable[Row]) -> KB:
    return KB(inline_keyboard=[[B(text=t, callback_data=d) for t, d in row] for row in rows])


HOME: Row = [("🏠 منوی اصلی", "home")]

CATEGORIES: list[tuple[str, str, str]] = [
    ("A", "⌨️ تایپینگ و اکشن جعلی", "cat:A"),
    ("B", "✍️ نوشتن آرام", "cat:B"),
    ("C", "🎭 متن: ایموجی، تصحیح، ترجمه، سبک", "cat:C"),
    ("D", "🎮 بازی", "cat:D"),
    ("E", "👤 پروفایل", "cat:E"),
    ("F", "🖼 عکس و استیکر", "cat:F"),
    ("G", "🛡 گروه", "cat:G"),
    ("H", "🧠 آرشیو و جستجو", "cat:H"),
    ("I", "🧰 ابزار", "cat:I"),
    ("J", "🔒 حریم خصوصی", "cat:J"),
    ("K", "⚙️ تنظیمات و شخصی‌سازی", "cat:K"),
    ("L", "🎁 قابلیت‌های تازه", "cat:L"),
]


def home(connected: bool, username: str = "") -> KB:
    rows: list[Row] = []
    for _code, label, data in CATEGORIES:
        rows.append([(label, data)])
    if connected:
        rows.append([("🔌 قطع اتصال", "acc:disconnect"), ("♻️ وضعیت", "acc:info")])
    else:
        rows.append([("🔗 اتصال اکانت", "acc:connect")])
    rows.append([("📊 امتیازهای من", "scores")])
    return kb(rows)


def no_account() -> KB:
    return kb([[("🔗 اتصال اکانت", "acc:connect")], [("🏠 منو", "home")]])


# ── A: اکشن‌های جعلی ────────────────────────────────────────────────────────
ACTIONS: list[tuple[str, str, str]] = [
    ("در حال نوشتن ⌨️", "typing", "۶۰ ثانیه"),
    ("ضبط ویس 🎙", "voice", "۶۰ ثانیه"),
    ("ضبط ویدیو 🎥", "video", "۳۰ ثانیه"),
    ("ویدیو گرد ⭕", "round", "۳۰ ثانیه"),
    ("ارسال عکس 🖼", "photo", "۳۰ ثانیه"),
    ("ارسال فایل 📎", "document", "۳۰ ثانیه"),
    ("انتخاب استیکر 😀", "sticker", "۳۰ ثانیه"),
    ("انتخاب موقعیت 📍", "location", "۳۰ ثانیه"),
    ("انتخاب مخاطب 👤", "contact", "۳۰ ثانیه"),
    ("در حال بازی 🎮", "game", "۳۰ ثانیه"),
    ("صحبت در ویس‌چت 🎤", "speaking", "۶۰ ثانیه"),
    ("ایمپورت تاریخچه 📊", "import", "۳۰ ثانیه"),
]


def fake_menu() -> KB:
    rows: list[Row] = []
    for i in range(0, len(ACTIONS), 2):
        rows.append([(ACTIONS[i][0], f"fake:{ACTIONS[i][1]}")] +
                    ([(ACTIONS[i + 1][0], f"fake:{ACTIONS[i + 1][1]}")] if i + 1 < len(ACTIONS) else []))
    rows.append([("⏱ مدت پیش‌فرض", "set:fake.duration:+1")])
    rows.append([("🛑 توقف همه", "gimmick:stop")] + HOME)
    return kb(rows)


# ── D: بازی ────────────────────────────────────────────────────────────────
def games_menu() -> KB:
    return kb([
        [("❌⭕ دوز با ربات", "game:ttt:ai"), ("❌⭕ دوز دو نفره", "game:ttt:duo")],
        [("🟩 وردل فارسی", "game:wordle"), ("🎯 حدس عدد", "game:guess")],
        [("🏰 دانجن‌کرالر", "game:dungeon"), ("🐺 مافیا", "game:mafia")],
        HOME,
    ])


# ── K: تنظیمات ─────────────────────────────────────────────────────────────
GROUP_TITLES = {
    "typing": "⌨️ تایپینگ",
    "words": "✍️ کلمه‌به‌کلمه",
    "fake": "🎭 اکشن جعلی",
    "text": "🎭 متن",
    "profile": "👤 پروفایل",
    "general": "⚙️ عمومی",
}


def settings_menu(prefix: str | None = None) -> KB:
    rows: list[Row] = []
    if prefix is None:
        for grp, title in GROUP_TITLES.items():
            rows.append([(title, f"setg:{grp}")])
        rows.append([("🔄 بازگشت به پیش‌فرض", "setg:reset")])
        rows.append(HOME)
        return kb(rows)

    rows.append([(f"— {GROUP_TITLES.get(prefix, prefix)} —", "setg:none")])
    for key, spec in S.FIELDS.items():
        if not key.startswith(prefix + "."):
            continue
        default = spec[0]
        if isinstance(default, str):
            if key == "text.emoji_mode":
                rows.append([(f"🔄 حالت ایموجی", f"set:{key}:cycle")])
            else:
                rows.append([(f"ℹ️ {key.split('.')[1]}", "setg:none")])
            continue
        if isinstance(default, bool):
            rows.append([(f"{key.split('.')[1]}", f"set:{key}:toggle")])
        else:
            rows.append([(f"➖ {key.split('.')[1]}", f"set:{key}:-1"),
                         (f"➕ {key.split('.')[1]}", f"set:{key}:+1")])
    rows.append([("⬅️ دسته‌ها", "setg:")] + HOME)
    return kb(rows)


# ── لیست چت‌ها (بدون آی‌دی زدن) ────────────────────────────────────────────
def chat_picker(items: list[dict], action: str) -> KB:
    rows: list[Row] = []
    for it in items[:10]:
        icon = "👥" if it["is_group"] else ("📢" if not it["is_user"] else "👤")
        name = (it["name"] or "")[:28]
        rows.append([(f"{icon} {name}", f"pick:{action}:{it['id']}")])
    rows.append([("⬅️ بازگشت", "cat:A")])
    return kb(rows)


def back(cat: str = "home") -> KB:
    return kb([[("⬅️ بازگشت", cat)]])


# ── G: مدیریت گروه ─────────────────────────────────────────────────────────
def group_menu(chat_title: str = "", on: dict | None = None, locks: list | None = None) -> KB:
    on = on or {}
    locks = locks or []

    def mark(k: str) -> str:
        return "✅" if on.get(k) else "❌"

    rows: list[Row] = [
        [(f"{mark('antilink')} ضدلینک", "gset:antilink"),
         (f"{mark('antiforward')} ضدفوروارد", "gset:antiforward")],
        [(f"{mark('antibot')} ضدر بات", "gset:antibot"),
         (f"{mark('welcome')} خوش‌آمد", "gset:welcome")],
        [("🌊 ضدفلود", "setgflood:-1"), ("⏱ پنجره", "setgflood:+1")],
        [("✍️ سقف اخطار", "setgwarn:-1"), ("⚖️ نوع مجازات", "gset:warn_action")],
        [(f"{mark('captcha')} 🧩 کپچای ورودی", "gset:captcha"),
         ("🌐 بن فدرالی", "fed:list")],
        [("👀 گزارش تایپ‌کننده‌ها", "gset:typing_watch"),
         ("⛔ اجرای بن فدرالی", "gset:fed_enforce")],
    ]
    lock_rows: list[Row] = []
    for i in range(0, len(GROUP_LOCKS), 3):
        row: Row = []
        for name, label in GROUP_LOCKS[i:i + 3]:
            row.append((("🔒 " if name in locks else "🔓 ") + label, f"glock:{name}"))
        lock_rows.append(row)
    rows.extend(lock_rows)
    rows.append([("⬅️ انتخاب گروه دیگر", "grp:pick"), ("🏠 منو", "home")])
    return kb(rows)


GROUP_LOCKS = [("media", "رسانه"), ("sticker", "استیکر"), ("gif", "گیف"),
               ("link", "لینک"), ("forward", "فوروارد"), ("voice", "ویس"),
               ("video", "ویدیو"), ("photo", "عکس"), ("bot", "ربات")]


# ── L: قابلیت‌های تازه ─────────────────────────────────────────────────────
EFFECT_EMOJIS = ["🎉", "🔥", "❤️", "👍", "💩", "🎊", "🎈", "🎆"]


def effects_menu() -> KB:
    row: Row = [(e, f"eff:{e}") for e in EFFECT_EMOJIS[:4]]
    row2: Row = [(e, f"eff:{e}") for e in EFFECT_EMOJIS[4:]]
    return kb([row, row2,
               [("🙈 اسپویلر", "spoil"), ("🖋 درافت زنده", "draft")],
               [("📸 استوری", "story"), ("ℹ️ ری‌اکشن", "react_info")],
               [("💫 استارز و گیفت", "stars:show")],
               [("✨ انیمیشن تمام‌صفحه‌ی ایموجی", "anim:info")],
               HOME])


# ── I: ابزارها ─────────────────────────────────────────────────────────────
def tools_menu() -> KB:
    return kb([
        [("🧮 ماشین‌حساب", "tool:calc"), ("🔳 ساخت QR", "tool:qr")],
        [("📄 اطلاعات PDF", "tool:pdf"), ("🔤 OCR عکس", "tool:ocr")],
        [("🤖 پرسش از AI", "tool:ask"), ("🧾 خلاصه‌سازی متن", "tool:sum")],
        [("🏓 پینگ", "tool:ping"), ("🕐 ساعت", "tool:time")],
        [("🔗 کوتاه‌کردن لینک", "tool:short"), ("📋 پیست‌بین", "tool:paste")],
        HOME])


# ── J: حریم خصوصی ──────────────────────────────────────────────────────────
def privacy_menu() -> KB:
    return kb([
        [("🚫 مدیریت چت‌های مسدود", "bl:list")],
        [("🌐 لیست بن فدرالی", "fed:list")],
        [("🗑 حذف کامل داده‌های من", "purge:ask")],
        [("🚨 Panic — توقف همه", "panic")],
        [("🔌 قطع اتصال اکانت", "acc:disconnect")],
        HOME])


# ── E: پروفایل ─────────────────────────────────────────────────────────────
POSTER_COLORS_FA = ["شب", "اقیانوس", "جنگل", "غروب", "زغال", "طلایی"]


def profile_menu(clock: bool = False) -> KB:
    return kb([
        [("🕒 ساخت عکس با ساعت", "prof:clock")],
        [(("✅" if clock else "❌") + " ساعت روی پروفایل", "prof:toggle_clock")],
        [("📝 قالب بیو", "prof:bio"), ("🔁 چرخش عکس", "prof:rotate")],
        [("🔢 عکس شمارنده", "prof:poster"), ("🎨 عکس رنگی", "prof:color")],
        [("🎭 کلون پروفایل", "prof:clone"), ("↩️ بازگشت", "prof:revert")],
        HOME])

```


## `bot/mafia_ui.py`  (13387 بایت)

```python
# -*- coding: utf-8 -*-
"""لایه‌ی رابط کاربری مافیا در ربات (aiogram).

موتور بازی در `core/games/mafia.py` خالص است و فقط `Event` تولید می‌کند؛ اینجا
آن رویدادها به پیام واقعی تبدیل می‌شوند:

* پیام‌های عمومی (`uid=None`) در همان گروه/چت می‌روند.
* پیام‌های خصوصی با `bot.send_message(uid, …)` به بازیکن می‌روند.
* اگر بازیکن هنوز ربات را /start نکرده باشد، نقشش در صف `PENDING` می‌ماند و
  به‌محض /start شدن تحویل داده می‌شود (نقش هیچ‌وقت عمومی نمی‌شود).

دکمه‌های پیام خصوصی با پیشوند `mg:<key>:<act>:<target>` کار می‌کنند تا معلوم
باشد به کدام دسته‌ی بازی تعلق دارند (چت خصوصی chat_id گروه را ندارد).
"""
from __future__ import annotations

from typing import Any

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError
from aiogram.types import (CallbackQuery, InlineKeyboardButton,
                           InlineKeyboardMarkup)

from bot import keyboards as K
from core import games
from core.games import mafia as M

router = Router()
ENGINE = M.Mafia()

BY_CHAT: dict[int, games.Game] = {}
BY_KEY: dict[str, games.Game] = {}
PENDING: dict[int, list[tuple[str, list[list[tuple[str, str]]]]]] = {}


# ── کمکی‌ها ─────────────────────────────────────────────────────────────────
def _markup(rows: list[list[tuple[str, str]]] | None) -> InlineKeyboardMarkup | None:
    if not rows:
        return None
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t, callback_data=d) for t, d in row] for row in rows])


def _alive(g: games.Game) -> list[int]:
    return ENGINE._alive(g)


def _name(g: games.Game, uid: int) -> str:
    return ENGINE._name(g, uid)


async def _dm(bot: Any, g: games.Game, uid: int, text: str,
              rows: list[list[tuple[str, str]]] | None = None) -> bool:
    """پیام خصوصی به بازیکن؛ اگر نشد در صف می‌ماند."""
    if rows:
        rows = [[(t, d) for t, d in row] for row in rows]
    try:
        await bot.send_message(uid, text, reply_markup=_markup(rows))
        return True
    except (TelegramForbiddenError, TelegramBadRequest):
        PENDING.setdefault(uid, []).append((text, rows or []))
        return False


async def flush_pending(bot: Any, uid: int) -> int:
    """نقش‌های معطل‌مانده را بعد از /start تحویل بده."""
    items = PENDING.pop(uid, [])
    sent = 0
    for text, rows in items:
        try:
            await bot.send_message(uid, text, reply_markup=_markup(rows))
            sent += 1
        except (TelegramForbiddenError, TelegramBadRequest):
            PENDING.setdefault(uid, []).append((text, rows))
            break
    return sent


def _night_rows(g: games.Game, uid: int) -> list[list[tuple[str, str]]]:
    role = g.state["roles"].get(uid)
    rows: list[list[tuple[str, str]]] = []
    for target in _alive(g):
        if role == M.MAFIA and g.state["roles"].get(target) == M.MAFIA:
            continue
        rows.append([(_name(g, target)[:20], f"mg:{g.key}:night:{target}")])
    return rows


async def _start_night(bot: Any, g: games.Game, chat_id: int) -> None:
    st = g.state
    alive = _alive(g)
    hints = {
        M.MAFIA: "🕵️ یک نفر را برای حذف انتخاب کن.",
        M.DOCTOR: "🩺 یک نفر را نجات بده (خودت هم می‌شود).",
        M.DETECTIVE: "🔍 نقش یک نفر را تحقیق کن.",
    }
    for uid in alive:
        role = st["roles"].get(uid)
        if role in hints:
            await _dm(bot, g, uid, f"🌙 <b>شب {st['day']}</b>\n{hints[role]}",
                      _night_rows(g, uid))
        else:
            await _dm(bot, g, uid, f"🌙 شب {st['day']} — شهر در خواب است. 😴")


def _night_complete(g: games.Game) -> bool:
    st = g.state
    need = {"mafia"}
    if any(r == M.DOCTOR and st["alive"].get(u) for u, r in st["roles"].items()):
        need.add("doctor")
    if any(r == M.DETECTIVE and st["alive"].get(u) for u, r in st["roles"].items()):
        need.add("detective") if _detective_enabled(g) else None
    return all(k in st["night"] for k in need)


def _detective_enabled(g: games.Game) -> bool:
    st = g.state
    if st.get("day") != 1:
        return True
    # نتیجه‌ی کارآگاه فقط یک شب مصرف می‌شود؛ حضور نقش را از roles می‌فهمیم
    return any(r == M.DETECTIVE for r in st["roles"].values())


async def _broadcast(bot: Any, g: games.Game, chat_id: int,
                     events: list[M.Event], text: str = "") -> None:
    """رویدادها را پخش کن و پیام اصلی را تازه کن."""
    if text:
        await bot.send_message(chat_id, text)
    for ev in events:
        if ev.uid is None:
            await bot.send_message(chat_id, ev.text, reply_markup=_markup(ev.buttons))
        else:
            await _dm(bot, g, ev.uid, ev.text, ev.buttons)
    await _render(bot, g, chat_id)


async def _render(bot: Any, g: games.Game, chat_id: int, note: str = "") -> None:
    text, rows = ENGINE.render(g)
    if note:
        text = f"<i>{note}</i>\n\n{text}"
    if g.state.get("phase") == "night":
        rows = rows + [[("🌅 پایان شب", "mafia:resolve")]]
    elif g.state.get("phase") == "day":
        rows = rows + [[("🗳 پایان رأی‌گیری", "mafia:tally")]]
    # پیام اصلی را ویرایش کن (اگر ممکن بود)
    msg_id = g.state.get("ui_msg")
    if msg_id:
        try:
            await bot.edit_message_text(text, chat_id=chat_id, message_id=msg_id,
                                        reply_markup=_markup(rows))
            return
        except (TelegramBadRequest, TelegramForbiddenError):
            pass
    sent = await bot.send_message(chat_id, text, reply_markup=_markup(rows))
    g.state["ui_msg"] = sent.message_id


def _get_by_chat(cq: CallbackQuery) -> games.Game | None:
    return BY_CHAT.get(cq.message.chat.id) if cq.message else None


# ── هندلرها ────────────────────────────────────────────────────────────────
@router.callback_query(F.data == "game:mafia")
async def mafia_new(cq: CallbackQuery) -> None:
    chat_id = cq.message.chat.id
    name = cq.from_user.full_name
    g = games.create("mafia", f"bot:{chat_id}", cq.from_user.id)
    ENGINE.join(g, cq.from_user.id, name)
    BY_CHAT[chat_id] = g
    BY_KEY[g.key] = g
    await cq.answer("لابی ساخته شد — بقیه را دعوت کن!")
    text, rows = ENGINE.render(g)
    sent = await cq.message.answer(text, reply_markup=_markup(rows))
    g.state["ui_msg"] = sent.message_id


@router.callback_query(F.data.startswith("mafia:"))
async def mafia_click(cq: CallbackQuery) -> None:
    cmd = (cq.data or "").replace("mafia:", "")
    chat_id = cq.message.chat.id
    bot = cq.bot

    # «بازی جدید» حتی بعد از پایان دسته (وقتی وضعیت پاک شده) هم باید کار کند
    if cmd == "new":
        await mafia_new(cq)
        return

    g = _get_by_chat(cq)
    if not g or g.finished:
        await cq.answer("بازی فعالی نیست. با دکمه‌ی «مافیا» یکی بساز.", show_alert=True)
        return

    if cmd == "join":
        ok, msg, _ev = ENGINE.join(g, cq.from_user.id, cq.from_user.full_name)
        await cq.answer(msg, show_alert=not ok)
        await _render(bot, g, chat_id)
        return

    if cmd == "start":
        ok, msg, events = ENGINE.start(g, cq.from_user.id)
        if not ok:
            await cq.answer(msg, show_alert=True)
            return
        await cq.answer("شب اول شروع شد 🌙")
        await bot.send_message(chat_id, events[0].text)
        failed = []
        for ev in events[1:]:
            if ev.uid is not None and not await _dm(bot, g, ev.uid, ev.text, ev.buttons):
                failed.append(_name(g, ev.uid))
        if failed:
            await bot.send_message(
                chat_id, "⚠️ این بازیکن‌ها باید ربات را استارت کنند تا نقششان بیاید:\n"
                + "، ".join(failed) + "\n(نقش‌شان به‌محض /start تحویل می‌شود.)")
        await _start_night(bot, g, chat_id)
        await _render(bot, g, chat_id)
        return

    if cmd == "cancel":
        g.finished = True
        g.state["phase"] = "end"
        g.state["winner"] = g.state.get("winner")
        await cq.answer("لغو شد")
        await bot.send_message(chat_id, "❌ بازی مافیا لغو شد.")
        BY_CHAT.pop(chat_id, None)
        BY_KEY.pop(g.key, None)
        return

    if cmd.startswith("night:"):
        target = int(cmd.split(":")[1])
        ok, msg = ENGINE.night_action(g, cq.from_user.id, target)
        if not ok:
            await cq.answer(msg, show_alert=True)
            return
        await cq.answer(msg)
        if _night_complete(g):
            await _finish_night(bot, g, chat_id)
        return

    if cmd == "tally":
        if g.state["phase"] != "day":
            await cq.answer("الان روز نیست.", show_alert=True)
            return
        await cq.answer("رأی‌گیری بسته شد 🗳")
        await _finish_vote(bot, g, chat_id)
        return

    if cmd == "resolve":
        if cq.from_user.id not in (g.owner, *g.state["order"]):
            await cq.answer("فقط بازیکن‌ها.", show_alert=True)
            return
        await cq.answer("شب تمام شد 🌅")
        await _finish_night(bot, g, chat_id)
        return

    if cmd.startswith("vote:"):
        raw = cmd.split(":")[1]
        target = None if raw == "0" else int(raw)
        ok, msg = ENGINE.vote(g, cq.from_user.id, target)
        if not ok:
            await cq.answer(msg, show_alert=True)
            return
        await cq.answer(msg)
        if len(g.state["votes"]) >= len(_alive(g)):
            await _finish_vote(bot, g, chat_id)
        else:
            await _render(bot, g, chat_id)
        return

    await cq.answer("؟", show_alert=True)


@router.callback_query(F.data.startswith("mg:"))
async def mafia_dm_click(cq: CallbackQuery) -> None:
    parts = (cq.data or "").split(":")
    if len(parts) < 4:
        await cq.answer("دکمه‌ی نامعتبر.", show_alert=True)
        return
    _p, key, act, target = parts[0], parts[1], parts[2], parts[3]
    g = BY_KEY.get(key)
    if not g or g.finished:
        await cq.answer("این دسته تمام شده.", show_alert=True)
        return
    if act == "night":
        ok, msg = ENGINE.night_action(g, cq.from_user.id, int(target))
        await cq.answer(msg, show_alert=not ok)
        if ok and _night_complete(g):
            await cq.answer("همه انتخاب کردند؛ نتیجه در گروه.")
            await _finish_night(cq.bot, g, BY_KEY_CHAT(g))
        return
    if act == "vote":
        ok, msg = ENGINE.vote(g, cq.from_user.id, None if target == "0" else int(target))
        await cq.answer(msg, show_alert=not ok)
        if ok and len(g.state["votes"]) >= len(_alive(g)):
            await _finish_vote(cq.bot, g, BY_KEY_CHAT(g))
        return
    await cq.answer("؟", show_alert=True)


def BY_KEY_CHAT(g: games.Game) -> int:
    for chat_id, game in BY_CHAT.items():
        if game is g:
            return chat_id
    return g.owner


async def _finish_night(bot: Any, g: games.Game, chat_id: int) -> None:
    text, events = ENGINE.resolve_night(g)
    await _broadcast(bot, g, chat_id, events, text)
    if g.finished:
        BY_CHAT.pop(chat_id, None)
        BY_KEY.pop(g.key, None)
        return
    await _dm_votes(bot, g)


async def _finish_vote(bot: Any, g: games.Game, chat_id: int) -> None:
    text, finished = ENGINE.resolve_vote(g)
    await bot.send_message(chat_id, text)
    if finished:
        await _render(bot, g, chat_id)
        BY_CHAT.pop(chat_id, None)
        BY_KEY.pop(g.key, None)
        return
    await _start_night(bot, g, chat_id)
    await _render(bot, g, chat_id)


async def _dm_votes(bot: Any, g: games.Game) -> None:
    """در روز، هر بازیکن دکمه‌های رأی را در پیام خصوصی هم می‌گیرد."""
    for uid in _alive(g):
        rows = [[(_name(g, t)[:20], f"mg:{g.key}:vote:{t}")]
                for t in _alive(g) if t != uid]
        rows.append([("🤷 رأی نمی‌دهم", f"mg:{g.key}:vote:0")])
        await _dm(bot, g, uid, f"☀️ <b>روز {g.state['day']}</b>\nبه کی رأی می‌دهی؟", rows)


@router.callback_query(F.data == "menu:games")
async def menu_games(cq: CallbackQuery) -> None:
    await cq.message.edit_text("🎮 <b>بازی‌ها</b>\nیک بازی انتخاب کن:",
                               reply_markup=K.games_menu())

```


## `userbot/worker.py`  (60699 بایت)

```python
# -*- coding: utf-8 -*-
"""ورکر اکانت کاربر — اینجاست که قابلیت‌ها «روی اکانت خودش» اجرا می‌شوند.

تصمیم طراحی مهم (طبق درخواست: بدون آی‌دی زدن):
 هر دستور در همان چتی زده می‌شود که اثر باید آنجا ظاهر شود،
 یا روی پیام طرف ریپلای می‌شود. هیچ‌جا لازم نیست chat_id بنویسی.
"""
from __future__ import annotations

import asyncio
import logging
import time
from typing import Any

from telethon import Button, TelegramClient, events
from telethon.errors import FloodWaitError, MessageNotModifiedError
from telethon.sessions import StringSession
from telethon.tl.functions.account import UpdateProfileRequest

from config import cfg
from core import games, settings as S, texttools
from core.db import db
from core.gimmicks import ACTION_FACTORY, ACTION_LABELS, GimmickBusy, GimmickEngine
from core import backup, extras, gifts, grouptools, llm, media, profile
from core.moderation import CaptchaManager
from core.grouptools import (MsgMeta, RateTracker, cfg_with_defaults, check,
                             in_night, render_welcome, toggle_lock, warn_outcome)

log = logging.getLogger("matin.userbot")

P = "."          # پیشوند دستور

HELP = """🤖 <b>متین روی اکانت تو</b>

<b>تایپینگ و اکشن جعلی</b> (در همین چت، یا با ریپلای روی پیام طرف)
<code>.تایپ 60</code> · <code>.ویس</code> · <code>.ویدیو</code> · <code>.عکس</code>
<code>.فایل</code> · <code>.استیکر</code> · <code>.لوکیشن</code> · <code>.بازی</code>
<code>.صحبت</code> (ویس‌چت) · <code>.ایمپورت</code> (نوار پیشرفت)

<b>نوشتن آرام</b>
<code>.بنویس متن دلخواه</code> → حرف‌به‌حرف با ویرایش
<code>.کلمه متن دلخواه</code> → هر کلمه یک پیام
<code>.خاموش</code> → توقف همه‌ی گیمیک‌های این چت

<b>متن</b> (روی پیام ریپلای کن)
<code>.ایموجی</code> · <code>.تصحیح</code> · <code>.ترجمه en</code>
<code>.سبک formal|casual|poetic|news|meme|child</code> · <code>.آمار</code>

<b>بازی</b>
<code>.دوز</code> (با ربات) · <code>.دوز 2</code> (دو نفره) · <code>.وردل</code> · <code>.عدد</code>

<b>گروه</b> (در گروه، ادمین باش)
<code>.قفل استیکر</code> · <code>.ضدلینک</code> · <code>.ضدفلود 5</code>
<code>.اخطار</code> (ریپلای) · <code>.حذف 20</code> · <code>.خوشامد روشن</code>
<code>.شب 23-7</code> · <code>.قفل‌ها</code>

<b>قابلیت‌های تازه</b>
<code>.افکت 🎉 متن</code> · <code>.اسپویلر متن</code> · <code>.ری‌اکشن 🔥</code> (ریپلای)
<code>.درافت متن</code> (تایپ بی‌ارسال) · <code>.استوری</code> (ریپلای روی عکس)

<b>ضد ربات / فدرال</b>
<code>.کپچا</code> (تازه‌وارد باید سؤال را حل کند) · <code>.فدرال بن دلیل</code> (ریپلای)
<code>.فدرال لیست</code> · <code>.فدرال آزاد</code>

<b>انیمیشن، میم، لینک</b>
<code>.انیمیشن 🎉</code> (ریپلای) · <code>.میم بالا | پایین</code> (ریپلای عکس)
<code>.کوتاه https://…</code> · <code>.پیست متن</code> · <code>.تایپ‌بین</code>
<code>.پوستر ۱۲ | روز تا کنکور</code> · <code>.خلاصه</code> (ریپلای، آفلاین)

<b>آرشیو، معنا، استارز</b>
<code>.معنا کلمه</code> (با غلط املایی هم می‌گیرد) · <code>.آرشیو</code> (HTML)
<code>.استارز</code> · <code>.پس‌زمینه</code> (ریپلای روی عکس)

<b>ابزار</b>
<code>.منو</code> · <code>.پاک 15</code> · <code>.جستجو کلمه</code>
<code>.محاسبه 2^10</code> · <code>.کیوآر متن</code> · <code>.کلون</code> (ریپلای)
<code>.بازگشت</code> · <code>.ساعت‌روشن</code> · <code>.دوز 2</code> · <code>.دانجن</code>
<code>.یادآور 10 جلسه</code> · <code>.پروفایل</code> · <code>.عکسساعت</code>
"""


class AccountWorker:
    def __init__(self, uid: int, session_str: str) -> None:
        self.uid = uid
        self.session_str = session_str
        self.client: TelegramClient | None = None
        self.settings: dict[str, Any] = {}
        self.engine: GimmickEngine | None = None
        self.games: dict[int, games.Game] = {}      # chat_id → بازی فعال
        self.running = False
        self._reminder_task: asyncio.Task | None = None
        self._rotate_task: asyncio.Task | None = None
        self.group_cache: dict[int, dict[str, Any]] = {}
        self._admin_cache: dict[int, tuple[float, bool]] = {}
        self._fed_cache: dict[int, tuple[float, bool]] = {}
        self._typing_seen: dict[tuple[int, int], float] = {}
        self.captcha = CaptchaManager()
        self._captcha_task: asyncio.Task | None = None
        self.rate = RateTracker()
        self.rot_state = profile.RotateState()

    # ── چرخه عمر ─────────────────────────────────────────────────────────────
    async def start(self) -> tuple[bool, str]:
        try:
            self.client = TelegramClient(StringSession(self.session_str),
                                         cfg.api_id, cfg.api_hash)
            await self.client.connect()
            if not await self.client.is_user_authorized():
                return False, "session منقضی شده؛ دوباره وصل کن."
            me = await self.client.get_me()
            self.settings = await S.load(self.uid)
            self.engine = GimmickEngine(self.client, self.uid, self.settings)
            self._register()
            self.running = True
            self._reminder_task = asyncio.create_task(self._reminder_loop())
            self._rotate_task = asyncio.create_task(self._rotate_loop())
            self._captcha_task = asyncio.create_task(self._captcha_loop())
            log.info("worker up for %s (@%s)", self.uid, me.username)
            return True, "ok"
        except Exception as e:                                     # noqa: BLE001
            log.exception("worker start failed")
            return False, f"اتصال ناموفق: {type(e).__name__}"

    async def stop(self) -> None:
        self.running = False
        if self.engine:
            self.engine.stop()
        for t in (self._reminder_task, self._rotate_task, self._captcha_task):
            if t:
                t.cancel()
        if self.client:
            try:
                await self.client.disconnect()
            except Exception:                                      # noqa: BLE001
                pass

    async def reload_settings(self) -> None:
        self.settings = await S.load(self.uid)
        if self.engine:
            self.engine.s = self.settings

    # ── ثبت هندلرها ──────────────────────────────────────────────────────────
    def _register(self) -> None:
        assert self.client

        @self.client.on(events.NewMessage(outgoing=True))
        async def on_outgoing(event: events.NewMessage.Event) -> None:
            text = (event.raw_text or "").strip()
            if not text.startswith(P):
                await self._maybe_save(event)
                return
            try:
                await self.handle_command(event, text[len(P):].strip())
            except FloodWaitError as e:
                await event.reply(f"⏳ تلگرام {e.seconds} ثانیه محدودم کرد.")
            except Exception as e:                                 # noqa: BLE001
                log.exception("command failed")
                await event.reply(f"❌ خطا: {type(e).__name__}")

        @self.client.on(events.NewMessage(incoming=True))
        async def on_incoming(event: events.NewMessage.Event) -> None:
            await self._maybe_save(event)
            await self._maybe_game_input(event)
            await self._maybe_group_guard(event)

        @self.client.on(events.ChatAction())
        async def on_action(event: events.ChatAction.Event) -> None:
            await self._maybe_welcome(event)
            await self._maybe_captcha(event)

        @self.client.on(events.CallbackQuery())
        async def on_button(event: events.CallbackQuery.Event) -> None:
            await self.handle_button(event)

        @self.client.on(events.Raw())
        async def on_raw(update: Any) -> None:
            await self._maybe_typing_watch(update)

    # ── ذخیره خودکار برای جستجو ─────────────────────────────────────────────
    async def _maybe_save(self, event: Any) -> None:
        if not self.settings.get("general.autosave", True):
            return
        try:
            sender = ""
            if event.sender:
                sender = getattr(event.sender, "username", "") or str(event.sender_id)
            await db.save_msg(self.uid, event.chat_id, event.id, sender,
                              event.raw_text or "", "text")
        except Exception:                                          # noqa: BLE001
            pass

    # ── پردازش دستور ────────────────────────────────────────────────────────
    async def handle_command(self, event: Any, body: str) -> None:
        assert self.engine
        chat = await event.get_chat()
        chat_id = event.chat_id
        parts = body.split(" ", 1)
        cmd = parts[0].strip()
        arg = parts[1].strip() if len(parts) > 1 else ""
        reply = await event.get_reply_message()

        # ── راهنما و منو
        if cmd in ("راهنما", "help", "start"):
            await event.respond(HELP)
            return
        if cmd in ("منو", "menu"):
            await event.respond("🤖 منوی متین:", buttons=self._main_menu())
            return

        # ── اکشن‌های جعلی
        action_map = {
            "تایپ": "typing", "تایپینگ": "typing", "ویس": "voice", "ویدیو": "video",
            "ویدیوگرد": "round", "عکس": "photo", "فایل": "document", "استیکر": "sticker",
            "لوکیشن": "location", "مخاطب": "contact", "بازی": "game",
            "صحبت": "speaking", "ایمپورت": "import",
        }
        if cmd in action_map:
            seconds = int(arg) if arg.isdigit() else int(self.settings.get("fake.duration", 60))
            try:
                await self.engine.fake_action(chat, action_map[cmd], seconds, chat_id=chat_id)
            except GimmickBusy as e:
                await event.reply(f"⛔ {e}")
                return
            await event.delete()
            return

        # ── نوشتن آرام
        if cmd in ("بنویس", "تایپ‌کن", "tw"):
            text = arg or (reply.raw_text if reply and reply.raw_text else "")
            if not text:
                await event.reply("متن را بعد از دستور بنویس: `.بنویس سلام`")
                return
            await event.delete()
            try:
                await self.engine.typewriter(chat, text, chat_id=chat_id)
            except GimmickBusy as e:
                await event.reply(f"⛔ {e}")
            return

        if cmd in ("کلمه", "کلمه‌به‌کلمه", "wbw"):
            text = arg or (reply.raw_text if reply and reply.raw_text else "")
            if not text:
                await event.reply("متن را بده: `.کلمه سلام چطوری`")
                return
            await event.delete()
            try:
                await self.engine.word_by_word(chat, text, chat_id=chat_id)
            except GimmickBusy as e:
                await event.reply(f"⛔ {e}")
            return

        if cmd in ("خاموش", "stop"):
            n = self.engine.stop(chat_id)
            await event.reply(f"🛑 {n} گیمیک متوقف شد." if n else "چیزی فعال نبود.")
            return

        # ── متن (روی ریپلای)
        if cmd in ("ایموجی", "emoji"):
            src = reply.raw_text if reply else arg
            if not src:
                await event.reply("روی یک پیام ریپلای کن یا متن بده.")
                return
            density = float(arg) if arg.replace(".", "").isdigit() else self.settings.get("text.emoji_density", 0.35)
            await event.respond(texttools.emojify(src, density, self.settings.get("text.emoji_mode", "both")))
            await event.delete()
            return

        if cmd in ("تصحیح", "correct"):
            src = reply.raw_text if reply else arg
            if not src:
                await event.reply("روی پیام ریپلای کن.")
                return
            fixed, fixes = texttools.autocorrect(src)
            body_txt = f"✅ {fixed}"
            if fixes:
                body_txt += "\n\n" + "\n".join(f"• {f}" for f in fixes[:6])
            await event.respond(body_txt)
            await event.delete()
            return

        if cmd in ("ترجمه", "translate"):
            src = reply.raw_text if reply else arg
            if not src:
                await event.reply("روی پیام ریپلای کن.")
                return
            target = arg if arg and arg != src else self.settings.get("text.lang", "fa")
            try:
                out = await llm.translate(src, target)
                await event.respond(f"🌐 {out}")
            except llm.NotConfigured as e:
                await event.reply(str(e))
            await event.delete()
            return

        if cmd in ("سبک", "style", "بازنویسی"):
            src = reply.raw_text if reply else arg
            style = arg if arg in texttools.STYLE_LABELS else self.settings.get("text.style", "formal")
            if reply is None and arg in texttools.STYLE_LABELS:
                src = reply.raw_text if reply else ""
            if not src:
                await event.reply("روی پیام ریپلای کن؛ مثال: `.سبک poetic`")
                return
            await event.respond(texttools.restyle(src, style))
            await event.delete()
            return

        if cmd in ("آمار", "stats"):
            src = reply.raw_text if reply else arg
            st = texttools.stats(src or "")
            await event.reply("📊 " + " · ".join(f"{k}: {v}" for k, v in st.items()))
            return

        # ── خودتخریب
        if cmd in ("پاک", "sdm"):
            seconds = int(arg) if arg.isdigit() else 15
            text = reply.raw_text if reply and reply.raw_text else "این پیام پاک می‌شود"
            await self.engine.selfdestruct(chat, text, seconds, chat_id=chat_id)
            await event.delete()
            return

        # ── بازی‌ها
        if cmd in ("دوز", "ttt"):
            two = arg in ("2", "دو", "دو‌نفره", "دونفره")
            g = games.create("ttt", f"acc{self.uid}:{chat_id}", self.uid,
                             vs_ai=not two, difficulty="hard")
            self.games[chat_id] = g
            await self._render_game(event, g)
            return

        if cmd in ("وردل", "wordle"):
            g = games.create("wordle", f"acc{self.uid}:{chat_id}", self.uid)
            self.games[chat_id] = g
            await self._render_game(event, g)
            return

        if cmd in ("عدد", "guess"):
            g = games.create("guess", f"acc{self.uid}:{chat_id}", self.uid)
            self.games[chat_id] = g
            await self._render_game(event, g)
            return

        # ── ابزارها
        if cmd == "جستجو":
            if not arg:
                await event.reply("مثال: `.جستجو قرارداد`")
                return
            rows = await db.search(self.uid, arg, 8)
            if not rows:
                await event.reply("چیزی پیدا نشد.")
                return
            body_txt = "\n\n".join(f"• {r['text'][:90]}" for r in rows)
            await event.reply(f"🔎 {len(rows)} نتیجه:\n\n{body_txt}")
            return

        if cmd == "یادآور":
            bits = arg.split(" ", 1)
            if len(bits) < 2 or not bits[0].isdigit():
                await event.reply("مثال: `.یادآور 10 جلسه ساعت ۵`")
                return
            run_at = time.time() + int(bits[0]) * 60
            await db.add_reminder(self.uid, chat_id, bits[1], run_at)
            await event.reply(f"⏰ {bits[0]} دقیقه دیگر یادت می‌اندازم.")
            return

        if cmd == "پروفایل":
            me = await self.client.get_me()
            await event.reply(f"👤 @{me.username} · {me.first_name}\n"
                              f"بیو: {me.about if hasattr(me, 'about') else '-'}")
            return

        if cmd in ("عکس‌ساعت", "عکسساعت"):
            await event.reply("این قابلیت از داخل خود ربات (بخش پروفایل) با دکمه اجرا می‌شود.")
            return

        # ── مدیریت گروه ─────────────────────────────────────────────────────
        if cmd in ("قفل", "lock"):
            if not event.is_group:
                await event.reply("این دستور مخصوص گروه است.")
                return
            if not await self._is_admin(event):
                await event.reply("👮 فقط ادمین‌ها.")
                return
            cfg = await self._group_cfg(chat_id)
            if not arg:
                await event.reply("🔒 قفل‌های فعلی: " +
                                  (", ".join(cfg["locks"]) or "هیچ") + "\n" +
                                  "مثال: `.قفل استیکر`")
                return
            try:
                cfg = toggle_lock(cfg, arg)
            except KeyError:
                await event.reply("گزینه‌های مجاز: " + ", ".join(grouptools.LOCK_LABELS))
                return
            await db.set_group_cfg(self.uid, chat_id, "locks", cfg["locks"])
            self.group_cache[chat_id] = cfg
            state = "بسته 🔒" if arg in cfg["locks"] else "باز 🔓"
            await event.reply(f"{grouptools.LOCK_LABELS.get(arg, arg)}: {state}")

        if cmd in ("ضدلینک", "antilink"):
            await self._toggle_group(chat_id, "antilink", event)
            return
        if cmd in ("ضدفوروارد", "antiforward"):
            await self._toggle_group(chat_id, "antiforward", event)
            return
        if cmd == "ضدفلود":
            n = int(arg) if arg.isdigit() else 5
            if not await self._require_admin(event):
                return
            await db.set_group_cfg(self.uid, chat_id, "antiflood", n)
            self.group_cache.pop(chat_id, None)
            await event.reply(f"🌊 ضدفلود: {n} پیام در ۱۰ ثانیه" if n else "🌊 ضدفلود خاموش شد.")

        if cmd == "خوشامد":
            if not await self._require_admin(event):
                return
            on = arg not in ("خاموش", "off", "0")
            await db.set_group_cfg(self.uid, chat_id, "welcome", on)
            self.group_cache.pop(chat_id, None)
            await event.reply("👋 خوش‌آمدگویی روشن شد." if on else "خوش‌آمدگویی خاموش شد.")

        if cmd == "شب":
            if not await self._require_admin(event):
                return
            if "-" not in arg:
                await event.reply("مثال: `.شب 23-7` (برای خاموش‌کردن: `.شب 0-0`)")
                return
            a, b = arg.split("-")[:2]
            await db.set_group_cfg(self.uid, chat_id, "night_start", int(a))
            await db.set_group_cfg(self.uid, chat_id, "night_end", int(b))
            self.group_cache.pop(chat_id, None)
            await event.reply(f"🌙 حالت شب: {a} تا {b}")

        if cmd == "اخطار":
            if not await self._require_admin(event) or not reply:
                if not reply:
                    await event.reply("روی پیام طرف ریپلای کن.")
                return
            cfg = await self._group_cfg(chat_id)
            n = await db.add_warn(chat_id, reply.sender_id)
            out = warn_outcome(cfg, n)
            text = f"⚠️ اخطار {n}/{cfg['warn_limit']}"
            if out:
                text += f"\n{out.text}"
                try:
                    if out.kind in ("mute", "ban"):
                        await self.client.edit_permissions(chat, reply.sender_id,
                                                           send_messages=False)
                except Exception:                              # noqa: BLE001
                    pass
            await event.reply(text)

        if cmd == "حذف":
            if not await self._require_admin(event):
                return
            n = min(int(arg) if arg.isdigit() else 10, 200)
            ids = [m.id async for m in self.client.iter_messages(chat_id, limit=n + 1)]
            await self.client.delete_messages(chat_id, ids)
            try:
                await event.delete()
            except Exception:                                  # noqa: BLE001
                pass
            return

        # ── قابلیت‌های تازه تلگرام ─────────────────────────────────────────
        if cmd == "افکت":
            emoji, _, body = arg.partition(" ")
            if not body:
                await event.reply("مثال: `.افکت 🎉 تبریک!`")
                return
            ok = await extras.send_with_effect(self.client, chat, body, emoji or "🎉")
            await event.reply("🎆 با افکت رفت." if ok else "ارسال شد (کلاینت افکت را نپذیرفت).")
            return

        if cmd == "اسپویلر":
            if not arg:
                await event.reply("متن را بده: `.اسپویلر راز`")
                return
            await self.client.send_message(chat, extras.spoiler(arg), parse_mode="html")
            return

        if cmd == "ری‌اکشن":
            if not reply:
                await event.reply("روی پیام مورد نظر ریپلای کن.")
                return
            await extras.react(self.client, chat, reply.id, arg or "🔥", big=True)
            await event.delete()
            return

        if cmd in ("درافت", "draft"):
            if not arg:
                await event.reply("متن را بده: `.درافت سلام`")
                return
            ok = await extras.ghost_draft(self.client, chat, arg, 6)
            await event.reply("🖋 درافت زنده اجرا شد (پیامی ارسال نشد)." if ok
                              else "کلاینت این قابلیت را نپذیرفت.")
            return

        if cmd == "استوری":
            if not reply or not (reply.photo or reply.video):
                await event.reply("روی یک عکس ریپلای کن.")
                return
            raw = await self.client.download_media(reply, bytes)
            ok = await extras.post_story(self.client, raw, arg or "")
            await event.reply("📸 استوری گذاشته شد." if ok else "❌ استوری نشد (پریمیوم لازم است؟).")

        # ── پروفایل ─────────────────────────────────────────────────────────
        if cmd == "ساعت‌روشن":
            on = not self.settings.get("profile.clock")
            await S.set_value(self.uid, "profile.clock", on)
            await self.reload_settings()
            await event.reply("🕒 عکس با ساعت روشن شد (هر "
                              f"{self.settings.get('profile.rotate_min')} دقیقه)." if on
                              else "🕒 خاموش شد.")
            return

        if cmd == "کلون":
            if not reply:
                await event.reply("روی پروفایل طرف ریپلای کن.")
                return
            ok, msg = await profile.clone(self.client, self.uid, reply.sender_id)
            await event.reply(msg)
            return

        if cmd == "بازگشت":
            ok, msg = await profile.revert(self.client, self.uid)
            await event.reply(msg)
            return

        # ── ابزار ───────────────────────────────────────────────────────────
        if cmd in ("محاسبه", "calc"):
            try:
                await event.reply(f"🧮 {extras.fmt_num(extras.calc(arg))}")
            except (ValueError, SyntaxError):
                await event.reply("❌ عبارت معتبر نیست.")
            return

        if cmd in ("کیوآر", "qr"):
            if not arg:
                await event.reply("متن یا لینک را بده.")
                return
            from io import BytesIO
            await event.reply(file=BytesIO(extras.qr_png(arg)), attributes=[])
            return

        if cmd == "دانجن":
            g = games.create("dungeon", f"acc{self.uid}:{chat_id}", self.uid)
            self.games[chat_id] = g
            await self._render_game(event, g)
            return

        # ── کپچا و فدرال ────────────────────────────────────────────────────
        if cmd in ("کپچا", "captcha"):
            if not await self._require_admin(event):
                return
            on = arg not in ("خاموش", "off", "0")
            await db.set_group_cfg(self.uid, chat_id, "captcha", on)
            self.group_cache.pop(chat_id, None)
            ttl = int(self.settings.get("general.captcha_ttl", 90))
            await event.reply(
                f"🧩 کپچای ورودی روشن شد — هر تازه‌وارد {ttl} ثانیه فرصت دارد."
                if on else "🧩 کپچای ورودی خاموش شد.")
            return

        if cmd in ("فدرال", "fed"):
            sub, _, why = arg.partition(" ")
            sub = sub.strip()
            if sub in ("بن", "ban", "اخراج"):
                if not reply:
                    await event.reply("روی پیام طرف ریپلای کن: `.فدرال بن دلیل`")
                    return
                target = reply.sender_id
                await db.fed_ban(self.uid, target, why)
                try:
                    await self.client.kick_participant(chat_id, target)
                except Exception:                              # noqa: BLE001
                    pass
                await event.reply(f"⛔ {target} در لیست فدرال ثبت و از گروه اخراج شد.")
                return
            if sub in ("آزاد", "unban"):
                if not reply:
                    await event.reply("روی پیام طرف ریپلای کن: `.فدرال آزاد`")
                    return
                await db.fed_unban(self.uid, reply.sender_id)
                await event.reply("♻️ از لیست فدرال آزاد شد.")
                return
            if sub in ("لیست", "list", ""):
                rows = await db.fed_list(self.uid, 30)
                if not rows:
                    await event.reply("🕊 لیست فدرال خالی است.\n"
                                      "افزودن: `.فدرال بن دلیل` (با ریپلای)")
                    return
                body = "\n".join(f"• {r['user_id']}"
                                 + (f" — {r['reason']}" if r.get("reason") else "")
                                 for r in rows)
                await event.reply(f"🌐 بن فدرالی ({len(rows)} نفر):\n{body}")
                return
            await event.reply("`.فدرال بن دلیل` · `.فدرال آزاد` · `.فدرال لیست`")
            return

        # ── عکس: حذف پس‌زمینه ───────────────────────────────────────────────
        if cmd in ("پس‌زمینه", "حذف‌پس‌زمینه", "bg"):
            if not reply or not reply.photo:
                await event.reply("روی یک عکس ریپلای کن: `.پس‌زمینه`")
                return
            raw = await self.client.download_media(reply, bytes)
            out = media.remove_bg(raw)
            pct = round(media.alpha_ratio(out) * 100)
            from io import BytesIO
            await event.reply(f"🪄 پس‌زمینه حذف شد ({pct}٪ شفاف).",
                              file=BytesIO(out), attributes=[])
            return

        # ── استارز و گیفت ───────────────────────────────────────────────────
        if cmd in ("استارز", "stars", "گیفت", "gift"):
            try:
                bal = await gifts.stars_balance(self.client)
                rows = await gifts.my_gifts(self.client)
                await event.reply(gifts.format_balance(bal) + "\n\n"
                                  + gifts.format_gifts(rows), parse_mode="html")
            except gifts.StarsUnavailable as e:
                await event.reply(str(e))
            return

        # ── جستجوی معنایی و آرشیو ───────────────────────────────────────────
        if cmd in ("معنا", "sem"):
            if not arg:
                await event.reply("`.معنا کلمه` — با غلط املایی هم پیدا می‌کند.")
                return
            rows = await db.recent_msgs(self.uid, 1000)
            hits = backup.search(arg, [r["text"] for r in rows], top_k=5)
            if not hits:
                await event.reply("چیزی نزدیک پیدا نشد.")
                return
            body = "\n\n".join(f"• {round(sc * 100)}٪ — {rows[i]['text'][:120]}"
                                for sc, i in hits)
            await event.reply(f"🧠 نزدیک‌ترین‌ها به «{arg}»:\n\n{body}")
            return

        if cmd in ("آرشیو", "backup"):
            rows = await db.recent_msgs(self.uid, 2000)
            if not rows:
                await event.reply("آرشیو خالی است.")
                return
            st = backup.stats(rows)
            from io import BytesIO
            page = backup.export_html(rows, "آرشیو متین").encode("utf-8")
            await event.reply(f"📦 {st['messages']} پیام از {st['chats']} چت — "
                              f"HTML آفلاین ضمیمه شد.",
                              file=BytesIO(page), force_document=True,
                              attributes=[])
            return

        # ── انیمیشن ایموجی (A16) ───────────────────────────────────────────
        if cmd in ("انیمیشن", "anim"):
            if not reply:
                await event.reply("روی پیام مورد نظر ریپلای کن: `.انیمیشن 🎉`")
                return
            emoji = (arg or "🎉").strip()
            ok = await extras.emoji_interaction(self.client, chat, reply.id, emoji)
            if ok:
                await event.delete()
            else:
                await event.reply("❌ کلاینت این انیمیشن را نپذیرفت.")
            return

        # ── گزارش تایپ (A17) ────────────────────────────────────────────────
        if cmd in ("تایپ‌بین", "typingwatch"):
            if not await self._require_admin(event):
                return
            on = arg not in ("خاموش", "off", "0")
            await db.set_group_cfg(self.uid, chat_id, "typing_watch", on)
            self.group_cache.pop(chat_id, None)
            await event.reply("👀 گزارش تایپ روشن شد." if on
                              else "👀 گزارش تایپ خاموش شد.")
            return

        # ── میم‌ساز (F8) ────────────────────────────────────────────────────
        if cmd in ("میم", "meme"):
            if not reply or not reply.photo:
                await event.reply("روی یک عکس ریپلای کن: `.میم بالا | پایین`")
                return
            top, _, bottom = arg.partition("|")
            raw = await self.client.download_media(reply, bytes)
            out = media.meme(raw, top.strip(), bottom.strip())
            from io import BytesIO
            await event.reply(file=BytesIO(out), attributes=[], force_document=False)
            return

        # ── خلاصه‌سازی آفلاین ───────────────────────────────────────────────
        if cmd in ("خلاصه", "sum"):
            src = arg or (reply.raw_text if reply and reply.raw_text else "")
            if not src:
                await event.reply("روی چند پیام ریپلای کن یا متن بده: `.خلاصه`")
                return
            out = texttools.summarize(src, 3)
            await event.reply(f"🧾 {out}")
            return

        # ── پوستر پروفایل (E9) ──────────────────────────────────────────────
        if cmd in ("پوستر", "poster"):
            if not arg:
                await event.reply("`.پوستر ۱۲ | روز تا کنکور`")
                return
            big, _, small = arg.partition("|")
            from io import BytesIO
            png = media.poster_pfp(big.strip(), small.strip())
            await event.reply(file=BytesIO(png), attributes=[])
            return

        # ── کوتاه‌کردن لینک و پیست (I8) ─────────────────────────────────────
        if cmd in ("کوتاه", "short"):
            if not arg:
                await event.reply("`.کوتاه https://…`")
                return
            try:
                short = await asyncio.to_thread(extras.shorten, arg)
                await event.reply(f"🔗 {short}")
            except ValueError as e:
                await event.reply(f"❌ {e}")
            except Exception as e:                             # noqa: BLE001
                await event.reply(f"❌ سرویس پاسخ نداد ({type(e).__name__}).")
            return

        if cmd in ("پیست", "paste"):
            if not arg:
                await event.reply("متن را بده: `.پیست متن طولانی`")
                return
            try:
                url = await asyncio.to_thread(extras.pastebin, arg)
                await event.reply(f"📋 {url}")
            except Exception as e:                             # noqa: BLE001
                await event.reply(f"❌ سرویس پاسخ نداد ({type(e).__name__}).")
            return

        await event.reply("دستور ناشناخته. `.راهنما` را بزن.")

    # ── ورودی بازی‌ها ───────────────────────────────────────────────────────
    async def _maybe_game_input(self, event: Any) -> None:
        g = self.games.get(event.chat_id)
        if not g or g.finished:
            return
        text = (event.raw_text or "").strip()
        if not text:
            return
        if g.kind == "wordle":
            ok, msg = games.handle("wordle", g, self.uid, "", text)
            if ok:
                await self._render_game(event, g, msg)
        elif g.kind == "guess":
            ok, msg = games.handle("guess", g, self.uid, "", text)
            if ok:
                await self._render_game(event, g, msg)
        elif g.kind == "ttt" and g.state.get("vs_ai") and text.isdigit():
            idx = int(text)
            if 0 <= idx <= 8:
                games.handle("ttt", g, self.uid, f"ttt:{idx}")
                await self._render_game(event, g)

    async def _render_game(self, event: Any, g: games.Game, note: str = "") -> None:
        text, rows = games.render(g.kind, g)
        if note:
            text = f"{note}\n\n{text}"
        buttons = [[Button.inline(lbl, data.encode()) for lbl, data in row] for row in rows]
        try:
            if getattr(event, "edit", None) and not isinstance(event, events.NewMessage.Event):
                await event.edit(text, buttons=buttons)
            else:
                await event.respond(text, buttons=buttons)
        except MessageNotModifiedError:
            pass

    # ── دکمه‌ها و منو ───────────────────────────────────────────────────────
    def _main_menu(self) -> list[list[Any]]:
        return [
            [Button.inline("⌨️ تایپینگ جعلی", b"m:fake"), Button.inline("✍️ نوشتن آرام", b"m:slow")],
            [Button.inline("🎭 متن و سبک", b"m:text"), Button.inline("🎮 بازی", b"m:games")],
            [Button.inline("👤 پروفایل", b"m:profile"), Button.inline("⚙️ تنظیمات", b"m:settings")],
            [Button.inline("❓ راهنما", b"m:help")],
        ]

    async def handle_button(self, event: Any) -> None:
        data = event.data.decode()
        if data.startswith("cap:"):
            await self._on_captcha_button(event)
            return
        if data == "m:fake":
            await event.edit("⌨️ نوع اکشن را انتخاب کن:", buttons=[
                [Button.inline("در حال نوشتن", b"a:typing:60"), Button.inline("ضبط ویس", b"a:voice:60")],
                [Button.inline("صحبت در ویس‌چت", b"a:speaking:60"), Button.inline("ارسال عکس", b"a:photo:30")],
                [Button.inline("بازگشت", b"m:main")]])
        elif data == "m:slow":
            await event.edit("✍️ روش نوشتن آرام:\n"
                             "برای متن دلخواه بنویس: `.بنویس متن`\n"
                             "کلمه‌به‌کلمه: `.کلمه متن`", buttons=[[Button.inline("بازگشت", b"m:main")]])
        elif data == "m:text":
            await event.edit("🎭 روی پیام طرف ریپلای کن و بزن:\n"
                             "`.ایموجی` · `.تصحیح` · `.ترجمه` · `.سبک poetic`",
                             buttons=[[Button.inline("بازگشت", b"m:main")]])
        elif data == "m:games":
            await event.edit("🎮 بازی‌ها:", buttons=[
                [Button.inline("دوز با ربات", b"g:ttt"), Button.inline("وردل", b"g:wordle")],
                [Button.inline("حدس عدد", b"g:guess")],
                [Button.inline("بازگشت", b"m:main")]])
        elif data == "m:profile":
            await event.edit("👤 `پروفایل` را در چت بزن یا از ربات استفاده کن.",
                             buttons=[[Button.inline("بازگشت", b"m:main")]])
        elif data == "m:settings":
            s = self.settings
            await event.edit(
                f"⚙️ تنظیمات فعلی:\nسرعت تایپ: {s.get('typing.cps')} حرف/ثانیه\n"
                f"فاصله کلمه: {s.get('words.delay_ms')}ms\n"
                f"مدت اکشن: {s.get('fake.duration')}s\n\n"
                f"برای تغییر، از بخش «تنظیمات» در خود ربات استفاده کن.",
                buttons=[[Button.inline("بازگشت", b"m:main")]])
        elif data == "m:help":
            await event.edit(HELP, buttons=[[Button.inline("بازگشت", b"m:main")]])
        elif data == "m:main":
            await event.edit("🤖 منوی متین:", buttons=self._main_menu())
        elif data.startswith("a:"):
            _, action, secs = data.split(":")
            try:
                await self.engine.fake_action(event.chat_id, action, int(secs),
                                              chat_id=event.chat_id)      # type: ignore[union-attr]
                await event.answer(f"شروع شد: {ACTION_LABELS.get(action, action)}")
                await event.delete()
            except GimmickBusy as e:
                await event.answer(str(e), alert=True)
        elif data.startswith("g:"):
            kind = data.split(":")[1]
            g = games.create(kind, f"acc{self.uid}:{event.chat_id}", self.uid)
            self.games[event.chat_id] = g
            await self._render_game(event, g)
        elif data.startswith(("ttt:", "wordle:", "guess:")):
            kind = data.split(":")[0]
            g = self.games.get(event.chat_id)
            if not g or g.kind != kind:
                await event.answer("بازی فعال نیست.", alert=True)
                return
            if data.endswith(":new"):
                g = games.create(kind, f"acc{self.uid}:{event.chat_id}", self.uid)
                self.games[event.chat_id] = g
                await self._render_game(event, g)
                return
            ok, msg = games.handle(kind, g, event.sender_id, data)
            if not ok:
                await event.answer(msg, alert=True)
                return
            await self._render_game(event, g, msg)

    # ── یادآورها ────────────────────────────────────────────────────────────
    async def _reminder_loop(self) -> None:
        while self.running:
            try:
                for r in await db.due_reminders():
                    if r["uid"] != self.uid:
                        continue
                    try:
                        await self.client.send_message(r["chat_id"] or "me",
                                                       f"⏰ یادآور: {r['text']}")
                    except Exception:                              # noqa: BLE001
                        pass
                    await db.mark_reminder_done(r["id"])
            except asyncio.CancelledError:
                return
            except Exception:                                      # noqa: BLE001
                log.exception("reminder loop")
            await asyncio.sleep(30)

    # ── کمکی‌های گروه ───────────────────────────────────────────────────────
    async def _group_cfg(self, chat_id: int) -> dict[str, Any]:
        if chat_id not in self.group_cache:
            raw = await db.group_cfg(self.uid, chat_id)
            self.group_cache[chat_id] = cfg_with_defaults(raw)
        return self.group_cache[chat_id]

    @staticmethod
    async def _del_later(msg: Any, delay: float) -> None:
        """پیام موقت را بعد از چند ثانیه پاک کن (بدون بلاک‌کردن هندلر)."""
        try:
            await asyncio.sleep(delay)
            if hasattr(msg, "delete"):
                await msg.delete()
        except Exception:                                  # noqa: BLE001
            pass

    async def _is_fed_banned(self, user_id: int) -> bool:
        """با کش ۶۰ ثانیه‌ای تا هر پیام یک کوئری دیتابیس نزند."""
        now = time.time()
        hit = self._fed_cache.get(user_id)
        if hit and now - hit[0] < 60:
            return hit[1]
        try:
            banned = await db.fed_is_banned(self.uid, user_id)
        except Exception:                                  # noqa: BLE001
            banned = False
        self._fed_cache[user_id] = (now, banned)
        return banned

    async def _is_admin(self, event: Any) -> bool:
        """نتیجه ۶۰ ثانیه کش می‌شود تا در گروه شلوغ، درخواست تکراری نرود."""
        key = event.chat_id
        cached = self._admin_cache.get(key)
        now = time.time()
        if cached and now - cached[0] < 60:
            return cached[1]
        try:
            perms = await self.client.get_permissions(key, "me")
            is_admin = bool(perms.is_admin or perms.is_creator)
        except Exception:                                      # noqa: BLE001
            is_admin = False
        self._admin_cache[key] = (now, is_admin)
        return is_admin

    async def _require_admin(self, event: Any) -> bool:
        if not event.is_group:
            await event.reply("این دستور مخصوص گروه است.")
            return False
        if not await self._is_admin(event):
            await event.reply("👮 فقط ادمین‌ها.")
            return False
        return True

    async def _toggle_group(self, chat_id: int, key: str, event: Any) -> None:
        if not await self._require_admin(event):
            return
        cfg = await self._group_cfg(chat_id)
        new = not cfg.get(key, False)
        await db.set_group_cfg(self.uid, chat_id, key, new)
        self.group_cache.pop(chat_id, None)
        await event.reply(("✅ " if new else "❌ ") + key)

    # ── نگهبان گروه (اجرای واقعی تصمیم‌ها) ─────────────────────────────────
    async def _maybe_group_guard(self, event: Any) -> None:
        if not (event.is_group or event.is_channel):
            return
        if await db.is_blacklisted(self.uid, event.chat_id):
            return
        cfg = await self._group_cfg(event.chat_id)
        if not cfg.get("enabled", True):
            return

        # بن فدرالی: عضو بن‌شده در هر گروه تو اخراج می‌شود
        if cfg.get("fed_enforce") and event.sender_id:
            if await self._is_fed_banned(event.sender_id):
                try:
                    await self.client.kick_participant(event.chat_id, event.sender_id)
                    await event.respond("⛔ این کاربر در لیست فدرال است.")
                except Exception:                              # noqa: BLE001
                    pass
                return
        # اگر هیچ نگهبانی روشن نیست، هزینه‌ی شبکه نکن
        guard_on = (cfg.get("antilink") or cfg.get("antiforward")
                    or cfg.get("antibot") or int(cfg.get("antiflood") or 0)
                    or cfg.get("locks") or cfg.get("log_chat"))
        if not guard_on:
            return

        text = event.raw_text or ""
        media_type = "text"
        if getattr(event, "photo", None):
            media_type = "photo"
        elif getattr(event, "video", None):
            media_type = "video"
        elif getattr(event, "voice", None):
            media_type = "voice"
        elif getattr(event, "sticker", None):
            media_type = "sticker"
        elif getattr(event, "gif", None):
            media_type = "gif"
        elif getattr(event, "document", None):
            media_type = "document"

        sender = event.sender
        meta = MsgMeta(
            text=text, kind=media_type,
            is_forward=bool(getattr(event.message, "fwd_from", None)),
            is_bot=bool(getattr(sender, "bot", False)),
            has_link="t.me/" in text or "http://" in text or "https://" in text,
            has_username="@" in text,
            sender_id=event.sender_id or 0,
            sender_username=getattr(sender, "username", "") or "",
            sender_name=getattr(sender, "first_name", "") or "",
            is_service=bool(getattr(event.message, "action", None)),
        )
        if meta.is_bot or meta.is_admin:
            return
        meta.is_admin = await self._is_admin(event) if event.is_group else False

        self.rate.hit(event.chat_id, meta.sender_id)
        actions = check(cfg, meta, self.rate, event.chat_id)
        await self._apply_actions(event, actions, cfg)

    async def _apply_actions(self, event: Any, actions: list[Any],
                             cfg: dict[str, Any]) -> None:
        delete = any(a.kind == "delete" for a in actions)
        reason_caption = next((a.text for a in actions if a.text), "")
        if delete:
            try:
                await event.delete()
            except Exception:                                  # noqa: BLE001
                pass
        for a in actions:
            if a.kind == "warn":
                n = await db.add_warn(event.chat_id, event.sender_id)
                out = warn_outcome(cfg, n)
                msg = f"⚠️ {n}/{cfg['warn_limit']}" + (f" — {out.text}" if out else "")
                try:
                    await event.respond(msg)
                except Exception:                              # noqa: BLE001
                    pass
                if out and out.kind in ("mute", "ban", "kick"):
                    try:
                        if out.kind == "kick":
                            await self.client.kick_participant(event.chat_id, event.sender_id)
                        else:
                            await self.client.edit_permissions(
                                event.chat_id, event.sender_id, send_messages=False,
                                until_date=None if out.kind == "ban" else 3600)
                    except Exception:                          # noqa: BLE001
                        pass
            elif a.kind == "kick":
                try:
                    await self.client.kick_participant(event.chat_id, event.sender_id)
                except Exception:                              # noqa: BLE001
                    pass
            elif a.kind == "log" and cfg.get("log_chat"):
                try:
                    await self.client.send_message(
                        int(cfg["log_chat"]),
                        f"🗒 {a.reason}: {reason_caption or event.raw_text[:60]}")
                except Exception:                              # noqa: BLE001
                    pass

    async def _maybe_welcome(self, event: Any) -> None:
        if not event.user_joined:
            return
        cfg = await self._group_cfg(event.chat_id)
        if not cfg.get("welcome"):
            return
        user = await event.get_user()
        meta = MsgMeta(sender_id=getattr(user, "id", 0),
                       sender_name=getattr(user, "first_name", "") or "",
                       sender_username=getattr(user, "username", "") or "")
        chat = await event.get_chat()
        text = render_welcome(cfg.get("welcome_text", ""), meta,
                             getattr(chat, "title", "") or "")
        try:
            await self.client.send_message(event.chat_id, text)
        except Exception:                                      # noqa: BLE001
            pass


    # ═══════════════════════════════════════════════════════════════════════
    #  کپچای ورودی (ضد ربات/ضد اسپم)
    # ═══════════════════════════════════════════════════════════════════════
    async def _maybe_captcha(self, event: Any) -> None:
        """عضو تازه‌وارد باید تا N ثانیه یک سؤال ساده را جواب بدهد."""
        if not event.user_joined:
            return
        cfg = await self._group_cfg(event.chat_id)
        if not cfg.get("captcha"):
            return
        user = await event.get_user()
        uid = getattr(user, "id", 0)
        if not uid or getattr(user, "bot", False) or getattr(user, "is_self", False):
            return
        if await self._is_admin_user(event.chat_id, uid):
            return                      # ادمین‌ها معاف‌اند
        ttl = int(self.settings.get("general.captcha_ttl", 90))
        cap = self.captcha.new(event.chat_id, uid, ttl=ttl)
        name = getattr(user, "first_name", "") or ""
        buttons = [[Button.inline(label, payload.encode())]
                   for label, payload in cap.options]
        try:
            msg = await self.client.send_message(
                event.chat_id, self.captcha.prompt(cap, name), buttons=buttons)
            cap.msg_id = msg.id
        except Exception:                                  # noqa: BLE001
            log.exception("captcha send")

    async def _on_captcha_button(self, event: Any) -> bool:
        """کلیک روی دکمه‌ی کپچا. True یعنی همین‌جا تمام شد."""
        data = (event.data or b"").decode(errors="ignore")
        if not data.startswith("cap:"):
            return False
        chat_id = getattr(event, "chat_id", 0) or 0
        result, cap = self.captcha.check(chat_id, event.sender_id, data)
        if result == "ok":
            await event.answer("✅ تأیید شد، خوش آمدی!")
            try:
                await event.delete()
            except Exception:                              # noqa: BLE001
                pass
            return True
        if result == "wrong":
            left = 3 - (cap.attempts if cap else 0)
            await event.answer(f"❌ اشتباه است — {max(0, left)} فرصت مانده.", alert=True)
            return True
        if result == "expired":
            await event.answer("⌛ زمان تمام شد.", alert=True)
            await self._captcha_kick(chat_id, event.sender_id, cap)
            return True
        await event.answer("این کپچا مال تو نیست یا منقضی شده.", alert=True)
        return True

    async def _captcha_loop(self) -> None:
        while self.running:
            try:
                for cap in self.captcha.expired_now():
                    await self._captcha_kick(cap.chat_id, cap.user_id, cap,
                                             note="⌛ کپچا را حل نکرد.")
            except asyncio.CancelledError:
                return
            except Exception:                              # noqa: BLE001
                log.exception("captcha loop")
            await asyncio.sleep(15)

    async def _captcha_kick(self, chat_id: int, user_id: int, cap: Any,
                            note: str = "") -> None:
        try:
            await self.client.kick_participant(chat_id, user_id)
        except Exception:                                  # noqa: BLE001
            log.info("captcha kick failed for %s", user_id)
        try:
            if cap is not None and getattr(cap, "msg_id", 0):
                await self.client.delete_messages(chat_id, cap.msg_id)
            await self.client.send_message(
                chat_id, f"🚪 {user_id} اخراج شد — {note or 'کپچا حل نشد.'}")
        except Exception:                                  # noqa: BLE001
            pass

    async def _is_admin_user(self, chat_id: int, user_id: int) -> bool:
        try:
            res = await self.client.get_permissions(chat_id, user_id)
            return bool(getattr(res, "is_admin", False))
        except Exception:                                  # noqa: BLE001
            return False


    # ═══════════════════════════════════════════════════════════════════════
    #  A17 — گزارش «چه کسی دارد تایپ می‌کند»
    # ═══════════════════════════════════════════════════════════════════════
    async def _maybe_typing_watch(self, update: Any) -> None:
        kind = type(update).__name__
        if kind not in ("UpdateUserTyping", "UpdateChatUserTyping"):
            return
        chat_id = getattr(update, "chat_id", None) or getattr(
            getattr(update, "peer", None), "user_id", 0)
        user_id = getattr(update, "user_id", None) or getattr(
            getattr(update, "from_id", None), "user_id", 0)
        if not chat_id or not user_id or user_id == self.uid:
            return
        try:
            cfg = await self._group_cfg(chat_id)
        except Exception:                                  # noqa: BLE001
            return
        if not cfg.get("typing_watch"):
            return
        now = time.time()
        key = (chat_id, user_id)
        if now - self._typing_seen.get(key, 0.0) < 12:      # ضدهرز
            return
        self._typing_seen[key] = now
        try:
            ent = await self.client.get_entity(user_id)
            name = getattr(ent, "first_name", "") or str(user_id)
        except Exception:                                  # noqa: BLE001
            name = str(user_id)
        try:
            msg = await self.client.send_message(chat_id, f"👀 {name} دارد تایپ می‌کند…")
            asyncio.create_task(self._del_later(msg, 6.0))
        except Exception:                                  # noqa: BLE001
            pass

    # ── چرخش خودکار پروفایل ─────────────────────────────────────────────────
    async def _rotate_loop(self) -> None:
        while self.running:
            try:
                if any(self.settings.get(k) for k in
                       ("profile.bio", "profile.name", "profile.clock")):
                    await profile.rotate_once(self.client, self.settings, self.uid,
                                              self.rot_state)
            except asyncio.CancelledError:
                return
            except Exception:                                  # noqa: BLE001
                log.exception("rotate loop")
            await asyncio.sleep(60)

    # ── کمکی برای ربات: لیست چت‌ها برای انتخاب با دکمه ──────────────────────
    async def recent_chats(self, limit: int = 15) -> list[dict[str, Any]]:
        out = []
        try:
            async for d in self.client.iter_dialogs(limit=limit):
                if d.is_user and d.entity and getattr(d.entity, "bot", False):
                    continue
                out.append({"id": d.id, "name": d.name or str(d.id),
                            "is_group": d.is_group, "is_user": d.is_user})
        except Exception:                                          # noqa: BLE001
            log.exception("recent chats")
        return out

```


## `scripts/check_buttons.py`  (4393 بایت)

```python
# -*- coding: utf-8 -*-
"""بررسی ایستا: هر دکمه‌ای که ساخته می‌شود، هندلر دارد یا نه؟

اجرا:  python scripts/check_buttons.py
خروجی صفر «بدون هندلر» یعنی هیچ دکمه‌ای بی‌اثر نیست.
"""
from __future__ import annotations

import ast
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TARGETS = ["bot/keyboards.py", "bot/app.py", "bot/mafia_ui.py"]
PREFIX = re.compile(r"^[a-z_]+:")

EMITTED: set[str] = set()
HANDLED_EXACT: set[str] = set()
HANDLED_PREFIX: set[str] = set()


def norm(data: str) -> str:
    """set:{key}:toggle → set:*:toggle  و  pick:tw:-100123 → pick:tw:*"""
    data = re.sub(r"\{[^}]*\}", "*", data)
    data = re.sub(r":-?\d+", ":*", data)
    return data


def walk_emitted(tree: ast.AST) -> None:
    for node in ast.walk(tree):
        if isinstance(node, ast.Tuple) and len(node.elts) == 2:
            label, data = node.elts
            if (isinstance(label, ast.Constant) and isinstance(label.value, str)
                    and isinstance(data, ast.Constant) and isinstance(data.value, str)
                    and PREFIX.match(data.value)):
                EMITTED.add(norm(data.value))
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            if PREFIX.match(node.value) and len(node.value) < 64 and " " not in node.value:
                # رشته‌های callback در فراخوانی هندلرها (مثل "cat:G") هم دکمه‌اند
                if (not node.value.startswith(("cap:", "mg:", "mafia:"))
                        and not node.value.endswith(":")):
                    EMITTED.add(norm(node.value))


def walk_handled(tree: ast.AST) -> None:
    # ۱) مقایسه‌ها: F.data == "x"  →  ast.Compare
    for node in ast.walk(tree):
        if isinstance(node, ast.Compare):
            left = node.left
            if getattr(left, "attr", None) != "data":
                continue
            for op, right in zip(node.ops, node.comparators):
                if isinstance(op, (ast.Eq, ast.In)) and isinstance(right, ast.Constant):
                    HANDLED_EXACT.add(str(right.value))
                elif isinstance(right, ast.Set):
                    for elt in right.elts:
                        if isinstance(elt, ast.Constant):
                            HANDLED_EXACT.add(str(elt.value))
    # ۲) فراخوانی‌ها: startswith / in_ / regex
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        name = getattr(func, "attr", None) or getattr(func, "id", None)
        if name not in ("__eq__", "startswith", "in_", "regex"):
            continue
        target = func.value if isinstance(func, ast.Attribute) else None
        if target is None or getattr(target, "attr", None) != "data":
            continue
        for arg in node.args:
            for c in ([arg] if not isinstance(arg, ast.Tuple) else arg.elts):
                if isinstance(c, ast.Constant) and isinstance(c.value, str):
                    if name == "__eq__" or name == "in_":
                        HANDLED_EXACT.add(c.value)
                    else:                       # startswith / regex
                        HANDLED_PREFIX.add(c.value.rstrip("^$"))
        if isinstance(node.args[0] if node.args else None, ast.Set):
            for elt in node.args[0].elts:       # type: ignore[attr-defined]
                if isinstance(elt, ast.Constant):
                    HANDLED_EXACT.add(str(elt.value))


def covered(data: str) -> bool:
    return data in HANDLED_EXACT or any(data.startswith(p) for p in HANDLED_PREFIX)


def main() -> int:
    for rel in TARGETS:
        tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
        walk_emitted(tree)
        walk_handled(tree)
    missing = sorted(d for d in EMITTED if not covered(d))
    print(f"دکمه‌های تولیدشده: {len(EMITTED)} · هندلر دقیق: {len(HANDLED_EXACT)} · "
          f"پیشوندی: {len(HANDLED_PREFIX)}")
    if missing:
        print(f"❌ بدون هندلر ({len(missing)}):")
        for m in missing:
            print("   ", m)
        return 1
    print("✅ صفر دکمه‌ی بدون هندلر")
    return 0


if __name__ == "__main__":
    sys.exit(main())

```


## `scripts/fetch_font.sh`  (344 بایت)

```bash
#!/usr/bin/env bash
# دانلود فونت فارسی (اگر سیستم فونت فارسی ندارد)
set -e
mkdir -p assets/fonts
curl -sL -o assets/fonts/Vazirmatn-Regular.ttf \
  "https://github.com/rastikerdar/vazirmatn/raw/master/fonts/ttf/Vazirmatn-Regular.ttf"
echo "✅ فونت ذخیره شد: assets/fonts/Vazirmatn-Regular.ttf"

```


## `pytest.ini`  (47 بایت)

```text
[pytest]
asyncio_mode = auto
testpaths = tests

```


## `tests/__init__.py`  (0 بایت)

```python

```


## `tests/test_backup.py`  (5869 بایت)

```python
# -*- coding: utf-8 -*-
"""تست آرشیو/جستجوی معنایی، حذف پس‌زمینه و بخش گیفت‌ها."""
import io

import pytest
from PIL import Image, ImageDraw

from core import backup, gifts, media

# ── نرمال‌سازی و n-gram ────────────────────────────────────────────────────
def test_normalize_arabic_and_zwnj():
    assert backup.normalize("كيفي‌ت") == backup.normalize("کیفی ت") or "ک" in backup.normalize("كيفي‌ت")
    assert backup.normalize("  سلام   دنیا ") == "سلام دنیا"
    assert backup.normalize("آب") == "اب"


def test_ngrams_ignore_punct():
    g = backup.ngrams("سلام، دنیا!")
    assert "سلام" in g and "," not in "".join(g)


# ── جستجو ─────────────────────────────────────────────────────────────────
DOCS = ["قرارداد کاری فردا امضا می‌شود", "هوا امروز بارانی است",
        "مقاله‌ای درباره هوش مصنوعی و مدل زبانی"]


def test_search_ranks_relevant_first():
    res = backup.search("قرارداد", DOCS)
    assert res and res[0][1] == 0


def test_search_tolerates_typo():
    res = backup.search("قراداد", DOCS)
    assert res and res[0][1] == 0


def test_search_empty_query_or_docs():
    assert backup.search("", DOCS) == []
    assert backup.search("سلام", []) == []


def test_search_top_k():
    many = [f"پیام شماره {i} درباره فوتبال" for i in range(20)]
    assert len(backup.search("فوتبال", many, top_k=3)) <= 3


def test_cosine_identical_is_one():
    v = backup.tfidf_vectors(["سلام دنیا"])[0]
    assert backup.cosine(v, v) == pytest.approx(1.0)


# ── خروجی‌ها ──────────────────────────────────────────────────────────────
ROWS = [{"chat_id": 1, "msg_id": 2, "sender": "متین", "text": "سلام <دنیا>", "ts": 1},
        {"chat_id": 1, "msg_id": 3, "sender": "علی", "text": "خط\nدوم", "ts": 2}]


def test_export_json_roundtrip():
    import json
    data = json.loads(backup.export_json(ROWS))
    assert data["count"] == 2 and data["messages"][0]["sender"] == "متین"


def test_export_html_escapes_and_rtl():
    h = backup.export_html(ROWS)
    assert 'dir="rtl"' in h
    assert "&lt;دنیا&gt;" in h and "<دنیا>" not in h
    assert "<br>" in h                       # خط جدید حفظ می‌شود
    assert "متین" in h and "۲ پیام".replace("۲", "2") in h


def test_export_html_empty():
    assert "خالی" in backup.export_html([])


def test_stats():
    st = backup.stats(ROWS)
    assert st["messages"] == 2 and st["chats"] == 1
    assert st["top_senders"][0][0] in {"متین", "علی"}


# ── حذف پس‌زمینه ───────────────────────────────────────────────────────────
def _circle(color=(200, 30, 30), bg=(255, 255, 255), size=160) -> bytes:
    img = Image.new("RGB", (size, size), bg)
    ImageDraw.Draw(img).ellipse((size // 4, size // 4, size * 3 // 4, size * 3 // 4), fill=color)
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return buf.getvalue()


def test_remove_bg_clears_border_only():
    out = media.remove_bg(_circle())
    im = Image.open(io.BytesIO(out)).convert("RGBA")
    assert im.getpixel((0, 0))[3] == 0
    assert im.getpixel((im.width // 2, im.height // 2))[3] == 255


def test_remove_bg_ratio_and_size():
    out = media.remove_bg(_circle(size=900), size=200)
    im = Image.open(io.BytesIO(out))
    assert max(im.size) <= 200
    assert media.alpha_ratio(out) > 0.5


def test_remove_bg_keeps_colored_bg():
    out = media.remove_bg(_circle(color=(10, 10, 10), bg=(10, 10, 10)))
    assert media.alpha_ratio(out) > 0.99       # همه پس‌زمینه است


# ── گیفت / استارز ─────────────────────────────────────────────────────────
class BoomClient:
    async def __call__(self, *a, **k):
        raise RuntimeError("not available")


class StarsClient:
    def __init__(self, amount=4200):
        self.amount = amount

    async def __call__(self, request, *a, **k):
        class Bal:
            pass
        b = Bal()
        b.amount = self.amount
        return type("R", (), {"balance": b, "gifts": []})()


def test_format_balance_and_gifts():
    assert "4٬200" in gifts.format_balance(4200)
    assert "نگرفته" in gifts.format_gifts([])
    txt = gifts.format_gifts([{"title": "قلب", "stars": 50, "unique": True},
                              {"title": "خرس", "stars": None, "unique": False}])
    assert "قلب" in txt and "50⭐" in txt and "💎" in txt and "خرس" in txt


@pytest.mark.asyncio
async def test_stars_balance_ok():
    assert await gifts.stars_balance(StarsClient(777)) == 777


@pytest.mark.asyncio
async def test_stars_balance_unavailable():
    with pytest.raises(gifts.StarsUnavailable):
        await gifts.stars_balance(BoomClient())


@pytest.mark.asyncio
async def test_my_gifts_unavailable():
    with pytest.raises(gifts.StarsUnavailable):
        await gifts.my_gifts(BoomClient())


@pytest.mark.asyncio
async def test_upgrade_gift_false_on_error():
    assert await gifts.upgrade_gift(BoomClient(), 1) is False


def test_capabilities_keys():
    assert set(gifts.capabilities()) == {"stars", "gifts", "upgrade"}

```


## `tests/test_crypto.py`  (807 بایت)

```python
# -*- coding: utf-8 -*-
import pytest
from cryptography.exceptions import InvalidTag
from core.crypto import seal, unseal, to_b64, from_b64


def test_roundtrip():
    blob = seal("session-string-123", uid=42, secret="s3cret")
    assert unseal(blob, 42, "s3cret") == "session-string-123"


def test_wrong_user_fails():
    blob = seal("x", uid=1, secret="s")
    with pytest.raises(InvalidTag):
        unseal(blob, 2, "s")


def test_wrong_secret_fails():
    blob = seal("x", uid=1, secret="a")
    with pytest.raises(InvalidTag):
        unseal(blob, 1, "b")


def test_b64_roundtrip():
    blob = seal("hello", 7, "k")
    assert from_b64(to_b64(blob)) == blob


def test_ciphertext_differs_each_time():
    a = seal("same", 1, "k")
    b = seal("same", 1, "k")
    assert a != b  # nonce تصادفی

```


## `tests/test_dungeon.py`  (2716 بایت)

```python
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

```


## `tests/test_extras.py`  (3486 بایت)

```python
# -*- coding: utf-8 -*-
"""تست ابزارهای تکمیلی: ماشین‌حساب امن، QR، PDF، افکت‌ها، اسپویلر."""
import io

import pytest
from pypdf import PdfWriter

from core import extras


# ── ماشین‌حساب ─────────────────────────────────────────────────────────────
@pytest.mark.parametrize("expr,expected", [
    ("2+3", 5), ("10/4", 2.5), ("2^10", 1024), ("(2+3)*4", 20),
    ("10%3", 1), ("-5+2", -3), ("sqrt(16)", 4), ("round(3.7)", 4),
    ("۲+۳", 5),
])
def test_calc_valid(expr, expected):
    assert extras.calc(expr) == pytest.approx(expected)


@pytest.mark.parametrize("bad", [
    "__import__('os').system('ls')", "open('/etc/passwd')", "os.system('ls')",
    "1+", "", "9**9**9", "exec('x')",
])
def test_calc_rejects_unsafe(bad):
    with pytest.raises((ValueError, SyntaxError)):
        extras.calc(bad)


def test_fmt_num():
    assert extras.fmt_num(5.0) == "5"
    assert extras.fmt_num(2.5) == "2.5"


# ── افکت و ری‌اکشن ─────────────────────────────────────────────────────────
def test_effect_ids():
    assert extras.effect_id("🎉") == 5046509860389126442
    assert extras.effect_id("ناموجود") is None
    assert len(extras.EFFECTS) >= 15


def test_spoiler_wraps():
    out = extras.spoiler("راز")
    assert out.startswith("<tg-spoiler>") and out.endswith("</tg-spoiler>")


def test_reactions_list():
    assert "🔥" in extras.REACTIONS and len(extras.REACTIONS) >= 10


def test_capabilities_keys():
    caps = extras.capabilities()
    assert set(caps) >= {"effects", "reactions", "spoiler", "draft", "story", "qr",
                         "pdf", "ocr"}


# ── QR ─────────────────────────────────────────────────────────────────────
def test_qr_png_is_png():
    raw = extras.qr_png("https://t.me/matin")
    assert raw.startswith(b"\x89PNG") and len(raw) > 200


# ── PDF ────────────────────────────────────────────────────────────────────
def _blank_pdf(pages: int = 1) -> bytes:
    w = PdfWriter()
    for _ in range(pages):
        w.add_blank_page(width=100, height=100)
    buf = io.BytesIO()
    w.write(buf)
    return buf.getvalue()


def test_pdf_merge_and_info():
    a, b = _blank_pdf(2), _blank_pdf(1)
    merged = extras.pdf_merge([a, b])
    assert extras.pdf_info(merged)["pages"] == 3


def test_pdf_split():
    raw = _blank_pdf(3)
    one = extras.pdf_split(raw, 2)
    assert extras.pdf_info(one)["pages"] == 1


def test_pdf_split_out_of_range():
    with pytest.raises(IndexError):
        extras.pdf_split(_blank_pdf(1), 5)


# ── OCR ────────────────────────────────────────────────────────────────────
def test_ocr_reports_missing_engine():
    if extras.ocr_available():
        pytest.skip("tesseract نصب است")
    with pytest.raises(RuntimeError):
        extras.ocr(b"fake")

```


## `tests/test_games.py`  (6215 بایت)

```python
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

```


## `tests/test_gimmicks.py`  (5263 بایت)

```python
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

```


## `tests/test_grouptools.py`  (3710 بایت)

```python
# -*- coding: utf-8 -*-
"""تست منطق مدیریت گروه — تصمیم‌ها بدون تلگرام."""
from core.grouptools import (DEFAULTS, MsgMeta, RateTracker, check, cfg_with_defaults,
                             in_night, render_welcome, toggle_lock, warn_outcome)


def cfg(**kw):
    c = cfg_with_defaults(None)
    c.update(kw)
    return c


def test_defaults_ignore_unknown_keys():
    c = cfg_with_defaults({"antilink": True, "hack": "x"})
    assert c["antilink"] is True and "hack" not in c


def test_clean_message_allowed():
    acts = check(cfg(), MsgMeta(text="سلام", sender_id=5))
    assert [a.kind for a in acts] == ["allow"]


def test_admin_bypasses_everything():
    acts = check(cfg(antilink=True, locks=["media"]),
                 MsgMeta(text="http://x.com", has_link=True, kind="photo", is_admin=True))
    assert [a.kind for a in acts] == ["allow"]


def test_antilink_deletes_and_warns():
    acts = check(cfg(antilink=True), MsgMeta(text="ببین t.me/x", has_link=True))
    kinds = [a.kind for a in acts]
    assert "delete" in kinds and "warn" in kinds


def test_lock_media_deletes_photo():
    acts = check(cfg(locks=["media"]), MsgMeta(kind="photo"))
    assert acts[0].kind == "delete" and acts[0].reason == "lock:photo"


def test_lock_specific_kind_only():
    acts = check(cfg(locks=["sticker"]), MsgMeta(kind="photo"))
    assert acts[0].kind == "allow"
    acts = check(cfg(locks=["sticker"]), MsgMeta(kind="sticker"))
    assert acts[0].kind == "delete"


def test_antiforward():
    acts = check(cfg(antiforward=True), MsgMeta(text="x", is_forward=True))
    assert any(a.kind == "delete" and a.reason == "antiforward" for a in acts)


def test_antibot_kicks():
    acts = check(cfg(antibot=True), MsgMeta(is_bot=True))
    assert [a.kind for a in acts] == ["delete", "kick"]


def test_antiflood_window():
    rt = RateTracker()
    c = cfg(antiflood=3, flood_window=10)
    for i in range(3):
        rt.hit(1, 42, now=100 + i)
    acts = check(c, MsgMeta(text="x", sender_id=42), rate=rt, chat_id=1, now=103)
    assert any(a.reason == "antiflood" for a in acts)
    # بعد از پنجره، دیگر جریمه ندارد
    acts2 = check(c, MsgMeta(text="x", sender_id=42), rate=rt, chat_id=1, now=200)
    assert not any(a.reason == "antiflood" for a in acts2)


def test_night_mode_windows():
    assert in_night(cfg(night_start=23, night_end=7), 23) is True
    assert in_night(cfg(night_start=23, night_end=7), 3) is True
    assert in_night(cfg(night_start=23, night_end=7), 12) is False
    assert in_night(cfg(night_start=1, night_end=6), 2) is True
    assert in_night(cfg(), 3) is False


def test_welcome_placeholders():
    meta = MsgMeta(sender_id=77, sender_name="علی", sender_username="ali")
    out = render_welcome("سلام {name} ({username}) در {chat}", meta, "گروه تست")
    assert "علی" in out and "ali" in out and "گروه تست" in out


def test_warn_outcome():
    c = cfg(warn_limit=3, warn_action="ban")
    assert warn_outcome(c, 1) is None
    a = warn_outcome(c, 3)
    assert a and a.kind == "ban"


def test_toggle_lock():
    c = cfg()
    c = toggle_lock(c, "link")
    assert "link" in c["locks"]
    c = toggle_lock(c, "link")
    assert "link" not in c["locks"]
    try:
        toggle_lock(c, "nope")
        assert False, "باید KeyError بدهد"
    except KeyError:
        pass


def test_log_chat_action_appended():
    acts = check(cfg(log_chat=-100999), MsgMeta(text="سلام"))
    assert any(a.kind == "log" for a in acts)


def test_service_message_ignored():
    acts = check(cfg(antilink=True), MsgMeta(is_service=True))
    assert [a.kind for a in acts] == ["allow"]

```


## `tests/test_integration.py`  (8816 بایت)

```python
# -*- coding: utf-8 -*-
"""تست یکپارچه: کیبوردها، متن دسته‌ها، رسانه، دیتابیس — بدون توکن تلگرام."""
import io

import pytest
from PIL import Image

from bot import keyboards as K
from bot.app import cat_text
from core import games, media
from core import settings as S
from core.db import db, init_db


# ── UI ──────────────────────────────────────────────────────────────────────
def test_all_categories_render():
    for code in "ABCDEFGHIJKL":
        text, kb = cat_text(code)
        assert text and len(text) > 10, code
        assert kb is None or kb.inline_keyboard, code


def test_all_keyboards_build():
    assert K.home(True).inline_keyboard
    assert K.home(False).inline_keyboard
    assert K.no_account().inline_keyboard
    assert K.fake_menu().inline_keyboard
    assert K.games_menu().inline_keyboard
    assert K.settings_menu().inline_keyboard
    for grp in K.GROUP_TITLES:
        assert K.settings_menu(grp).inline_keyboard
    assert K.chat_picker([{"id": 1, "name": "علی", "is_group": False, "is_user": True}],
                         "fake:typing").inline_keyboard


def test_every_fake_action_has_button():
    actions = {a for _l, a, _d in K.ACTIONS}
    assert {"typing", "voice", "video", "round", "photo", "document", "sticker",
            "location", "contact", "game", "speaking", "import"} <= actions


def test_settings_has_button_for_every_field():
    kb = K.settings_menu("typing")
    datas = [b.callback_data for row in kb.inline_keyboard for b in row]
    assert any(d.startswith("set:typing.cps") for d in datas)


# ── رسانه ───────────────────────────────────────────────────────────────────
def _sample_png(w=300, h=200, color=(120, 90, 200)) -> bytes:
    img = Image.new("RGBA", (w, h), color + (255,))
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return buf.getvalue()


def test_font_supports_persian():
    assert media.font_ok() is True, "فونت فارسی پیدا نشد (assets/fonts)"


def test_to_sticker_produces_square_webp():
    out = media.to_sticker(_sample_png())
    img = Image.open(io.BytesIO(out))
    assert img.size == (512, 512)


def test_all_filters_work():
    for name in media.FILTERS:
        out = media.apply_filter(_sample_png(), name)
        size = Image.open(io.BytesIO(out)).size
        if name == "frame":          # قاب عمداً بزرگ‌تر می‌کند
            assert size[0] > 300 and size[1] > 200
        else:
            assert size == (300, 200), name


def test_text_on_image():
    out = media.text_on_image(_sample_png(), "سلام دنیا", top=True)
    assert Image.open(io.BytesIO(out)).size == (300, 200)


def test_clock_pfp():
    out = media.clock_pfp(_sample_png())
    img = Image.open(io.BytesIO(out))
    assert img.size == (640, 640)


def test_unknown_filter_raises():
    with pytest.raises(KeyError):
        media.apply_filter(_sample_png(), "nope")


# ── دیتابیس و تنظیمات ───────────────────────────────────────────────────────
@pytest.mark.asyncio
async def test_settings_clamp_and_toggle(tmp_path):
    await init_db(str(tmp_path / "t.db"))
    await S.set_value(900, "typing.cps", 999)
    assert (await S.load(900))["typing.cps"] == 40        # سقف
    await S.set_value(900, "typing.cps", 1)
    assert (await S.load(900))["typing.cps"] == 2         # کف
    before = (await S.load(900))["general.autosave"]
    await S.bump(900, "general.autosave")
    assert (await S.load(900))["general.autosave"] is not before
    await db.reset_settings(900)
    assert (await S.load(900))["typing.cps"] == S.defaults()["typing.cps"]
    await db.close()


@pytest.mark.asyncio
async def test_db_full_flow(tmp_path):
    await init_db(str(tmp_path / "t2.db"))
    await db.upsert_user(7, "u7")
    await db.save_msg(7, 100, 1, "ali", "قرارداد فردا")
    assert len(await db.search(7, "قرارداد")) == 1
    assert len(await db.search(7, "ناموجود")) == 0

    assert await db.toggle_blacklist(7, 100) is True
    assert await db.is_blacklisted(7, 100) is True
    assert await db.toggle_blacklist(7, 100) is False

    assert await db.add_warn(100, 5) == 1
    assert await db.add_warn(100, 5) == 2
    await db.reset_warn(100, 5)
    assert await db.add_warn(100, 5) == 1

    rid = await db.add_reminder(7, 100, "زنگ بزن", run_at=0)
    due = await db.due_reminders()
    assert any(r["id"] == rid for r in due)
    await db.mark_reminder_done(rid)
    assert not any(r["id"] == rid for r in await db.due_reminders())

    await db.record_score(7, "ttt", "win")
    await db.record_score(7, "ttt", "loss")
    row = (await db.my_scores(7))[0]
    assert row["wins"] == 1 and row["losses"] == 1
    await db.close()


# ── رندر بازی در همه حالت‌ها ────────────────────────────────────────────────
def test_render_all_games():
    for kind in games.GAMES:
        g = games.create(kind, f"test:{kind}", owner=1)
        text, rows = games.render(kind, g)
        assert "<b>" in text
        for row in rows:
            for label, payload in row:
                assert label and isinstance(payload, str)


def test_game_payloads_are_parseable():
    g = games.create("ttt", "test:ttt2", owner=1, vs_ai=True)
    _t, rows = games.render("ttt", g)
    cells = [p for row in rows for _l, p in row if p.startswith("ttt:") and p[4:].isdigit()]
    for c in cells:
        assert 0 <= int(c[4:]) <= 8


# ── رگرسیون: تجزیه callback های chat picker ────────────────────────────────
def test_parse_pick_handles_colons_in_action():
    from bot.app import parse_pick
    assert parse_pick("pick:fake:typing:-1001234567") == ("fake:typing", -1001234567)
    assert parse_pick("pick:slow:wbw:42") == ("slow:wbw", 42)
    assert parse_pick("pick:fake:speaking:7") == ("fake:speaking", 7)


# ── رگرسیون: هر کلید تنظیمات یا با دکمه تغییر می‌کند یا خطای تمیز می‌دهد ────
@pytest.mark.asyncio
async def test_every_setting_key_bump_or_clean_error(tmp_path):
    await init_db(str(tmp_path / "t3.db"))
    for key, spec in S.FIELDS.items():
        default = spec[0]
        if isinstance(default, str):
            with pytest.raises(ValueError):
                await S.bump(1, key)
        else:
            v1 = await S.bump(1, key)
            assert v1 is not None
    await db.close()


def test_settings_menu_only_emits_valid_callbacks():
    for grp in list(K.GROUP_TITLES) + [None]:
        kb = K.settings_menu(grp)
        for row in kb.inline_keyboard:
            for b in row:
                d = b.callback_data
                assert d in ("setg:none", "setg:reset", "home") or d.startswith(("set:", "setg:"))


# ── صفحات و منوهای جدید ────────────────────────────────────────────────────
def test_new_category_pages():
    for code in ("E", "G", "I", "J", "L"):
        text, kb = cat_text(code)
        assert text and kb is not None and kb.inline_keyboard, code


def test_new_keyboards_build():
    assert K.group_menu("گروه", {"antilink": True}, ["link"]).inline_keyboard
    assert K.effects_menu().inline_keyboard
    assert K.tools_menu().inline_keyboard
    assert K.privacy_menu().inline_keyboard
    assert K.profile_menu(True).inline_keyboard
    assert K.profile_menu(False).inline_keyboard


def test_games_menu_has_dungeon():
    datas = [b.callback_data for row in K.games_menu().inline_keyboard for b in row]
    assert "game:dungeon" in datas


def test_group_locks_all_listed():
    datas = [b.callback_data for row in K.group_menu().inline_keyboard for b in row]
    for name, _label in K.GROUP_LOCKS:
        assert f"glock:{name}" in datas


def test_effects_all_listed():
    datas = [b.callback_data for row in K.effects_menu().inline_keyboard for b in row]
    for e in K.EFFECT_EMOJIS:
        assert f"eff:{e}" in datas


def test_tools_listed():
    datas = [b.callback_data for row in K.tools_menu().inline_keyboard for b in row]
    for t in ("tool:calc", "tool:qr", "tool:pdf", "tool:ocr", "tool:ask"):
        assert t in datas

```


## `tests/test_mafia.py`  (6924 بایت)

```python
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

```


## `tests/test_mafia_ui.py`  (12559 بایت)

```python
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

```


## `tests/test_moderation.py`  (5392 بایت)

```python
# -*- coding: utf-8 -*-
"""تست کپچای ورودی و بن فدرالی."""
import random

import pytest

from core import moderation as M
from core.db import db, init_db

NOW = 1_700_000_000.0


# ── کپچا: ساخت ─────────────────────────────────────────────────────────────
@pytest.mark.parametrize("kind", M.KINDS)
def test_new_captcha_each_kind(kind):
    mgr = M.CaptchaManager()
    cap = mgr.new(-100, 7, kind=kind, now=NOW, rng=random.Random(1))
    assert cap.kind == kind
    assert cap.ttl == 90
    assert cap.answer
    assert 1 <= len(cap.options) <= 3
    assert all(p.startswith("cap:") for _t, p in cap.options)
    assert any(p == f"cap:{cap.answer}" for _t, p in cap.options)


def test_random_kind_is_one_of_three():
    mgr = M.CaptchaManager()
    kinds = {mgr.new(-100, i, now=NOW, rng=random.Random(i)).kind for i in range(20)}
    assert kinds <= set(M.KINDS) and len(kinds) >= 2


def test_math_captcha_answer_is_sum():
    mgr = M.CaptchaManager()
    cap = mgr.new(-100, 9, kind="math", now=NOW, rng=random.Random(3))
    values = [p.replace("cap:", "") for _t, p in cap.options]
    # گزینه‌ها یکتا هستند و پاسخ درست بین آن‌هاست
    assert len(values) == len(set(values)) == 3
    assert cap.answer in values
    assert cap.answer.isdigit()


def test_prompt_mentions_ttl_and_question():
    mgr = M.CaptchaManager()
    cap = mgr.new(-100, 7, kind="math", now=NOW)
    p = mgr.prompt(cap, "علی")
    assert "علی" in p and "90" in p and "اخراج" in p
    assert mgr.question(cap) in p


# ── کپچا: بررسی ───────────────────────────────────────────────────────────
def test_check_ok_removes_pending():
    mgr = M.CaptchaManager()
    cap = mgr.new(-100, 7, kind="button", now=NOW)
    res, got = mgr.check(-100, 7, "cap:✅", now=NOW + 5)
    assert res == "ok" and got is cap
    assert not mgr.pending


def test_wrong_answer_then_ok():
    mgr = M.CaptchaManager()
    cap = mgr.new(-100, 7, kind="math", now=NOW)
    res, _ = mgr.check(-100, 7, "cap:باطل", now=NOW + 1)
    assert res == "wrong"
    assert mgr.pending[(-100, 7)].attempts == 1
    res2, _ = mgr.check(-100, 7, f"cap:{cap.answer}", now=NOW + 2)
    assert res2 == "ok"


def test_three_strikes_evicts():
    mgr = M.CaptchaManager()
    mgr.new(-100, 7, kind="math", now=NOW)
    res = [mgr.check(-100, 7, "cap:x", now=NOW + i)[0] for i in range(3)]
    assert res == ["wrong", "wrong", "expired"]
    assert not mgr.pending


def test_expired_captcha():
    mgr = M.CaptchaManager()
    mgr.new(-100, 7, kind="button", ttl=30, now=NOW)
    res, _ = mgr.check(-100, 7, "cap:✅", now=NOW + 31)
    assert res == "expired"
    assert not mgr.pending


def test_check_unknown_user():
    mgr = M.CaptchaManager()
    assert mgr.check(-100, 404, "cap:✅", now=NOW)[0] == "not_found"


def test_expired_now_sweeps_multiple():
    mgr = M.CaptchaManager()
    mgr.new(-100, 1, kind="button", ttl=10, now=NOW)
    mgr.new(-100, 2, kind="button", ttl=10, now=NOW)
    mgr.new(-100, 3, kind="button", ttl=300, now=NOW)
    dead = mgr.expired_now(now=NOW + 60)
    assert {c.user_id for c in dead} == {1, 2}
    assert set(mgr.pending) == {(-100, 3)}


def test_payload_prefix_optional():
    mgr = M.CaptchaManager()
    mgr.new(-100, 7, kind="button", now=NOW)
    assert mgr.check(-100, 7, "✅", now=NOW)[0] == "ok"


# ── بن فدرالی ──────────────────────────────────────────────────────────────
@pytest.mark.asyncio
async def test_fed_ban_check_unban(tmp_path):
    await init_db(str(tmp_path / "f1.db"))
    uid = 42
    assert await M.fed_check(uid, 500) is False
    await M.fed_ban(uid, 500, "اسپم")
    assert await M.fed_check(uid, 500) is True
    rows = await M.fed_list(uid)
    assert len(rows) == 1 and rows[0]["reason"] == "اسپم"
    await M.fed_unban(uid, 500)
    assert await M.fed_check(uid, 500) is False
    assert await M.fed_list(uid) == []
    await db.close()


@pytest.mark.asyncio
async def test_fed_ban_is_per_owner(tmp_path):
    await init_db(str(tmp_path / "f2.db"))
    await M.fed_ban(1, 900)
    assert await M.fed_check(1, 900) is True
    assert await M.fed_check(2, 900) is False
    await db.close()


@pytest.mark.asyncio
async def test_fed_ban_idempotent_and_limit(tmp_path):
    await init_db(str(tmp_path / "f3.db"))
    await M.fed_ban(1, 900, "الف")
    await M.fed_ban(1, 900, "ب")
    rows = await M.fed_list(1)
    assert len(rows) == 1 and rows[0]["reason"] == "ب"
    for i in range(5):
        await M.fed_ban(1, 1000 + i)
    assert len(await M.fed_list(1, limit=3)) == 3
    assert len(await M.fed_list(1)) == 6
    await db.close()


@pytest.mark.asyncio
async def test_fed_summary_render(tmp_path):
    await init_db(str(tmp_path / "f4.db"))
    assert "خالی" in M.fed_summary([])
    await M.fed_ban(1, 900, "تبلیغ")
    text = M.fed_summary(await M.fed_list(1))
    assert "بن فدرالی" in text and "900" in text and "تبلیغ" in text
    await db.close()

```


## `tests/test_new_features.py`  (11861 بایت)

```python
# -*- coding: utf-8 -*-
"""تست قابلیت‌های تکمیل‌شده: انیمیشن ایموجی، گزارش تایپ، میم‌ساز، کوتاه‌کننده لینک.

هیچ درخواست شبکه‌ای واقعی زده نمی‌شود (به‌جز مسیرهایی که با monkeypatch بسته شده‌اند).
"""
import io
import json
from types import SimpleNamespace

import pytest
from PIL import Image

from core import extras, llm, media
from core.db import db, init_db
from userbot.worker import AccountWorker

# ── A16: انیمیشن ایموجی ────────────────────────────────────────────────────
def test_interaction_json_shape():
    payload = json.loads(extras.interaction_json("🎉", 3))
    assert payload["v"] == 1
    assert len(payload["a"]) == 3
    assert payload["a"][0] == {"t": 0, "i": "🎉"}
    assert [f["t"] for f in payload["a"]] == [0, 250, 500]


class BadClient:
    async def __call__(self, *a, **k):
        raise RuntimeError("nope")

    async def action(self, *a, **k):
        raise RuntimeError("nope")


class ActionClient:
    """کلاینتی که RPC را ندارد ولی اکشن را می‌پذیرد (لایه‌های تازه‌ی تلگرام)."""

    def __init__(self):
        self.actions = []

    async def __call__(self, req):
        raise RuntimeError("unsupported rpc")

    async def action(self, chat, action):
        self.actions.append((chat, action))
        return None


@pytest.mark.asyncio
async def test_emoji_interaction_falls_back_to_action():
    c = ActionClient()
    assert await extras.emoji_interaction(c, "chat", 5, "🔥", 2) is True
    chat, act = c.actions[0]
    assert chat == "chat" and act.msg_id == 5 and act.emoticon == "🔥"
    assert json.loads(act.interaction.data)["a"][1]["t"] == 250


@pytest.mark.asyncio
async def test_emoji_interaction_false_when_nothing_works():
    assert await extras.emoji_interaction(BadClient(), "chat", 5) is False


# ── A17: گزارش تایپ ────────────────────────────────────────────────────────
class TypingClient:
    def __init__(self):
        self.sent = []

    async def send_message(self, chat, text, **kw):
        self.sent.append((chat, text))
        return SimpleNamespace(id=1)          # بدون delete → نباید خطا بدهد

    async def get_entity(self, uid):
        return SimpleNamespace(first_name="سارا")

    async def get_permissions(self, chat, user):
        return SimpleNamespace(is_admin=False)

    async def edit_permissions(self, *a, **k):
        pass

    async def kick_participant(self, *a, **k):
        pass

    async def __call__(self, req):
        return True


def typing_worker() -> AccountWorker:
    w = AccountWorker(uid=1, session_str="x")
    w.client = TypingClient()
    w.settings = {"general.autosave": False}
    return w


def UpdateUserTyping(chat_id=555, user_id=9):     # noqa: N802 — نام باید عیناً همین باشد
    return type("UpdateUserTyping", (), {"chat_id": chat_id, "user_id": user_id})()


@pytest.mark.asyncio
async def test_typing_watch_off_by_default(tmp_path):
    await init_db(str(tmp_path / "t1.db"))
    w = typing_worker()
    await w._maybe_typing_watch(UpdateUserTyping())
    assert w.client.sent == []
    await db.close()


@pytest.mark.asyncio
async def test_typing_watch_reports_and_dedupes(tmp_path):
    await init_db(str(tmp_path / "t2.db"))
    await db.set_group_cfg(1, 555, "typing_watch", True)
    w = typing_worker()
    w.group_cache.clear()
    await w._maybe_typing_watch(UpdateUserTyping())
    assert len(w.client.sent) == 1
    assert "سارا" in w.client.sent[0][1] and "تایپ" in w.client.sent[0][1]
    await w._maybe_typing_watch(UpdateUserTyping())      # ظرف ۱۲ ثانیه تکرار نشود
    assert len(w.client.sent) == 1
    await db.close()


@pytest.mark.asyncio
async def test_typing_watch_ignores_other_updates(tmp_path):
    await init_db(str(tmp_path / "t3.db"))
    await db.set_group_cfg(1, 555, "typing_watch", True)
    w = typing_worker()
    w.group_cache.clear()
    await w._maybe_typing_watch(type("UpdateReadHistoryInbox", (), {"chat_id": 555})())
    assert w.client.sent == []
    await db.close()


# ── F8: میم‌ساز ────────────────────────────────────────────────────────────
def _src(color=(20, 60, 140), size=320) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (size, size), color).save(buf, "PNG")
    return buf.getvalue()


def test_meme_returns_png_with_text():
    raw = _src()
    out = media.meme(raw, "وقتی می‌فهمی", "فردا امتحانه")
    img = Image.open(io.BytesIO(out))
    assert img.format == "PNG" and img.size == (320, 320)
    # متن سفید بالای عکس نوشته شده ⇒ پیکسل روشن در نوار بالا
    top = img.convert("L").crop((0, 0, 320, 60))
    assert max(top.tobytes()) > 200
    plain = Image.open(io.BytesIO(raw)).convert("L")
    assert max(plain.crop((0, 0, 320, 60)).tobytes()) < 200


def test_meme_only_top_text():
    out = media.meme(_src(), "فقط بالا")
    img = Image.open(io.BytesIO(out)).convert("L")
    assert max(img.crop((0, img.height - 60, img.width, img.height)).tobytes()) < 200


def test_meme_empty_texts_keeps_image():
    out = media.meme(_src(), "", "")
    assert Image.open(io.BytesIO(out)).size == (320, 320)


# ── متن فارسی: آینه نشود ───────────────────────────────────────────────────
def test_shape_is_not_double_reversed():
    """روی Pillow با raqm، get_display اضافه متن را آینه می‌کرد (باگ قبلی)."""
    shaped = media.shape("سلام")
    if media.HAS_RAQM:
        from arabic_reshaper import reshape
        from bidi.algorithm import get_display
        assert shaped == reshape("سلام")
        assert shaped != get_display(reshape("سلام"))
    else:
        assert shaped


# ── I8: کوتاه‌کننده و پیست ─────────────────────────────────────────────────
@pytest.mark.parametrize("bad", ["سلام", "ftp://x.y", "https://a b", ""])
def test_is_url_false(bad):
    assert extras.is_url(bad) is False


@pytest.mark.parametrize("good", ["https://example.com", "http://t.me/x"])
def test_is_url_true(good):
    assert extras.is_url(good) is True


def test_shorten_rejects_non_url():
    with pytest.raises(ValueError):
        extras.shorten("سلام")


def test_pastebin_rejects_empty():
    with pytest.raises(ValueError):
        extras.pastebin("   ")


def test_shorten_and_paste_parse_service(monkeypatch):
    calls = {}

    def fake_http(url, data=None, timeout=12.0):
        calls[url.split("?")[0]] = (url, data)
        return "https://paste.rs/abc" if data else "https://is.gd/xyz"

    monkeypatch.setattr(extras, "_http", fake_http)
    assert extras.shorten("https://example.com") == "https://is.gd/xyz"
    assert extras.pastebin("متن") == "https://paste.rs/abc"
    assert any(u.startswith("https://is.gd/create.php") for u, _ in calls.values())


def test_shorten_raises_when_service_garbage(monkeypatch):
    monkeypatch.setattr(extras, "_http", lambda *a, **k: "Error: nope")
    with pytest.raises(RuntimeError):
        extras.shorten("https://example.com")


# ── E9: پوستر پروفایل ─────────────────────────────────────────────────────
def test_poster_sizes_and_content():
    out = media.poster_pfp("۱۲", "روز تا کنکور", "اقیانوس", size=400)
    img = Image.open(io.BytesIO(out)).convert("RGB")
    assert img.size == (400, 400)
    assert media.alpha_ratio(out) == 0.0            # پوستر شفاف نیست
    # رنگ پس‌زمینه باید آبی‌تم باشد
    r, g, b = img.getpixel((5, 5))
    assert b > r


def test_poster_long_text_and_unknown_color():
    out = media.poster_pfp("یک متن نسبتاً بلند برای تست شکستن خط",
                          "زیرنویس", (10, 10, 10), size=300)
    assert Image.open(io.BytesIO(out)).size == (300, 300)


def test_poster_empty_texts_still_image():
    out = media.poster_pfp("", "", "زغال", size=200)
    assert Image.open(io.BytesIO(out)).size == (200, 200)


def test_poster_colors_registry():
    assert set(media.POSTER_COLORS) >= {"شب", "اقیانوس", "جنگل", "غروب"}


# ── J5: حذف کامل داده ─────────────────────────────────────────────────────
@pytest.mark.asyncio
async def test_purge_user_clears_everything(tmp_path):
    from core.db import db as _db, init_db as _init
    await _init(str(tmp_path / "purge.db"))
    await _db.upsert_user(5, "ali")
    await _db.save_msg(5, 1, 1, "a", "قرارداد محرمانه")
    await _db.set_setting(5, "typing.cps", 9)
    await _db.record_score(5, "ttt", "win")
    await _db.fed_ban(5, 77, "اسپم")
    await _db.audit(5, "test")

    assert await _db.search(5, "قرارداد")
    counts = await _db.purge_user(5)
    assert counts["saved"] == 1 and counts["settings"] == 1 and counts["users"] == 1
    assert await _db.search(5, "قرارداد") == []
    assert await _db.get_settings(5) == {}
    assert await _db.my_scores(5) == []
    assert await _db.fed_list(5) == []
    await _db.close()


# ── C7: ترجمه‌ی بدون کلید ──────────────────────────────────────────────────
def test_translate_free_parses_gtx(monkeypatch):
    payload = json.dumps([[["hello world", "سلام دنیا", None, None]], None,
                          "fa"]).encode()

    class Resp:
        def read(self):
            return payload

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    import urllib.request
    monkeypatch.setattr(urllib.request, "urlopen", lambda *a, **k: Resp())
    assert llm.translate_sync_free("سلام دنیا", "en") == "hello world"


def test_translate_free_raises_on_empty(monkeypatch):
    payload = json.dumps([[[]]]).encode()

    class Resp:
        def read(self):
            return payload

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    import urllib.request
    monkeypatch.setattr(urllib.request, "urlopen", lambda *a, **k: Resp())
    with pytest.raises(llm.NotConfigured):
        llm.translate_sync_free("x", "en")


@pytest.mark.asyncio
async def test_translate_falls_back_to_free(monkeypatch):
    monkeypatch.setattr(llm, "translate_sync_free", lambda *a, **k: "translated")
    assert await llm.translate("متن", "en") == "translated"


@pytest.mark.asyncio
async def test_translate_reports_clear_error_when_offline(monkeypatch):
    def boom(*a, **k):
        raise OSError("no network")
    monkeypatch.setattr(llm, "translate_sync_free", boom)
    with pytest.raises(llm.NotConfigured):
        await llm.translate("متن", "en")


def test_available_flags():
    caps = llm.available()
    assert caps["translate"] is True            # مسیر بدون کلید
    assert "llm" in caps

```


## `tests/test_profile.py`  (5270 بایت)

```python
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

```


## `tests/test_texttools.py`  (4408 بایت)

```python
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

```


## `tests/test_worker.py`  (10248 بایت)

```python
# -*- coding: utf-8 -*-
"""تست ورکر اکانت: نگهبان گروه، کش ادمین، پیکربندی گروه (بدون تلگرام واقعی)."""
import time
from types import SimpleNamespace

import pytest

from core.db import db, init_db
from userbot.worker import AccountWorker


class FakePerms:
    def __init__(self, admin: bool = False):
        self.is_admin = admin
        self.is_creator = False


class FakeClient:
    def __init__(self, admin: bool = False):
        self.admin = admin
        self.perm_calls = 0
        self.actions: list[tuple] = []

    async def get_permissions(self, chat, user):
        self.perm_calls += 1
        return FakePerms(self.admin)

    async def __call__(self, req):
        return True

    async def edit_permissions(self, chat, user, **kw):
        self.actions.append(("mute", user, kw))

    async def kick_participant(self, chat, user):
        self.actions.append(("kick", user))

    async def send_message(self, chat, text, **kw):
        self.actions.append(("send", chat, text))
        return SimpleNamespace(id=1)


class FakeEvent:
    def __init__(self, text="", sender_id=5, is_group=True, admin=False, kind=None):
        self.chat_id = -100123
        self.is_group = is_group
        self.is_channel = False
        self.raw_text = text
        self.sender_id = sender_id
        self.deleted = False
        self.replies: list[str] = []
        self.photo = object() if kind == "photo" else None
        self.video = None
        self.voice = None
        self.sticker = object() if kind == "sticker" else None
        self.gif = None
        self.document = None
        self.sender = SimpleNamespace(username="ali", first_name="علی", bot=False)
        self.message = SimpleNamespace(fwd_from=None, action=None)
        self._admin = admin

    async def delete(self):
        self.deleted = True

    async def respond(self, text, **kw):
        self.replies.append(text)


def make_worker(admin=False) -> AccountWorker:
    w = AccountWorker(uid=1, session_str="x")
    w.client = FakeClient(admin=admin)
    w.settings = {"general.autosave": False, "general.blacklist_only": False}
    return w


@pytest.mark.asyncio
async def test_guard_silent_when_no_rule_enabled(tmp_path):
    await init_db(str(tmp_path / "w1.db"))
    w = make_worker()
    ev = FakeEvent(text="http://spam.com")
    await w._maybe_group_guard(ev)
    assert ev.deleted is False
    assert w.client.perm_calls == 0        # هیچ هزینه‌ی شبکه‌ای
    await db.close()


@pytest.mark.asyncio
async def test_antilink_deletes_and_warns(tmp_path):
    await init_db(str(tmp_path / "w2.db"))
    await db.set_group_cfg(1, -100123, "antilink", True)
    w = make_worker()
    ev = FakeEvent(text="ببین t.me/spam")
    await w._maybe_group_guard(ev)
    assert ev.deleted is True
    assert any("1/" in r for r in ev.replies)
    await db.close()


@pytest.mark.asyncio
async def test_lock_sticker_deletes(tmp_path):
    await init_db(str(tmp_path / "w3.db"))
    await db.set_group_cfg(1, -100123, "locks", ["sticker"])
    w = make_worker()
    ev = FakeEvent(kind="sticker")
    await w._maybe_group_guard(ev)
    assert ev.deleted is True
    await db.close()


@pytest.mark.asyncio
async def test_admin_is_exempt(tmp_path):
    await init_db(str(tmp_path / "w4.db"))
    await db.set_group_cfg(1, -100123, "antilink", True)
    w = make_worker(admin=True)
    ev = FakeEvent(text="t.me/x")
    await w._maybe_group_guard(ev)
    assert ev.deleted is False
    await db.close()


@pytest.mark.asyncio
async def test_admin_result_cached(tmp_path):
    await init_db(str(tmp_path / "w5.db"))
    await db.set_group_cfg(1, -100123, "antilink", True)
    w = make_worker()
    for _ in range(3):
        await w._maybe_group_guard(FakeEvent(text="t.me/x"))
    assert w.client.perm_calls == 1, "نتیجه‌ی ادمین باید کش شود"
    await db.close()


@pytest.mark.asyncio
async def test_warn_limit_triggers_mute(tmp_path):
    await init_db(str(tmp_path / "w6.db"))
    await db.set_group_cfg(1, -100123, "antilink", True)
    await db.set_group_cfg(1, -100123, "warn_limit", 1)
    await db.set_group_cfg(1, -100123, "warn_action", "mute")
    w = make_worker()
    ev = FakeEvent(text="t.me/x")
    await w._maybe_group_guard(ev)
    assert any(a[0] == "mute" for a in w.client.actions)
    await db.close()


@pytest.mark.asyncio
async def test_blacklisted_chat_ignored(tmp_path):
    await init_db(str(tmp_path / "w7.db"))
    await db.set_group_cfg(1, -100123, "antilink", True)
    await db.toggle_blacklist(1, -100123)
    w = make_worker()
    ev = FakeEvent(text="t.me/x")
    await w._maybe_group_guard(ev)
    assert ev.deleted is False
    await db.close()


@pytest.mark.asyncio
async def test_group_cfg_cached(tmp_path):
    await init_db(str(tmp_path / "w8.db"))
    w = make_worker()
    cfg1 = await w._group_cfg(-100999)
    await db.set_group_cfg(1, -100999, "antilink", True)
    cfg2 = await w._group_cfg(-100999)
    assert cfg1["antilink"] is False and cfg2["antilink"] is False   # از کش
    w.group_cache.clear()
    cfg3 = await w._group_cfg(-100999)
    assert cfg3["antilink"] is True
    await db.close()


@pytest.mark.asyncio
async def test_non_group_message_untouched(tmp_path):
    await init_db(str(tmp_path / "w9.db"))
    w = make_worker()
    ev = FakeEvent(text="t.me/x", is_group=False)
    await w._maybe_group_guard(ev)
    assert ev.deleted is False
    await db.close()


# ── کپچای ورودی ────────────────────────────────────────────────────────────
class JoinEvent:
    def __init__(self, user_id: int = 77, chat_id: int = -100123):
        self.chat_id = chat_id
        self.user_joined = True
        self._uid = user_id

    async def get_user(self):
        return SimpleNamespace(id=self._uid, first_name="نو", bot=False,
                               is_self=False, username="newbie")


class ButtonEvent:
    def __init__(self, data: bytes, sender_id: int = 77, chat_id: int = -100123):
        self.data = data
        self.sender_id = sender_id
        self.chat_id = chat_id
        self.answers: list[str] = []
        self.deleted = False

    async def answer(self, text="", alert=False, **kw):
        self.answers.append(text)

    async def delete(self):
        self.deleted = True


def captcha_worker() -> AccountWorker:
    w = make_worker(admin=False)
    w.settings = {"general.autosave": False, "general.captcha_ttl": 60}
    return w


@pytest.mark.asyncio
async def test_captcha_off_by_default(tmp_path):
    await init_db(str(tmp_path / "c1.db"))
    w = captcha_worker()
    await w._maybe_captcha(JoinEvent())
    assert not w.captcha.pending
    await db.close()


@pytest.mark.asyncio
async def test_captcha_prompt_sent_when_enabled(tmp_path):
    await init_db(str(tmp_path / "c2.db"))
    await db.set_group_cfg(1, -100123, "captcha", True)
    w = captcha_worker()
    w.group_cache.clear()
    ev = JoinEvent()
    await w._maybe_captcha(ev)
    assert (-100123, 77) in w.captcha.pending
    sent = [a for a in w.client.actions if a[0] == "send"]
    assert sent and "خوش آمدی" in sent[-1][2]
    await db.close()


@pytest.mark.asyncio
async def test_captcha_correct_button_verifies(tmp_path):
    await init_db(str(tmp_path / "c3.db"))
    await db.set_group_cfg(1, -100123, "captcha", True)
    w = captcha_worker()
    w.group_cache.clear()
    await w._maybe_captcha(JoinEvent())
    cap = w.captcha.pending[(-100123, 77)]
    ev = ButtonEvent(f"cap:{cap.answer}".encode())
    assert await w._on_captcha_button(ev) is True
    assert "تأیید" in ev.answers[0]
    assert not w.captcha.pending
    await db.close()


@pytest.mark.asyncio
async def test_captcha_three_wrong_kicks(tmp_path):
    await init_db(str(tmp_path / "c4.db"))
    await db.set_group_cfg(1, -100123, "captcha", True)
    w = captcha_worker()
    w.group_cache.clear()
    await w._maybe_captcha(JoinEvent())
    for _ in range(2):
        ev = ButtonEvent(b"cap:zzz")
        await w._on_captcha_button(ev)
        assert "اشتباه" in ev.answers[0]
    third = ButtonEvent(b"cap:zzz")
    await w._on_captcha_button(third)
    assert any(a[0] == "kick" and a[1] == 77 for a in w.client.actions)
    assert not w.captcha.pending
    await db.close()


@pytest.mark.asyncio
async def test_captcha_non_captcha_button_ignored(tmp_path):
    w = captcha_worker()
    assert await w._on_captcha_button(ButtonEvent(b"m:main")) is False


@pytest.mark.asyncio
async def test_captcha_expired_sweep_kicks(tmp_path):
    await init_db(str(tmp_path / "c5.db"))
    await db.set_group_cfg(1, -100123, "captcha", True)
    w = captcha_worker()
    w.group_cache.clear()
    await w._maybe_captcha(JoinEvent())
    cap = w.captcha.pending[(-100123, 77)]
    cap.created -= 10_000
    dead = w.captcha.expired_now()
    assert len(dead) == 1
    await w._captcha_kick(dead[0].chat_id, dead[0].user_id, dead[0])
    assert any(a[0] == "kick" for a in w.client.actions)
    await db.close()


# ── فدرال: کش ──────────────────────────────────────────────────────────────
@pytest.mark.asyncio
async def test_fed_ban_cache_and_hit(tmp_path):
    await init_db(str(tmp_path / "f5.db"))
    await db.fed_ban(1, 500, "اسپم")
    w = captcha_worker()
    assert await w._is_fed_banned(500) is True
    calls = len(w._fed_cache)
    assert calls == 1
    assert await w._is_fed_banned(500) is True       # از کش
    assert await w._is_fed_banned(501) is False
    await db.close()


@pytest.mark.asyncio
async def test_fed_enforce_kicks_banned_sender(tmp_path):
    await init_db(str(tmp_path / "f6.db"))
    await db.fed_ban(1, 5, "تبلیغ")
    await db.set_group_cfg(1, -100123, "fed_enforce", True)
    w = captcha_worker()
    w.group_cache.clear()
    ev = FakeEvent(text="سلام")
    await w._maybe_group_guard(ev)
    assert any(a[0] == "kick" and a[1] == 5 for a in w.client.actions)
    await db.close()

```
