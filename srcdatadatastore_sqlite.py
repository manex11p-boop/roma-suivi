# -*- coding: utf-8 -*-
"""Minimal datastore shim (sqlite) — single clean file.

Provides a minimal DataStore implementing the small surface the UI imports
from. This file is intentionally small and only used for compilation and
smoke tests while repairing the full implementation.
"""

from __future__ import annotations

from typing import List, Optional
from datetime import datetime
from pathlib import Path


def _today_str() -> str:
    return datetime.utcnow().strftime("%Y-%m-%d")


class DataStore:
    """A minimal store shim used for compilation and tests."""

    def __init__(self, db_path: Optional[Path | str] = None):
        self.db_path = Path(db_path) if db_path else Path("roma.db")

    def get_envois(
        self,
        statut: Optional[str] = None,
        q: Optional[str] = None,
        date_prevue_from: Optional[str] = None,
        date_prevue_to: Optional[str] = None,
        overdue_only: bool = False,
        limit: Optional[int] = None,
        order_by: str = "date_prevue ASC, created_at DESC",
    ) -> List[dict]:
        """Return a list of shipments (empty stub)."""
        # Real implementation uses sqlite or supabase; stub returns empty list
        return []

    def get_stats(self) -> dict:
        return {"total": 0, "conformes": 0, "overdue": 0}


if __name__ == "__main__":
    ds = DataStore()
    print("DataStore minimal ready")
