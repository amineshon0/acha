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
