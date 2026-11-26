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
