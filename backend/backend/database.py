"""
Database connection + small persistence helpers.

PostgreSQL is accessed through psycopg2 with a RealDictCursor so every row
behaves like a plain dict. `get_db()` is a context manager that commits on
success and rolls back on any exception.

This file intentionally stays tiny. Heavy data logic should live next to the
feature that needs it, not here.
"""
import os
import psycopg2
import psycopg2.extras
from contextlib import contextmanager

# Register UUID adaptation so UUID columns round-trip cleanly.
psycopg2.extras.register_uuid()

DATABASE_URL = os.environ.get("DATABASE_URL")


@contextmanager
def get_db():
    """Yield a DB connection. Commits on success, rolls back on error."""
    conn = psycopg2.connect(DATABASE_URL)
    try:
        conn.cursor_factory = psycopg2.extras.RealDictCursor
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def save_job(
    user_id,
    feature: str,
    status: str = "completed",
    units: int = 0,
    input_tokens: int = 0,
    output_tokens: int = 0,
    cost_total: float = 0.0,
    processing_seconds: float = 0.0,
):
    """
    Persist a finished job for usage/cost analytics.

    Keep this generic: `feature` is a short string identifying the tool that ran,
    `units` is whatever you count per run (documents, articles, images, ...).
    Extend the columns in migrations/004_create_jobs.sql if you need more.
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO jobs (
                    user_id, feature, status, units,
                    input_tokens, output_tokens,
                    cost_total, processing_seconds, completed_at
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NOW())
                RETURNING id
                """,
                (
                    user_id, feature, status, units,
                    input_tokens, output_tokens,
                    cost_total, processing_seconds,
                ),
            )
            row = cur.fetchone()
            return row["id"] if row else None
