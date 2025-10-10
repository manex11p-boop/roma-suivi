from datetime import datetime, timezone
import pytest

from src.export_utils import strip_internal_id, compute_eta_iso


def test_strip_internal_id_basic():
    headers = ["id", "ref", "dest"]
    rows = [["ABC", "R1", "D1"], ["DEF", "R2", "D2"]]
    h2, r2 = strip_internal_id(headers, rows)
    assert h2 == ["ref", "dest"]
    assert r2 == [["R1", "D1"], ["R2", "D2"]]


def test_strip_internal_id_empty_headers():
    headers = []
    rows = [["A"]]
    h2, r2 = strip_internal_id(headers, rows)
    assert h2 == []
    assert r2 == [["A"]]


def test_compute_eta_iso():
    base = datetime(2025, 10, 10, 12, 0, tzinfo=timezone.utc)
    iso = compute_eta_iso(1, 2, base)
    assert iso.startswith("2025-10-11T14:00")
