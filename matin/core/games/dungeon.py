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
