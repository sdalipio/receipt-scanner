"""Groq vision: turn a receipt image into structured expense data."""

import io
import json
import base64

from PIL import Image
from groq import Groq

from app.config import GROQ_API_KEY, VISION_MODEL, CATEGORIES, FAKE_VISION

# Canned result used when FAKE_VISION=1 (tests / offline demos).
FAKE_RESULT = {
    "merchant": "Test Mart",
    "date": "2026-07-01",
    "currency": "PHP",
    "items": [
        {"name": "Notebook", "price": 120.0},
        {"name": "Pens (3pk)", "price": 80.0},
    ],
    "total": 200.0,
    "category": "Shopping",
}

MAX_DIM = 1600  # downscale large photos to stay under Groq's image size limit


class MissingAPIKeyError(RuntimeError):
    """Raised (with a friendly message) when GROQ_API_KEY is not configured."""


def _client() -> Groq:
    if not GROQ_API_KEY:
        raise MissingAPIKeyError(
            "GROQ_API_KEY is not set. Copy .env.example to .env and add your "
            "FREE key from https://console.groq.com/keys (no credit card needed)."
        )
    return Groq(api_key=GROQ_API_KEY)


def prepare_jpeg(raw: bytes) -> bytes:
    """Downscale + re-encode to JPEG.

    Produced once per upload and shared by the vision call AND disk storage,
    so the image is only processed a single time.
    """
    img = Image.open(io.BytesIO(raw))
    if img.mode != "RGB":
        img = img.convert("RGB")
    img.thumbnail((MAX_DIM, MAX_DIM))  # keeps aspect ratio, only shrinks
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=85)
    return buf.getvalue()


def _to_data_url(jpeg_bytes: bytes) -> str:
    return f"data:image/jpeg;base64,{base64.b64encode(jpeg_bytes).decode()}"


_PROMPT = f"""You are a receipt-scanning assistant. Read the receipt in the image and \
extract its details. Respond with ONLY a JSON object of this exact shape:

{{
  "merchant": string | null,        // store/business name
  "date": string | null,            // ISO format YYYY-MM-DD if visible, else null
  "currency": string | null,        // e.g. "PHP", "USD", "$"
  "items": [ {{ "name": string, "price": number | null }} ],
  "total": number | null,           // the final total paid
  "category": string                // ONE of: {", ".join(CATEGORIES)}
}}

Rules:
- Use numbers (not strings) for prices and total.
- If the image is not a receipt or is unreadable, return all fields null and category "Other".
- Pick the single best category from the allowed list. Do not invent new categories.
- Output JSON only. No markdown, no explanation."""


def extract_receipt(jpeg_bytes: bytes) -> dict:
    """Send a prepared JPEG to the Groq vision model, return structured data."""
    if FAKE_VISION:
        return dict(FAKE_RESULT, items=[dict(i) for i in FAKE_RESULT["items"]])

    client = _client()
    data_url = _to_data_url(jpeg_bytes)

    resp = client.chat.completions.create(
        model=VISION_MODEL,
        temperature=0.1,
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": _PROMPT},
                    {"type": "image_url", "image_url": {"url": data_url}},
                ],
            }
        ],
    )
    raw = resp.choices[0].message.content
    data = json.loads(raw)

    # Normalise / guard the output.
    data.setdefault("items", [])
    if data.get("category") not in CATEGORIES:
        data["category"] = "Other"
    return data
