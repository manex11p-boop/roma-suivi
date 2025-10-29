# -*- coding: utf-8 -*-
"""
Test de synchronisation robuste avec outbox.
Simule des scÃ©narios online/offline pour valider la file d'attente.
"""

import os

os.environ["ROMA_DB"] = "roma.db"

from uuid import uuid4
from src.sync_supabase import upsert_envoi
from src.outbox_sync import pending_count, process_once
import time

print("=" * 70)
print("ðŸ§ª TEST SYNCHRONISATION ROBUSTE - Outbox Queue")
print("=" * 70)

# Test 1: CrÃ©ation d'envoi online
print("\n[1/4] Test crÃ©ation envoi (online)...")
test_id = str(uuid4())
payload = {
    "id": test_id,
    "qte_prevue": 100,
    "expediteur": "Test Outbox",
    "destinataire": "Dest Test",
    "statut": "En transit",
}

result = upsert_envoi(payload)
if result and hasattr(result, "data"):
    print(f"âœ… Envoi crÃ©Ã© online: {test_id}")
    print(f"   Pending count: {pending_count()}")
else:
    print(f"âš ï¸ Envoi enqueued (offline?): {test_id}")
    print(f"   Pending count: {pending_count()}")

time.sleep(1)

# Test 2: VÃ©rifier que l'outbox est vide si tout est online
print("\n[2/4] VÃ©rification outbox vide (si online)...")
pend = pending_count()
print(f"   Items en attente: {pend}")
if pend == 0:
    print("âœ… OK - Outbox vide, synchronisation directe")
else:
    print("âš ï¸ Items en attente - peut-Ãªtre offline ou en cours de traitement")

# Test 3: Simuler crÃ©ation pendant "offline" (commentaire pour test manuel)
print("\n[3/4] Pour tester offline:")
print("   1. DÃ©connecte internet")
print("   2. Lance: python -m tests.test_outbox_manual")
print("   3. CrÃ©e un envoi â†’ ira dans outbox")
print("   4. Reconnecte internet")
print("   5. Worker vide automatiquement l'outbox")

# Test 4: Traiter manuellement l'outbox
print("\n[4/4] Test traitement manuel de l'outbox...")
processed, status = process_once()
print(f"   Status: {status}")
print(f"   Items traitÃ©s: {processed}")
print(f"   Pending aprÃ¨s traitement: {pending_count()}")

print("\n" + "=" * 70)
print("ðŸ“Š RÃ‰SUMÃ‰")
print("=" * 70)
print(f"âœ… Test envoi crÃ©Ã©: {test_id}")
print(f"ðŸ“‹ Items en attente: {pending_count()}")
print("\nðŸ’¡ Pour tester le scÃ©nario offline complet:")
print("   - Coupe internet")
print("   - CrÃ©e des envois depuis l'UI")
print("   - Regarde 'Sync en attente: N' dans la barre de statut")
print("   - Reconnecte internet")
print("   - Le compteur descend automatiquement")
print("=" * 70)

