"""Analytics service — per-user aggregation queries over stored expenses.

Kept separate from db.py (raw CRUD) so reporting logic has a single home
(separation of concerns): routes call this service, this service owns SQL.
"""

from app.db import _connect

# Prefer the receipt's own date; fall back to when it was scanned.
_MONTH_EXPR = "substr(COALESCE(NULLIF(date, ''), scanned_at), 1, 7)"


def monthly_trend(user_id: int) -> list[dict]:
    """Total spend per month (YYYY-MM), oldest first."""
    conn = _connect()
    rows = conn.execute(
        f"""
        SELECT {_MONTH_EXPR} AS month,
               COUNT(*)                AS count,
               COALESCE(SUM(total), 0) AS total
        FROM expenses
        WHERE user_id = ?
        GROUP BY month
        ORDER BY month
        """,
        (user_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def category_breakdown(user_id: int) -> list[dict]:
    conn = _connect()
    rows = conn.execute(
        """
        SELECT category, COUNT(*) AS count, COALESCE(SUM(total), 0) AS total
        FROM expenses WHERE user_id = ?
        GROUP BY category ORDER BY total DESC
        """,
        (user_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def top_merchants(user_id: int, limit: int = 5) -> list[dict]:
    conn = _connect()
    rows = conn.execute(
        """
        SELECT COALESCE(merchant, 'Unknown') AS merchant,
               COUNT(*) AS count,
               COALESCE(SUM(total), 0) AS total
        FROM expenses WHERE user_id = ?
        GROUP BY merchant ORDER BY total DESC LIMIT ?
        """,
        (user_id, limit),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def overview(user_id: int) -> dict:
    conn = _connect()
    row = conn.execute(
        """
        SELECT COUNT(*)                AS receipts,
               COALESCE(SUM(total), 0) AS total_spend,
               COALESCE(AVG(total), 0) AS avg_receipt
        FROM expenses WHERE user_id = ?
        """,
        (user_id,),
    ).fetchone()
    conn.close()
    return dict(row)


def snapshot(user_id: int) -> dict:
    """Compact bundle of all analytics — used by routes and the AI insights."""
    return {
        "overview": overview(user_id),
        "monthly_trend": monthly_trend(user_id),
        "categories": category_breakdown(user_id),
        "top_merchants": top_merchants(user_id),
    }
