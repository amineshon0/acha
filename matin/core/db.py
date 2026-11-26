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
