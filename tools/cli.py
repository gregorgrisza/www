#!/usr/bin/env python3
"""CLI tool for writing text entries directly into the SQLite database."""

import argparse
import json
import os
import sqlite3
import sys
from pathlib import Path

# Ensure the project root (d:\repos\www) is on sys.path so that
# "from app.db import ..." works regardless of whether this script is
# invoked via `python tools/cli.py` or `python -m tools.cli`.
_project_root = str(Path(__file__).resolve().parent.parent)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)


def get_db_path() -> str:
    return os.getenv(
        "DATABASE_PATH",
        str(Path(__file__).resolve().parent.parent / "data" / "app.db"),
    )


def apply_schema_migrations(db_path: str) -> None:
    """Open a connection and apply all schema migrations."""
    Path(os.path.dirname(db_path)).mkdir(parents=True, exist_ok=True)
    from app.db import init_db as _init

    _init(db_path)


def add_entry(db_path: str, title: str, text: str) -> None:
    """Insert a new text entry into the database.

    Args:
        db_path: Path to the SQLite database file.
        title: Title of the entry.
        text: Body content of the entry.
    """
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO texts (title, content, generated, timestamp) VALUES (?, ?, '', CURRENT_TIMESTAMP)",
            (title,text),
        )
        conn.commit()
        print(f"Saved entry #{cur.lastrowid}: {title}")
    finally:
        conn.close()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Add text entries to the Simple AI Texts database.",
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("-t", "--title", type=str, help="Title for the new entry.")
    group.add_argument(
        "-f",
        "--article-file",
        type=str,
        help="Path to a JSON file with 'title' and 'text' keys.",
    )

    parser.add_argument(
        "-x",
        "--text",
        type=str,
        help="Body text of the entry (mutually exclusive with --article-file).",
    )

    args = parser.parse_args()

    db_path = get_db_path()

    # Apply schema migrations before any DB operations
    apply_schema_migrations(db_path)

    if args.article_file:
        file_path = Path(args.article_file)
        if not file_path.exists():
            parser.error(f"Article file not found: {args.article_file}")
        with file_path.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
        title = data.get("title", "")
        text = data.get("text", "")
        if not title or not text:
            parser.error("Article JSON must contain 'title' and 'text'.")
        add_entry(db_path, title, text)

    else:
        if not args.title:
            parser.error("--title is required when not using --article-file.")
        if not args.text:
            parser.error("--text is required when not using --article-file.")
        add_entry(db_path, args.title, args.text)


if __name__ == "__main__":
    main()
