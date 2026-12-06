import os
import sqlite3
from pathlib import Path


def get_connection(db_path: str) -> sqlite3.Connection:
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def _ensure_column(conn: sqlite3.Connection, table: str, column: str) -> None:
    """Add a column to a table if it does not already exist."""
    cur = conn.execute(f"PRAGMA table_info({table})")
    existing = {row["name"] for row in cur.fetchall()}
    if column not in existing:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} TEXT")


def _drop_column_if_exists(conn: sqlite3.Connection, table: str, column: str) -> None:
    """Remove a column from a table if it exists (SQLite >= 3.35)."""
    cur = conn.execute(f"PRAGMA table_info({table})")
    existing = {row["name"] for row in cur.fetchall()}
    if column in existing:
        try:
            conn.execute(f"ALTER TABLE {table} DROP COLUMN {column}")
        except Exception:  # pragma: no cover — older SQLite may not support DROP
            pass


def init_db(db_path: str) -> None:
    conn = get_connection(db_path)
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS texts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                generated TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            -- Placeholder table for future authentication integration
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
        )

        # --- backward-compatible migration: add new columns if missing ---
        _ensure_column(conn, "texts", "generated")
        _ensure_column(conn, "texts", "timestamp")

        # --- remove obsolete prompt column (was used for LLM regeneration) ---
        _drop_column_if_exists(conn, "texts", "prompt")

        count = conn.execute("SELECT COUNT(*) AS cnt FROM texts").fetchone()["cnt"]
        if count == 0:
            # When the table is brand new (never had a row), seed demo data
            conn.execute(
                """
                INSERT INTO texts (title, content, generated, timestamp)
                VALUES (?, '', '', CURRENT_TIMESTAMP)
                """,
                (
                    "Welcome to Simple AI Texts",
                    (
                        "This lightweight page is built for quiet, focused reading. "
                        "Short essays and notes can be drafted with a small language model, "
                        "stored in SQLite, and served cleanly without heavy client-side scripts."
                    ),
                ),
            )
        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    target_db = os.getenv(
        "DATABASE_PATH",
        str(Path(__file__).resolve().parent.parent / "data" / "app.db"),
    )
    init_db(target_db)
    print(f"Initialized database at {target_db}")