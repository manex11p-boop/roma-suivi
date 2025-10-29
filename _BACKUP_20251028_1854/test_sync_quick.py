# -*- coding: utf-8 -*-
"""Test rapide sync_supabase"""

import sys
from pathlib import Path
from datetime import date
from src.sync.sync_supabase import upsert_envoi, mark_received

sys.path.insert(0, str(Path(__file__).parent))

print("=" * 60)
print("TEST SYNC SUPABASE")
print("=" * 60)

# Test 1: CrÃ©ation
print("\n[1/2] Test crÃ©ation envoi...")
test_payload = {
    "type": "PiÃ¨ces",
    "expediteur": "Test",
    "destinataire": "Demo",
    "date_envoi": date.today().isoformat(),
    "statut": "En attente",
    "qte_prevue": 50,
}

result = upsert_envoi(test_payload)
print(f"RÃ©sultat: {result}")

if result["status"] == "OK":
    test_id = result["id"]
    print(f"âœ… CrÃ©ation OK - ID: {test_id}")

    # Test 2: RÃ©ception
    print("\n[2/2] Test mark_received...")
    result2 = mark_received(test_id, 40, "Test User", "Test rÃ©ception")
    print(f"RÃ©sultat: {result2}")

    if result2["status"] == "OK":
        print(
            f"âœ… RÃ©ception OK - Ã‰cart: {result2['ecart']}, Statut: {result2['statut']}"
        )
    else:
        print(f"âŒ RÃ©ception FAIL: {result2['error']}")
else:
    print(f"âŒ CrÃ©ation FAIL: {result['error']}")

print("\n" + "=" * 60)

