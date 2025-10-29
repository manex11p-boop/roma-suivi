# -*- coding: utf-8 -*-
"""
Test manuel de la synchronisation robuste avec outbox.

SCÃ‰NARIO DE TEST:
1. Lance ce script avec connexion internet OK
2. Coupe internet (WiFi/Ethernet)
3. Relance le script â†’ l'envoi ira dans outbox
4. Reconnecte internet
5. Lance Ã  nouveau â†’ l'outbox se vide automatiquement

RÃ‰SULTAT ATTENDU:
- Offline: "Envoi enqueued" + "Items en attente: 1+"
- Online aprÃ¨s: "Items traitÃ©s: N" + "Pending: 0"
"""

import os

os.environ["ROMA_DB"] = "roma.db"

from uuid import uuid4
from src.sync_supabase import upsert_envoi, mark_received
from src.outbox_sync import pending_count, process_once
import time

print("=" * 70)
print("ðŸ§ª TEST MANUEL SYNCHRONISATION ROBUSTE")
print("=" * 70)
print("\nðŸ“‹ Instructions:")
print("   1. Lance avec internet OK â†’ envoi direct")
print("   2. Coupe internet")
print("   3. Relance â†’ envoi dans outbox")
print("   4. Reconnecte internet")
print("   5. Relance â†’ outbox se vide")
print("\n" + "=" * 70)

# CrÃ©er un envoi test
test_id = str(uuid4())
payload = {
    "id": test_id,
    "qte_prevue": 150,
    "expediteur": "Test Manuel Outbox",
    "destinataire": "Dest Test",
    "statut": "En transit",
}

print(f"\n[1] Tentative crÃ©ation envoi: {test_id[:8]}...")
result = upsert_envoi(payload)

if result and hasattr(result, "data"):
    print("âœ… ONLINE - Envoi crÃ©Ã© directement dans Supabase")
else:
    print("âš ï¸ OFFLINE - Envoi mis en file d'attente (outbox)")

print(f"   Items en attente: {pending_count()}")

time.sleep(1)

# Tenter de marquer reÃ§u
print(f"\n[2] Tentative mark_received sur {test_id[:8]}...")
result2 = mark_received(
    id=test_id,
    qte_recue=120,
    receptionnaire="Test Manual",
    commentaire="Test outbox sync",
)

if result2 and hasattr(result2, "data"):
    print("âœ… ONLINE - RÃ©ception enregistrÃ©e directement")
else:
    print("âš ï¸ OFFLINE - RÃ©ception mise en file d'attente")

print(f"   Items en attente: {pending_count()}")

# Traiter l'outbox manuellement
print("\n[3] Traitement manuel de l'outbox...")
for i in range(3):
    processed, status = process_once()
    print(
        f"   Tentative {i+1}: status={status}, traitÃ©s={processed}, restant={pending_count()}"
    )
    if status == "ok" and processed == 0:
        break
    time.sleep(2)

print("\n" + "=" * 70)
print("ðŸ“Š RÃ‰SUMÃ‰ FINAL")
print("=" * 70)
print(f"ID test: {test_id}")
print(f"Items en attente: {pending_count()}")

if pending_count() == 0:
    print("\nâœ… SUCCESS - Tous les items synchronisÃ©s!")
else:
    print(f"\nâš ï¸ ATTENTION - {pending_count()} items encore en attente")
    print("   Causes possibles:")
    print("   - Connexion Supabase toujours offline")
    print("   - Erreur dans les donnÃ©es")
    print("   - Check logs pour dÃ©tails")

print("=" * 70)

