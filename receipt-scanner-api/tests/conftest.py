"""Shared pytest fixtures.

IMPORTANT: environment seams are set BEFORE the app is imported, because
app.config reads env vars at import time. This is why the imports below
happen after os.environ is prepared.
"""

import io
import os
import shutil
from pathlib import Path

import pytest

# ── Test environment (must precede app imports) ─────────────────
TEST_DIR = Path(__file__).parent / ".tmp"
os.environ["RECEIPTS_DB"] = str(TEST_DIR / "test.db")
os.environ["UPLOADS_DIR"] = str(TEST_DIR / "uploads")
os.environ["FAKE_VISION"] = "1"          # never call the real Groq API in tests
os.environ["JWT_SECRET"] = "test-secret-not-for-production-use-only"

from fastapi.testclient import TestClient  # noqa: E402
from PIL import Image                       # noqa: E402

from app.main import app                    # noqa: E402
from app.db import _connect                 # noqa: E402


@pytest.fixture()
def client():
    """Fresh TestClient with an empty database for every test (isolation)."""
    TEST_DIR.mkdir(parents=True, exist_ok=True)
    conn = _connect()
    conn.execute("DELETE FROM expenses")
    conn.execute("DELETE FROM users")
    conn.commit()
    conn.close()
    shutil.rmtree(TEST_DIR / "uploads", ignore_errors=True)
    (TEST_DIR / "uploads").mkdir(parents=True, exist_ok=True)
    yield TestClient(app)


@pytest.fixture()
def auth_headers(client):
    """Register a default user and return their Authorization headers."""
    res = client.post(
        "/auth/register",
        json={"email": "tester@example.com", "password": "password123"},
    )
    assert res.status_code == 201
    return {"Authorization": f"Bearer {res.json()['token']}"}


def make_image_bytes() -> bytes:
    """A tiny valid PNG to upload as a 'receipt'."""
    img = Image.new("RGB", (60, 80), "white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


@pytest.fixture()
def receipt_file():
    return ("receipt.png", make_image_bytes(), "image/png")
