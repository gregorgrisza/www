import os
import sqlite3
from pathlib import Path


def get_connection(db_path: str) -> sqlite3.Connection:
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str) -> None:
    conn = get_connection(db_path)
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS texts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                prompt TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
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

        count = conn.execute("SELECT COUNT(*) AS cnt FROM texts").fetchone()["cnt"]
        if count == 0:
            conn.execute(
                """
                INSERT INTO texts (title, prompt, content)
                VALUES (?, ?, ?)
                """,
                (
                    "Welcome to Simple AI Texts",
                    "Write a short, calm introductory note about minimalist text publishing.",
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
