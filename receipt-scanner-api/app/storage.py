"""File storage for original receipt images (local disk)."""

import uuid
from pathlib import Path

from app.config import UPLOADS_DIR

_uploads = Path(UPLOADS_DIR)
_uploads.mkdir(parents=True, exist_ok=True)


def save_receipt_image(jpeg_bytes: bytes) -> str:
    """Persist the compressed JPEG; return its relative path for the DB."""
    path = _uploads / f"{uuid.uuid4().hex}.jpg"
    path.write_bytes(jpeg_bytes)
    return str(path)


def resolve_image(image_path: str | None) -> Path | None:
    """Return an existing Path for a stored image, else None."""
    if not image_path:
        return None
    path = Path(image_path)
    return path if path.is_file() else None


def delete_image(image_path: str | None) -> None:
    path = resolve_image(image_path)
    if path:
        path.unlink(missing_ok=True)
