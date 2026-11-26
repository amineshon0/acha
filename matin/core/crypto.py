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
