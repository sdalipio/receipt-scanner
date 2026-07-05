"""Authentication service — bcrypt password hashing + JWT tokens.

Single responsibility: everything credential/token related lives here.
Routes stay thin; protected endpoints depend on `get_current_user`.
"""

import re
import logging
import sqlite3
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.config import JWT_SECRET, JWT_EXPIRY_DAYS
from app.db import _connect

logger = logging.getLogger(__name__)

if JWT_SECRET == "dev-only-insecure-secret":
    logger.warning(
        "JWT_SECRET is the insecure default — set a long random value in .env "
        "before exposing this API anywhere."
    )

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MIN_PASSWORD_LENGTH = 8

_bearer = HTTPBearer(auto_error=False)


# ── Password hashing ─────────────────────────────────────────────

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode(), password_hash.encode())
    except ValueError:
        return False


# ── Tokens ───────────────────────────────────────────────────────

def create_token(user_id: int) -> str:
    payload = {
        "sub": str(user_id),
        "exp": datetime.now(timezone.utc) + timedelta(days=JWT_EXPIRY_DAYS),
        "iat": datetime.now(timezone.utc),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")


def decode_token(token: str) -> int:
    """Return the user id, or raise HTTP 401 with a clear reason."""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        return int(payload["sub"])
    except jwt.ExpiredSignatureError:
        raise HTTPException(401, "Session expired — please log in again.")
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid authentication token.")


# ── User registry ────────────────────────────────────────────────

def register_user(email: str, password: str) -> dict:
    email = email.strip().lower()
    if not _EMAIL_RE.match(email):
        raise HTTPException(400, "Please enter a valid email address.")
    if len(password) < MIN_PASSWORD_LENGTH:
        raise HTTPException(400, f"Password must be at least {MIN_PASSWORD_LENGTH} characters.")

    conn = _connect()
    try:
        cur = conn.execute(
            "INSERT INTO users (email, password_hash, created_at) VALUES (?, ?, ?)",
            (email, hash_password(password), datetime.now(timezone.utc).isoformat()),
        )
        conn.commit()
        user_id = cur.lastrowid
    except sqlite3.IntegrityError:
        raise HTTPException(409, "An account with this email already exists.")
    finally:
        conn.close()

    return {"token": create_token(user_id), "email": email}


def login_user(email: str, password: str) -> dict:
    email = email.strip().lower()
    conn = _connect()
    row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    conn.close()

    # Same error for unknown email and wrong password (don't leak which).
    if row is None or not verify_password(password, row["password_hash"]):
        raise HTTPException(401, "Incorrect email or password.")

    return {"token": create_token(row["id"]), "email": email}


# ── FastAPI dependency ───────────────────────────────────────────

def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> dict:
    if credentials is None:
        raise HTTPException(401, "Authentication required.")
    user_id = decode_token(credentials.credentials)

    conn = _connect()
    row = conn.execute("SELECT id, email FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(401, "Account no longer exists.")
    return dict(row)
