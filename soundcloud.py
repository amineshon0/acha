#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""🎧 سانکلود (SoundCloud) — دانلود آهنگ و «ست» با yt-dlp

ایده از پروژه‌های بازِ شناخته‌شده (scdlbot · lewinfox/scdl · sc-desktop):
  • موتورِ کار همان **yt-dlp** است (extractor داخلی `soundcloud`)؛ نیازی به
    client_id دستی یا API کلید نیست، خودش از صفحهٔ سایت می‌گیرد.
  • اولویت با **فایل اصلیِ آپلودکننده** است (اگر فعال کرده باشد)، وگرنه
    بهترین استریمِ کامل؛ **هیچ‌وقت پیش‌نمایشِ ۳۰ثانیه‌ای ذخیره نمی‌شود**
    (تلهٔ SoundCloud Go+).
  • برچسب‌ها (عنوان/خواننده/کاور) با FFmpegMetadata + EmbedThumbnail.
  • آهنگ‌های DRM/Go+ که بدون اکانت کامل نیستند، صادقانه رد می‌شوند (بدون دور زدن DRM).
  • اگر `SC_TOKEN` (کوکی oauth_token اکانت خودت) بدهی، کیفیت بالاتر و فایل اصلی
    آپلودکننده هم در دسترس می‌شود — مثل scdl/sc-desktop.
"""
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

VERSION = "sc-1.0"

MAX_BYTES = 48 * 1024 * 1024
LAST_WARN = ""            # "fallback" = به‌جای MP3، فایلِ اصلی فرستاده شد          # سقف ارسال فایل در تلگرام
PLAYLIST_MAX = 5                      # حداکثر آهنگ از هر ست/پلی‌لیست
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/125.0 Safari/537.36")
COOKIE_FILE = "/tmp/sc_cookies.txt"
TMP_DIR = Path("/tmp")

_SC_RE = re.compile(
    r"https?://(?:www\.|m\.|on\.)?soundcloud\.com/[A-Za-z0-9\-._~/]+(?:\?[^\s]*)?",
    re.I)


# ────────────────────────────────────────────────────── تشخیص لینک
def is_sc_url(text: str) -> bool:
    return bool(_SC_RE.search(text or ""))


def extract_url(text: str) -> str:
    m = _SC_RE.search(text or "")
    return m.group(0) if m else ""


def is_set_url(url: str) -> bool:
    return "/sets/" in (url or "")


def ytdlp_ready() -> bool:
    """نه فقط «نصب بودن»، بلکه «کارکردن»: کلاسِ اصلی باید موجود باشد."""
    try:
        import yt_dlp
        return callable(getattr(yt_dlp, "YoutubeDL", None))
    except Exception:
        return False


def ffmpeg_ready() -> bool:
    return bool(shutil.which("ffmpeg"))


# ────────────────────────────────────────────────────── اکانت (اختیاری)
def has_token() -> bool:
    return bool((os.environ.get("SC_TOKEN") or os.environ.get("SOUNDCLOUD_TOKEN") or "").strip())


def _cookiefile():
    """کوکیِ oauth_token را در فرمت Netscape برای yt-dlp می‌نویسد."""
    tok = (os.environ.get("SC_TOKEN") or os.environ.get("SOUNDCLOUD_TOKEN") or "").strip()
    if not tok:
        return None
    try:
        body = ("# Netscape HTTP Cookie File\n"
                ".soundcloud.com\tTRUE\t/\tTRUE\t2147483647\toauth_token\t" + tok + "\n")
        Path(COOKIE_FILE).write_text(body, encoding="utf-8")
        os.chmod(COOKIE_FILE, 0o600)
        return COOKIE_FILE
    except Exception:
        return None


# ────────────────────────────────────────────────────── گزینه‌ها
LAST_ERROR = {}          # آخرین خطای فنی (فقط برای /sctest)


def _remember(ex):
    """نوع و متنِ کوتاهِ آخرین خطا را نگه می‌دارد (کاربرِ عادی نمی‌بیند)."""
    try:
        LAST_ERROR.update({"type": type(ex).__name__, "text": str(ex)[:400],
                           "ts": time.time()})
    except Exception:
        pass


def _opts_min(download=False, outtmpl=None, playlist=False, playlist_max=PLAYLIST_MAX):
    """تنظیماتِ حداقلی (بدونِ hook/postprocessor) — برای تلاشِ دوم وقتی نسخهٔ
    yt-dlp روی سرور با گزینه‌های کاملِ ما سازگار نیست."""
    opts = {
        "quiet": True, "no_warnings": True, "noprogress": True,
        "nocheckcertificate": True, "socket_timeout": 25, "retries": 2,
        "noplaylist": not playlist, "ignoreerrors": False,
        "http_headers": {"User-Agent": UA},
    }
    ck = _cookiefile()
    if ck:
        opts["cookiefile"] = ck
    if playlist:
        opts["playlistend"] = int(playlist_max)
    if download:
        opts["outtmpl"] = outtmpl or str(TMP_DIR / "sc_%(id)s.%(ext)s")
        opts["format"] = "bestaudio/best"
    return opts


def _opts(download=False, outtmpl=None, progress=None, playlist=False,
          playlist_max=PLAYLIST_MAX, mode="mp3"):
    opts = {
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
        "nocheckcertificate": True,
        "socket_timeout": 25,
        "retries": 2,
        "noplaylist": not playlist,
        "ignoreerrors": False,          # خطای واقعی باید بالا بیاید، نه None
        "http_headers": {"User-Agent": UA},
    }
    ck = _cookiefile()
    if ck:
        opts["cookiefile"] = ck
    if playlist:
        opts["playlistend"] = int(playlist_max)
    if download:
        opts["outtmpl"] = outtmpl or str(TMP_DIR / "sc_%(id)s.%(ext)s")
        if mode == "mp3" and ffmpeg_ready():
            opts["format"] = "bestaudio/best"
            opts["writethumbnail"] = True
            opts["postprocessors"] = [
                {"key": "FFmpegExtractAudio", "preferredcodec": "mp3",
                 "preferredquality": "320"},
                {"key": "FFmpegMetadata"},
                {"key": "EmbedThumbnail"},
            ]
        else:
            # کیفیت اصلی: همان چیزی که سرویس می‌دهد (mp3/opus/m4a) — بدون تبدیل
            opts["format"] = "bestaudio[ext=mp3]/bestaudio/best"
        if progress is not None:
            def _hook(d):
                try:
                    if d.get("status") == "downloading":
                        progress["done"] = d.get("downloaded_bytes") or 0
                        progress["total"] = (d.get("total_bytes")
                                             or d.get("total_bytes_estimate") or 0)
                        progress["speed"] = d.get("speed") or 0
                        progress["stage"] = "در حال دانلود"
                    elif d.get("status") == "finished":
                        progress["stage"] = ("تبدیل به MP3" if mode == "mp3" else "پایان دانلود")
                except Exception:
                    pass
            opts["progress_hooks"] = [_hook]
    return opts


# ────────────────────────────────────────────────────── اطلاعات
def _first(info):
    """از پلی‌لیست/آهنگ، یک آهنگ نمونه برمی‌گرداند."""
    if not isinstance(info, dict):
        return {}
    if info.get("entries"):
        for e in info["entries"]:
            if isinstance(e, dict):
                return e
        return {}
    return info


def _classify_drm(info) -> bool:
    if not isinstance(info, dict):
        return False
    if info.get("_has_drm") or info.get("has_drm"):
        return True
    for f in info.get("formats") or []:
        if isinstance(f, dict) and f.get("has_drm"):
            return True
    return False


def _norm(url_or_info) -> dict:
    """اطلاعات خام yt-dlp → دیکشنریِ تمیزِ فارسی‌فهم."""
    title_info = url_or_info if isinstance(url_or_info, dict) else {}
    e = _first(title_info)
    is_pl = bool(title_info.get("entries"))
    out = {
        "title": (title_info.get("title") if is_pl else (e.get("title") or title_info.get("title"))) or "?",
        "artist": (title_info.get("uploader") or e.get("uploader")
                   or e.get("artist") or "?"),
        "duration": int(e.get("duration") or title_info.get("duration") or 0),
        "thumb": e.get("thumbnail") or title_info.get("thumbnail") or "",
        "url": e.get("webpage_url") or title_info.get("webpage_url") or "",
        "id": e.get("id") or title_info.get("id") or "",
        "is_set": is_pl,
        "count": len(title_info.get("entries") or []) if is_pl else 1,
        "drm": _classify_drm(e),
        "genre": e.get("genre") or "",
    }
    if out["is_set"]:
        out["title"] = title_info.get("title") or out["title"]
        out["artist"] = title_info.get("uploader") or out["artist"]
    return out


def fetch_info(url: str) -> dict:
    """فقط اطلاعات (بدون دانلود) — برای کارتِ پیش‌نمایش."""
    import yt_dlp
    pl = is_set_url(url)
    try:
        with yt_dlp.YoutubeDL(_opts(playlist=pl)) as y:
            info = y.extract_info(url, download=False)
    except AttributeError as ex:            # نسخهٔ yt-dlp با گزینه‌های ما سازگار نیست
        _remember(ex)
        with yt_dlp.YoutubeDL(_opts_min(playlist=pl)) as y:
            info = y.extract_info(url, download=False)
    except Exception as ex:
        _remember(ex)
        raise
    return _norm(info)


# ────────────────────────────────────────────────────── دانلود
def _collect_path(info) -> list:
    if not isinstance(info, dict):
        return []
    out = []
    def _one(d):
        if not isinstance(d, dict):
            return
        for rd in d.get("requested_downloads") or []:
            p = rd.get("filepath")
            if p and Path(p).exists():
                out.append(p)
        if not d.get("requested_downloads"):
            for p in (d.get("_filename"), d.get("filepath")):
                if p and Path(p).exists():
                    out.append(p)
    if info.get("entries"):
        for e in info["entries"]:
            _one(e)
    else:
        _one(info)
    return out


def download(url: str, mode: str = "mp3", progress=None, playlist_max: int = PLAYLIST_MAX):
    """دانلود آهنگ/ست. خروجی: ([(path, meta), …], skipped_count, warn)

    mode = "mp3"  → تبدیل به MP3 320k با برچسب و کاور
    mode = "orig" → همان فایل سرویس، بدون تبدیل
    """
    import yt_dlp
    if not ytdlp_ready():
        raise RuntimeError("yt-dlp نصب نیست (در requirements هست) — pip install yt-dlp")
    global LAST_WARN
    LAST_WARN = ""
    fell_back = False
    if str(mode).lower() not in ("mp3", "orig"):
        mode = "mp3"
    if mode == "mp3" and not ffmpeg_ready():
        mode, fell_back = "orig", True     # ffmpeg نیست ⇒ فایلِ اصلی، باز هم قابل استفاده
    LAST_WARN = "fallback" if fell_back else ""
    prog = progress if progress is not None else {}
    prog.setdefault("stage", "آماده‌سازی")
    prog.setdefault("done", 0)
    prog.setdefault("total", 0)
    prog.setdefault("speed", 0)
    pl = is_set_url(url)
    prefix = str(TMP_DIR / f"sc_{int(time.time())}_%(id)s.%(ext)s")
    opts = _opts(download=True, outtmpl=prefix, progress=prog, playlist=pl,
                 playlist_max=playlist_max, mode=mode)
    prog["stage"] = "گرفتن اطلاعات"
    try:
        with yt_dlp.YoutubeDL(opts) as y:
            info = y.extract_info(url, download=True)
    except AttributeError as ex:
        _remember(ex)
        prog["stage"] = "تلاشِ دوم (تنظیماتِ ساده)"
        with yt_dlp.YoutubeDL(_opts_min(download=True, outtmpl=prefix,
                                        playlist=pl, playlist_max=playlist_max)) as y:
            info = y.extract_info(url, download=True)
        fell_back = True                     # فایلِ اصلی، بدونِ تبدیل
    except Exception as ex:
        _remember(ex)
        raise
    paths = _collect_path(info)
    if not paths:
        raise RuntimeError(_err_from_info(info))

    metas, big, preview = [], 0, 0
    for p in paths:
        pp = Path(p)
        if not pp.exists():
            continue
        if pp.stat().st_size > MAX_BYTES:
            big += 1
            pp.unlink(missing_ok=True)
            continue
        metas.append({"path": str(pp), "title": _guess_title(pp), "size": pp.stat().st_size})
    if not metas:
        if big:
            raise RuntimeError("فایل از سقف تلگرام بزرگ‌تر است")
        raise RuntimeError("فایلی ساخته نشد")

    # هر فایل → متادیتای درست از خودِ info (ترتیب حفظ می‌شود)
    entries = []
    if isinstance(info, dict) and info.get("entries"):
        entries = [e for e in info["entries"] if isinstance(e, dict)]
    elif isinstance(info, dict):
        entries = [info]
    for i, m in enumerate(metas):
        e = entries[i] if i < len(entries) else {}
        m["title"] = (e.get("title") or m["title"])[:80]
        m["artist"] = (e.get("uploader") or e.get("artist") or "SoundCloud")[:60]
        m["duration"] = int(e.get("duration") or 0)
        # 🚫 تلهٔ پیش‌نمایش: آهنگِ بلند که ۳۰ثانیه‌ای ذخیره شده
        if m["duration"] >= 75:
            got = _audio_duration(m["path"])
            if got and got < 45:
                preview += 1
                Path(m["path"]).unlink(missing_ok=True)
                m["preview"] = True
    metas = [m for m in metas if not m.get("preview")]
    if not metas:
        raise RuntimeError("preview")
    prog["stage"] = "آماده"
    return metas, big, bool(preview > 0 or fell_back)


def _guess_title(p: Path) -> str:
    return Path(p).stem.replace("_", " ")[:80]


def _audio_duration(path) -> int:
    if not ffmpeg_ready():
        return 0
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", str(path)],
            capture_output=True, timeout=25).stdout.decode("utf-8", "ignore")
        return int(float(json.loads(out)["format"]["duration"]))
    except Exception:
        return 0


def _err_from_info(info) -> str:
    if isinstance(info, dict):
        if _classify_drm(info):
            return "drm"
        if info.get("_type") == "playlist" and not info.get("entries"):
            return "empty"
    return "nodl"


# ────────────────────────────────────────────────────── خطاها به فارسی
def classify_error(ex) -> str:
    """هر خطای yt-dlp/شبکه → یک جملهٔ فارسی که بگوید چه شد و چه کار کند."""
    s = str(ex or "").lower()
    if s == "preview" or "preview" in s:
        return ("🎧 این آهنگ فقط **پیش‌نمایش ۳۰ثانیه‌ای** دارد (SoundCloud Go+).\n"
                "پیش‌نمایش را برایت نمی‌فرستم. اگر اکانت Go+ داری، `SC_TOKEN` را در "
                "Secrets بگذار تا کامل دانلود شود.")
    if "drm" in s or "go+" in s or "go plus" in s:
        return ("🔒 این آهنگ DRM/Go+ است و بدون اکانت پولیِ SoundCloud کامل نمی‌شود.\n"
                "ما DRM را دور نمی‌زنیم؛ با `SC_TOKEN` (کوکی اکانت خودت) هم فقط اگر "
                "اکانت اجازه بدهد دانلود می‌شود.")
    if "404" in s or "not found" in s or "unavailable" in s:
        return "❓ آهنگ پیدا نشد (حذف شده یا لینک اشتباه است)."
    if "private" in s:
        return "🔒 این آهنگ خصوصی/محدود است — لینک عمومی بفرست."
    if "403" in s or "unauthorized" in s or "forbidden" in s:
        return ("🔒 ساندکلاد به سرورِ ما اجازهٔ دانلود نداد (۴۰۳).\n"
                "دو راه: ۱) چند دقیقه بعد دوباره امتحان کن. ۲) `SC_TOKEN` را از "
                "«🔑 کلیدها → 🎧 سانکلود» ست کن (کوکیِ `oauth_token` اکانتِ خودت).")
    if "geo" in s or "country" in s:
        return "🌍 برای کشورِ سرور ما محدود شده است (geo-block)."
    if "timed out" in s or "timeout" in s or "connection" in s or "network" in s:
        return "📡 شبکه به SoundCloud نرسید — یک بار دیگر امتحان کن."
    if "بزرگ‌تر" in str(ex):
        return ("📦 فایل از سقف تلگرام (۴۸ مگ) بزرگ‌تر است. «کیفیت اصلی» یا ستِ کوتاه‌تر "
                "را امتحان کن.")
    if str(ex).strip() in ("nodl", "empty") or "no video formats" in s:
        return ("🎧 هیچ فایلی برای دانلود پیدا نشد — آهنگ حذف شده، ست خالی است، یا "
                "لینک به یک پروفایل/مجموعهٔ خالی اشاره می‌کند.")
    if "yt-dlp" in str(ex):
        return "⚙️ موتور دانلود (yt-dlp) نصب نیست؛ به مدیر بگو requirements را نصب کند."
    if (("yt_dlp" in s or "yt-dlp" in s)
            and ("has no attribute" in s or "modulenotfound" in s or "not installed" in s)):
        return ("⚙️ موتور دانلود (yt-dlp) روی سرور کامل نصب نشده؛ به مدیر بگو "
                "`pip install -U yt-dlp` را بزند (یا کیتِ تازه را آپلود کند).\n"
                "🔍 تشخیصِ دقیق: `/sctest`")
    return ("😖 این آهنگ دانلود نشد و علتش برای ما قطعی نیست — یک بار دیگر امتحان کن.\n"
            "اگر باز هم نشد: «کیفیت اصلی» را بزن، یا لینکِ دیگری از همان آهنگ بفرست.\n"
            "🔍 تشخیصِ دقیق: `/sctest`")


# ────────────────────────────────────────────────────── ابزار نمایش
def fmt_size(n) -> str:
    n = float(n or 0)
    for u in ("B", "KB", "MB", "GB"):
        if n < 1024 or u == "GB":
            return f"{n:.1f}{u}"
        n /= 1024
    return "?"


def fmt_dur(sec) -> str:
    sec = int(sec or 0)
    h, r = divmod(sec, 3600)
    m, s = divmod(r, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def cleanup(paths) -> None:
    for p in paths or []:
        try:
            Path(p).unlink(missing_ok=True)
        except Exception:
            pass
