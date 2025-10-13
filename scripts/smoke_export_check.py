# Smoke test script: checks CSV export strips internal id
from src.export_utils import strip_internal_id

# sample headers and rows with internal id as first column
headers = ["id", "reference", "status", "eta"]
rows = [
    [
        "123e4567-e89b-12d3-a456-426614174000",
        "REF001",
        "shipped",
        "2025-10-15T12:00:00Z",
    ],
    [
        "223e4567-e89b-12d3-a456-426614174001",
        "REF002",
        "pending",
        "2025-10-16T09:00:00Z",
    ],
]

h, r = strip_internal_id(headers, rows)
assert "id" not in h, "id should have been removed from headers"
for row in r:
    assert len(row) == len(h), "row length must match headers length"

print("Smoke test passed: internal id removed from CSV export output")
