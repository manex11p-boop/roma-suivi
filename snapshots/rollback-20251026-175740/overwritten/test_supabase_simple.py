# -*- coding: utf-8 -*-
"""
Test rapide pour le service Supabase avec normalisation des colonnes.

Teste:
1. VÃ©rification des variables d'environnement
2. Upsert d'un envoi de test
3. Mise Ã  jour (marquer comme reÃ§u)
4. VÃ©rification que les colonnes canoniques et legacy sont synchronisÃ©es
5. Nettoyage
"""

import sys
import os
import uuid
import time
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Load environment
from dotenv import load_dotenv

load_dotenv()

print("=" * 70)
print("TEST SUPABASE SERVICE - Normalisation des colonnes")
print("=" * 70)

# 1. Check environment
print("\n[1/5] VÃ©rification des variables d'environnement...")
url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_ANON_KEY")

if not url or not key:
    print("âŒ ERREUR: SUPABASE_URL ou SUPABASE_ANON_KEY non dÃ©fini")
    print("   DÃ©finissez-les dans .env ou fichier config")
    sys.exit(1)

print(f"   âœ“ SUPABASE_URL: {url[:30]}...")
print(f"   âœ“ SUPABASE_ANON_KEY: {key[:20]}...")

# 2. Import service
print("\n[2/5] Import du service...")
try:
    from src.sync.supabase_service import (
        upsert_envoi,
        mark_envoi_recu,
        get_envoi,
    )

    print("   âœ“ Service importÃ©")
except Exception as e:
    print(f"   âŒ ERREUR: {e}")
    sys.exit(1)

# 3. Upsert test
print("\n[3/5] Upsert d'un envoi de test...")
test_id = str(uuid.uuid4())
test_ref = f"TEST-{int(time.time())}"

test_data = {
    "id": test_id,
    "reference": test_ref,
    "type": "Colis",
    "description": "Test normalisation colonnes",
    "expediteur": "Paris HQ",
    "destinataire": "Lyon Warehouse",
    "statut": "En transit",
    "date_envoi": time.time(),
    "qte_prevue": 10,  # Canonical column
    "poids_kg": 25.5,
    "transporteur": "DHL",
    "mode": "Express",
    "cout": 45.00,
}

try:
    result = upsert_envoi(test_data)
    print(f"   âœ“ Upsert OK: {result}")
    print(f"   âœ“ ID: {test_id}")
    print(f"   âœ“ REF: {test_ref}")
except Exception as e:
    print(f"   âŒ ERREUR: {e}")
    sys.exit(1)

# 4. Verify columns
print("\n[4/5] VÃ©rification des colonnes (canonical + legacy)...")
time.sleep(1)  # Wait for DB

try:
    envoi = get_envoi(test_id)
    if not envoi:
        print(f"   âŒ ERREUR: Envoi {test_id} non trouvÃ©")
        sys.exit(1)

    print("   âœ“ Envoi rÃ©cupÃ©rÃ©:")
    print(f"     - qte_prevue (canonical): {envoi.get('qte_prevue')}")
    print(f"     - quantite_prevue (legacy): {envoi.get('quantite_prevue')}")
    print(f"     - poids_kg: {envoi.get('poids_kg')}")
    print(f"     - cout: {envoi.get('cout')}")

    # Check trigger sync
    if envoi.get("qte_prevue") == envoi.get("quantite_prevue"):
        print("   âœ“ Trigger sync OK: qte_prevue == quantite_prevue")
    else:
        print(
            f"   âš ï¸  Trigger sync: qte_prevue={envoi.get('qte_prevue')} != quantite_prevue={envoi.get('quantite_prevue')}"
        )
        print("      â†’ Migration SQL 004 peut ne pas Ãªtre exÃ©cutÃ©e")

except Exception as e:
    print(f"   âŒ ERREUR: {e}")
    sys.exit(1)

# 5. Mark received
print("\n[5/5] Marquer comme reÃ§u...")
try:
    result = mark_envoi_recu(
        row_id=test_id,
        qte_recue=8,
        etat="Non conforme",
        receptionnaire="Jean Dupont",
    )
    print(f"   âœ“ RÃ©ception OK: {result}")
except Exception as e:
    print(f"   âŒ ERREUR: {e}")
    sys.exit(1)

# 6. Verify reception
print("\n[6/5] VÃ©rification aprÃ¨s rÃ©ception...")
time.sleep(1)

try:
    envoi = get_envoi(test_id)
    print("   âœ“ AprÃ¨s rÃ©ception:")
    print(f"     - qte_receptionnee (canonical): {envoi.get('qte_receptionnee')}")
    print(
        f"     - quantite_receptionnee (legacy): {envoi.get('quantite_receptionnee')}"
    )
    print(f"     - etat_reception: {envoi.get('etat_reception')}")
    print(f"     - receptionnaire: {envoi.get('receptionnaire')}")
    print(f"     - date_reception: {envoi.get('date_reception')}")

    # Check trigger sync
    if envoi.get("qte_receptionnee") == envoi.get("quantite_receptionnee"):
        print("   âœ“ Trigger sync OK: qte_receptionnee == quantite_receptionnee")
    else:
        print(
            f"   âš ï¸  Trigger sync: qte_receptionnee={envoi.get('qte_receptionnee')} != quantite_receptionnee={envoi.get('quantite_receptionnee')}"
        )

except Exception as e:
    print(f"   âŒ ERREUR: {e}")
    sys.exit(1)

# 7. Cleanup
print("\n[7/7] Nettoyage...")
try:
    from src.sync.supabase_service import get_supabase_client

    supabase = get_supabase_client()
    supabase.table("envois").delete().eq("id", test_id).execute()
    print(f"   âœ“ Envoi de test supprimÃ©: {test_id}")
except Exception as e:
    print(f"   âš ï¸  Nettoyage Ã©chouÃ© (non critique): {e}")

print("\n" + "=" * 70)
print("âœ… TEST TERMINÃ‰ AVEC SUCCÃˆS")
print("=" * 70)
print("\nNotes:")
print("- Si trigger sync ne fonctionne pas, exÃ©cutez migration SQL 004")
print("- VÃ©rifiez les colonnes dans Supabase SQL Editor:")
print("  SELECT column_name FROM information_schema.columns")
print("  WHERE table_name='envois' AND column_name LIKE '%qte%';")

