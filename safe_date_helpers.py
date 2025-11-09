#!/usr/bin/env python3
"""
Fonctions helper sécurisées pour le parsing de dates et calcul des clés de semaine.
"""

from datetime import date, datetime


def _parse_date_safe(raw):
    """Parse une date de manière sécurisée sans lever d'exception."""
    if not raw:
        return None
    if isinstance(raw, date):
        return raw
    if isinstance(raw, datetime):
        return raw.date()
    if isinstance(raw, str):
        raw = raw.strip()
        if not raw:
            return None
        # essaie ISO d'abord
        for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d", "%d-%m-%Y"):
            try:
                return datetime.strptime(raw, fmt).date()
            except ValueError:
                pass
    return None


def _week_key_safe(raw, *, fallback_today=False):
    """Calcule une clé de semaine de manière sécurisée."""
    d = _parse_date_safe(raw)
    if d is None and fallback_today:
        d = date.today()
    if d is None:
        return None  # signale "à ignorer"
    # Python 3.8+: isocalendar() -> namedtuple(year, week, weekday) ou tuple
    iso = d.isocalendar()
    year = getattr(iso, "year", iso[0])
    week = getattr(iso, "week", iso[1])
    return (year, week)


if __name__ == "__main__":
    # Tests
    test_cases = [
        "2025-11-04",
        "04/11/2025",
        "",
        None,
        "invalid",
        date(2025, 11, 4),
        datetime(2025, 11, 4, 10, 30),
    ]

    print("=== Tests _parse_date_safe ===")
    for case in test_cases:
        result = _parse_date_safe(case)
        print(f"{case!r:20} => {result}")

    print("\n=== Tests _week_key_safe ===")
    for case in test_cases:
        result = _week_key_safe(case)
        print(f"{case!r:20} => {result}")

    print("\n=== Test fallback_today ===")
    result = _week_key_safe(None, fallback_today=True)
    print(f"None avec fallback => {result}")
