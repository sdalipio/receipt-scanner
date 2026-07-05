"""AI insights service — turns analytics aggregates into plain-English observations.

Separate from vision.py on purpose: one module per LLM concern
(vision.py = image extraction, insights.py = data analysis).
"""

import json

from groq import Groq

from app.config import GROQ_API_KEY
from app import analytics
from app.vision import MissingAPIKeyError

# Text model — cheaper/faster than the vision model, fine for analysis.
INSIGHTS_MODEL = "llama-3.1-8b-instant"

MIN_EXPENSES = 2  # below this, trends would be meaningless (and waste tokens)

_SYSTEM = """You are a personal-finance analyst. You receive aggregated spending data
extracted from scanned receipts. Write 3-5 short, concrete observations the user would
find useful: biggest category, spending trend across months, notable merchants, and any
outliers. Plain text bullets starting with "- ". No markdown headers, no LaTeX, no
invented numbers — only use figures present in the data. Keep each bullet to one sentence."""


def generate_insights(user_id: int) -> dict:
    """Return {'insights': [...], 'generated': bool} for one user's data."""
    snap = analytics.snapshot(user_id)

    if snap["overview"]["receipts"] < MIN_EXPENSES:
        return {
            "insights": [
                "Not enough data yet — scan a few more receipts to unlock AI insights."
            ],
            "generated": False,
        }

    if not GROQ_API_KEY:
        raise MissingAPIKeyError(
            "GROQ_API_KEY is not set. Add it to .env to enable AI insights."
        )

    client = Groq(api_key=GROQ_API_KEY)
    resp = client.chat.completions.create(
        model=INSIGHTS_MODEL,
        temperature=0.3,
        max_tokens=400,
        messages=[
            {"role": "system", "content": _SYSTEM},
            {"role": "user", "content": json.dumps(snap)},
        ],
    )
    text = resp.choices[0].message.content.strip()

    # Normalize to a clean list of bullet strings.
    bullets = [
        line.lstrip("-• ").strip()
        for line in text.splitlines()
        if line.strip() and line.lstrip().startswith(("-", "•"))
    ]
    if not bullets:  # model answered in prose — keep it as a single insight
        bullets = [text]

    return {"insights": bullets, "generated": True}
