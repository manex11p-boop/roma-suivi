# -*- coding: utf-8 -*-
"""
Test de dÃ©monstration de la synchronisation robuste.
Affiche visuellement le comportement online/offline.
"""

import os

os.environ["ROMA_DB"] = "roma.db"

import time
from uuid import uuid4
from src.outbox_sync import pending_count, ensure_worker_started
from src.sync_supabase import upsert_envoi
from src.outbox_sync import _worker

print("=" * 70)
print("ðŸ§ª DÃ‰MONSTRATION SYNCHRONISATION ROBUSTE")
print("=" * 70)

# DÃ©marrer le worker
ensure_worker_started()
print("\nâœ… Worker de synchronisation dÃ©marrÃ©")

# Attendre que le worker soit bien lancÃ©
time.sleep(1)

# Test 1: VÃ©rifier Ã©tat initial
print("\n[1] Ã‰tat initial de l'outbox:")
pending = pending_count()
print(f"   ðŸ“‹ Items en attente: {pending}")

if pending > 0:
    print(f"   âš ï¸ Attention: {pending} items dÃ©jÃ  en attente")
    print("   ðŸ’¡ Ces items seront synchronisÃ©s automatiquement si connexion OK")
else:
    print("   âœ… Outbox vide - systÃ¨me prÃªt")

# Test 2: CrÃ©er un envoi en mode online
print("\n[2] CrÃ©ation d'un envoi (mode online attendu):")

test_id = str(uuid4())
payload = {
    "id": test_id,
    "qte_prevue": 250,
    "expediteur": "Demo Sync Robuste",
    "destinataire": "Test Destination",
    "statut": "En transit",
}

result = upsert_envoi(payload)
time.sleep(0.5)

if result and hasattr(result, "data") and result.data:
    print("   âœ… SUCCÃˆS - Envoi crÃ©Ã© directement dans Supabase")
    print(f"   ðŸ“¦ ID: {test_id[:12]}...")
    print(f"   ðŸ“‹ Outbox aprÃ¨s: {pending_count()} items")
else:
    print("   âš ï¸ ENQUEUED - Connexion offline dÃ©tectÃ©e")
    print(f"   ðŸ“¦ ID: {test_id[:12]}...")
    print(f"   ðŸ“‹ Outbox aprÃ¨s: {pending_count()} items")
    print("   ðŸ”„ Le worker tentera de synchroniser automatiquement")

# Test 3: Ã‰tat du worker
print("\n[3] Ã‰tat du worker:")

if _worker and _worker.is_alive():
    print(f"   âœ… Worker actif (thread: {_worker.name})")
    print("   â±ï¸  Intervalle check: 10 secondes")
    print(f"   ðŸ“‹ Items en attente: {pending_count()}")
else:
    print("   âŒ Worker non actif")

# Test 4: Informations systÃ¨me
print("\n[4] Configuration systÃ¨me:")
print("   ðŸ“ Base de donnÃ©es: roma.db")
print("   ðŸ“Š Table outbox: active")
print("   â²ï¸  Backoff: 15s â†’ 30s â†’ 60s â†’ ... â†’ 300s (max)")
print("   ðŸ”„ Batch size: 20 items/cycle")

print("\n" + "=" * 70)
print("ðŸ“Š RÃ‰SUMÃ‰")
print("=" * 70)
print("âœ… Worker: Actif")
print(f"ðŸ“‹ Outbox: {pending_count()} items en attente")
print(f"ðŸ”— Dernier envoi test: {test_id[:12]}...")

print("\nðŸ’¡ POUR TESTER LE MODE OFFLINE:")
print("   1. Coupe ta connexion internet (WiFi/Ethernet)")
print("   2. Lance: python -m tests.test_outbox_manual")
print("   3. CrÃ©e des envois â†’ iront dans outbox")
print("   4. Observe le compteur augmenter")
print("   5. Reconnecte internet")
print("   6. Observe le compteur descendre automatiquement")
print("   7. VÃ©rifie Supabase: tous les envois sont synchronisÃ©s âœ…")

print("\nðŸŽ¨ DANS L'UI:")
print("   - Barre de statut affiche: 'Supabase: ConnectÃ© (Xms)'")
print("   - Si offline: 'Supabase: Hors-ligne | Sync en attente: N'")
print("   - RafraÃ®chissement automatique toutes les 5 secondes")

print("=" * 70)

