"""Configuration for the Receipt Scanner API."""

import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
VISION_MODEL = os.getenv("VISION_MODEL", "meta-llama/llama-4-scout-17b-16e-instruct")

# Categories the AI must choose from when classifying a receipt.
CATEGORIES = [
    "Groceries", "Dining", "Transport", "Utilities",
    "Shopping", "Health", "Entertainment", "Other",
]

# Frontend origin for CORS (Vite dev server).
FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")

# JWT settings. The default secret is for local dev only — auth.py warns if used.
JWT_SECRET = os.getenv("JWT_SECRET", "dev-only-insecure-secret")
JWT_EXPIRY_DAYS = int(os.getenv("JWT_EXPIRY_DAYS", "7"))

# Where original receipt images are stored.
UPLOADS_DIR = os.getenv("UPLOADS_DIR", "data/uploads")

# SQLite database location (tests point this at a throwaway file).
RECEIPTS_DB = os.getenv("RECEIPTS_DB", "data/receipts.db")

# Testability seam: when FAKE_VISION=1, extraction returns canned data instead
# of calling Groq — keeps tests fast, deterministic, and free of API usage.
FAKE_VISION = os.getenv("FAKE_VISION") == "1"


def has_api_key() -> bool:
    return bool(GROQ_API_KEY)
