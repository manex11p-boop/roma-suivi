from datetime import datetime, timezone, timedelta
from typing import List, Tuple


def strip_internal_id(
    headers: List[str], rows: List[List]
) -> Tuple[List[str], List[List]]:
    """Return headers and rows with the internal id column removed (first column).

    If headers is empty or None, returns them unchanged.
    """
    if not headers:
        return headers, rows
    headers_out = headers[1:]
    rows_out = [r[1:] if len(r) > 1 else [] for r in rows]
    return headers_out, rows_out


def compute_eta_iso(days: int, hours: int, base_dt: datetime = None) -> str:
    """Compute an ETA as an ISO8601 UTC string from a relative days/hours delta.

    base_dt can be supplied for deterministic tests; otherwise uses now() in UTC.
    """
    if base_dt is None:
        base_dt = datetime.now(timezone.utc)
    elif base_dt.tzinfo is None:
        base_dt = base_dt.replace(tzinfo=timezone.utc)
    eta = base_dt + timedelta(days=days, hours=hours)
    return eta.astimezone(timezone.utc).isoformat()
