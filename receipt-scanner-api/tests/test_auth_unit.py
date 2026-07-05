"""Unit tests for the auth service — pure logic, no HTTP.

Pattern: Arrange → Act → Assert. Each test checks ONE behavior.
"""

import pytest
from fastapi import HTTPException

from app import auth


class TestPasswordHashing:
    def test_hash_is_not_plaintext(self):
        hashed = auth.hash_password("secret-password")
        assert hashed != "secret-password"
        assert hashed.startswith("$2")  # bcrypt marker

    def test_verify_correct_password(self):
        hashed = auth.hash_password("secret-password")
        assert auth.verify_password("secret-password", hashed) is True

    def test_verify_wrong_password(self):
        hashed = auth.hash_password("secret-password")
        assert auth.verify_password("wrong-password", hashed) is False

    def test_same_password_hashes_differently(self):
        # bcrypt salts every hash — identical inputs must not collide.
        assert auth.hash_password("abc12345") != auth.hash_password("abc12345")


class TestTokens:
    def test_round_trip(self):
        token = auth.create_token(user_id=42)
        assert auth.decode_token(token) == 42

    def test_garbage_token_rejected(self):
        with pytest.raises(HTTPException) as exc:
            auth.decode_token("not-a-real-token")
        assert exc.value.status_code == 401

    def test_tampered_token_rejected(self):
        token = auth.create_token(user_id=1)
        with pytest.raises(HTTPException):
            auth.decode_token(token[:-2] + "xx")

    def test_expired_token_rejected(self, monkeypatch):
        monkeypatch.setattr(auth, "JWT_EXPIRY_DAYS", -1)  # already expired
        token = auth.create_token(user_id=1)
        with pytest.raises(HTTPException) as exc:
            auth.decode_token(token)
        assert "expired" in exc.value.detail.lower()
