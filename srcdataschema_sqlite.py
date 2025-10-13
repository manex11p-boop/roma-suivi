# -*- coding: utf-8 -*-
# -*- coding: utf-8 -*-
"""Minimal SQLite schema applicator.

Provides a tiny schema (table `envois`) used by the UI and tests. This is a
repaired single-copy module to allow compilation and local smoke tests.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import List, Tuple


SQL_CREATE_TABLES: List[Tuple[str, str]] = [
    (
        "envois",
        """
CREATE TABLE IF NOT EXISTS envois (
    id TEXT PRIMARY KEY,
    reference TEXT,
    description TEXT,
    statut TEXT,
    date_prevue TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);
""",
    ),
]


SQL_INDEXES: List[Tuple[str, str]] = [
    (
        "idx_envois_statut",
        "CREATE INDEX IF NOT EXISTS idx_envois_statut ON envois(statut)",
    ),
]


def _exec_many(cur: sqlite3.Cursor, statements: List[Tuple[str, str]]) -> None:
    for _name, sql in statements:
        cur.execute(sql)


def apply_schema(db_path: Path | str | None = None) -> Path:
    path = Path(db_path) if db_path else Path("roma.db")
    path.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(path) as conn:
        cur = conn.cursor()
        cur.execute("PRAGMA journal_mode=WAL;")
        cur.execute("PRAGMA foreign_keys=ON;")
        _exec_many(cur, SQL_CREATE_TABLES)
        for _name, sql in SQL_INDEXES:
            cur.execute(sql)
        conn.commit()

    return path


if __name__ == "__main__":
    db_path = apply_schema()
    print("[schema] Applied on:", db_path)
