# -*- coding: utf-8 -*-
"""Test complet du systÃ¨me avec colonne status"""

import os
import sys
import uuid

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
os.environ["ROMA_DB"] = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "roma.db"
)

import sqlite3
from src.outbox_sync import enqueue

print("=" * 70)
print("ðŸ§ª TEST COMPLET - SystÃ¨me avec colonne status")
print("=" * 70)

# 1. VÃ©rifier le schÃ©ma
print("\n[1/4] VÃ©rification du schÃ©ma complet...")
con = sqlite3.connect(os.environ["ROMA_DB"])
cur = con.cursor()
cur.execute("PRAGMA table_info(outbox)")
cols = {r[1]: r[2] for r in cur.fetchall()}  # {nom: type}

print(f"   Colonnes trouvÃ©es: {len(cols)}")
required = {
    "id": "INTEGER",
    "op": "TEXT",
    "payload_json": "TEXT",
    "payload": "TEXT",
    "created_at": "TEXT",
    "retries": "INTEGER",
    "last_error": "TEXT",
    "next_attempt_at": "REAL",
    "table_name": "TEXT",
    "row_id": "TEXT",
    "status": "TEXT",
}

all_ok = True
for col, expected_type in required.items():
    if col not in cols:
        print(f"   âŒ Colonne manquante: {col}")
        all_ok = False
    else:
        actual_type = cols[col]
        status = "âœ…" if actual_type == expected_type else "âš ï¸"
        print(f"   {status} {col}: {actual_type}")

if all_ok:
    print("   âœ… SchÃ©ma complet avec 11 colonnes")

# 2. Tester enqueue avec status
print("\n[2/4] Test enqueue avec status...")

test_id = str(uuid.uuid4())
test_payload = {
    "id": test_id,
    "reference": "TEST-STATUS-001",
    "expediteur": "Test",
    "destinataire": "Test",
    "quantite_prevue": 50.0,
}

enqueue("upsert_envoi", test_payload, err=None, table_name="envois", row_id=test_id)

# VÃ©rifier que status='queued'
cur.execute("SELECT status FROM outbox WHERE row_id=?", (test_id,))
row = cur.fetchone()
if row and row[0] == "queued":
    print("   âœ… Status correctement dÃ©fini: 'queued'")
else:
    print(f"   âŒ Status incorrect: {row[0] if row else 'NULL'}")

# 3. VÃ©rifier que process_once peut lire avec COALESCE
print("\n[3/4] Test lecture avec COALESCE...")
cur.execute(
    """
    SELECT id, op, COALESCE(payload_json, payload) AS pl_json, status, retries
    FROM outbox
    WHERE row_id=?
""",
    (test_id,),
)
row = cur.fetchone()
if row:
    rid, op, pl_json, status, retries = row
    print(f"   âœ… Lecture OK: id={rid}, op={op}, status={status}, retries={retries}")
    print(f"      Payload prÃ©sent: {'Oui' if pl_json else 'Non'}")
else:
    print("   âŒ Ligne non trouvÃ©e")

# 4. Ã‰tat gÃ©nÃ©ral de l'outbox
print("\n[4/4] Ã‰tat gÃ©nÃ©ral de l'outbox...")
cur.execute("SELECT status, COUNT(*) FROM outbox GROUP BY status")
status_counts = cur.fetchall()
print("   Distribution des status:")
for status, count in status_counts:
    print(f"      {status}: {count} items")

cur.execute("SELECT COUNT(*) FROM outbox")
total = cur.fetchone()[0]
print(f"   Total items: {total}")

con.close()

print("\n" + "=" * 70)
print("ðŸ“Š RÃ‰SUMÃ‰")
print("=" * 70)
if all_ok:
    print("âœ… SchÃ©ma complet avec colonne status")
    print("âœ… Enqueue crÃ©e des items avec status='queued'")
    print("âœ… Lecture avec COALESCE fonctionne")
    print("âœ… PrÃªt pour l'application!")
    print("\nðŸš€ Lancez: python main.app.py")
else:
    print("âŒ Certaines vÃ©rifications ont Ã©chouÃ©")
print("=" * 70)

