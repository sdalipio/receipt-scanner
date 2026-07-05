"""SQLite storage for users and scanned expenses.

Owns schema creation + lightweight migrations and all CRUD. Aggregations live
in analytics.py; auth logic in auth.py.
"""

import json
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

from app.config import RECEIPTS_DB

DB_PATH = Path(RECEIPTS_DB)
DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def _migrate(conn: sqlite3.Connection) -> None:
    """Add columns introduced after the initial release (idempotent)."""
    cols = {r[1] for r in conn.execute("PRAGMA table_info(expenses)").fetchall()}
    if "user_id" not in cols:
        conn.execute("ALTER TABLE expenses ADD COLUMN user_id INTEGER")
    if "image_path" not in cols:
        conn.execute("ALTER TABLE expenses ADD COLUMN image_path TEXT")


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            scanned_at TEXT NOT NULL,
            merchant TEXT,
            date TEXT,
            currency TEXT,
            total REAL,
            category TEXT,
            items_json TEXT
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    _migrate(conn)
    conn.commit()
    return conn


def add_expense(data: dict, user_id: int, image_path: str | None = None) -> dict:
    conn = _connect()
    cur = conn.execute(
        """
        INSERT INTO expenses
            (scanned_at, merchant, date, currency, total, category, items_json,
             user_id, image_path)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            datetime.now(timezone.utc).isoformat(),
            data.get("merchant"),
            data.get("date"),
            data.get("currency"),
            data.get("total"),
            data.get("category"),
            json.dumps(data.get("items", [])),
            user_id,
            image_path,
        ),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return get_expense(new_id, user_id)


def _row_to_dict(row: sqlite3.Row) -> dict:
    d = dict(row)
    d["items"] = json.loads(d.pop("items_json") or "[]")
    d["has_image"] = bool(d.pop("image_path", None))
    d.pop("user_id", None)
    return d


def get_expense(expense_id: int, user_id: int) -> dict | None:
    conn = _connect()
    row = conn.execute(
        "SELECT * FROM expenses WHERE id = ? AND user_id = ?",
        (expense_id, user_id),
    ).fetchone()
    conn.close()
    return _row_to_dict(row) if row else None


def get_image_path(expense_id: int, user_id: int) -> str | None:
    conn = _connect()
    row = conn.execute(
        "SELECT image_path FROM expenses WHERE id = ? AND user_id = ?",
        (expense_id, user_id),
    ).fetchone()
    conn.close()
    return row["image_path"] if row else None


def list_expenses(user_id: int) -> list[dict]:
    conn = _connect()
    rows = conn.execute(
        "SELECT * FROM expenses WHERE user_id = ? ORDER BY scanned_at DESC",
        (user_id,),
    ).fetchall()
    conn.close()
    return [_row_to_dict(r) for r in rows]


def delete_expense(expense_id: int, user_id: int) -> str | None:
    """Delete the row; returns its image_path (for file cleanup) or None."""
    conn = _connect()
    row = conn.execute(
        "SELECT image_path FROM expenses WHERE id = ? AND user_id = ?",
        (expense_id, user_id),
    ).fetchone()
    if row is None:
        conn.close()
        return None
    conn.execute("DELETE FROM expenses WHERE id = ? AND user_id = ?", (expense_id, user_id))
    conn.commit()
    conn.close()
    return row["image_path"] or ""


def category_summary(user_id: int) -> list[dict]:
    conn = _connect()
    rows = conn.execute(
        """
        SELECT category, COUNT(*) AS count, COALESCE(SUM(total), 0) AS total
        FROM expenses
        WHERE user_id = ?
        GROUP BY category
        ORDER BY total DESC
        """,
        (user_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]
