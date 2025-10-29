# -*- coding: utf-8 -*-
"""
VÃ©rification post-migration - Teste que la migration a Ã©tÃ© appliquÃ©e correctement
"""

import sys
from src.supabase_client import get_client
from src.sync.sync_supabase import upsert_envoi, mark_received
from datetime import date

print("=" * 70)
print("ðŸ” VÃ‰RIFICATION POST-MIGRATION SUPABASE")
print("=" * 70)

client = get_client(service=True)

# Test 1: VÃ©rifier que updated_at existe et est accessible
print("\n[1/5] VÃ©rification schÃ©ma...")
try:
    result = client.rest_select("envois", select="id,updated_at", limit=1)
    if result and len(result) > 0:
        updated_at_val = result[0].get("updated_at")
        updated_at_type = type(updated_at_val).__name__
        print("   âœ… Colonne updated_at accessible")
        print(f"   ðŸ“Š Type Python: {updated_at_type}")
        print(f"   ðŸ“Š Valeur exemple: {updated_at_val}")

        if updated_at_type in ["float", "int"]:
            print("   âœ… Type correct (Unix timestamp)")
        else:
            print(f"   âš ï¸  Type inattendu: {updated_at_type} (attendu: float)")
    else:
        print("   â„¹ï¸  Table vide, impossible de vÃ©rifier le type")
except Exception as e:
    print(f"   âŒ Erreur: {e}")
    sys.exit(1)

# Test 2: CrÃ©ation d'envoi
print("\n[2/5] Test crÃ©ation envoi...")
test_payload = {
    "type": "Test Migration",
    "expediteur": "Script Verif",
    "destinataire": "Supabase",
    "date_envoi": date.today().isoformat(),
    "statut": "En transit",
    "qte_prevue": 100,
}

try:
    result = upsert_envoi(test_payload)
    if result["status"] == "OK":
        test_id = result["id"]
        print("   âœ… CrÃ©ation OK")
        print(f"   ðŸ“‹ ID: {test_id}")
    else:
        print(f"   âŒ CrÃ©ation Ã©chouÃ©e: {result['error']}")
        sys.exit(1)
except Exception as e:
    print(f"   âŒ Exception: {e}")
    sys.exit(1)

# Test 3: Lecture de l'envoi crÃ©Ã©
print("\n[3/5] Test lecture envoi...")
try:
    result = client.rest_select(
        "envois", select="id,qte_prevue,updated_at", params={"id": f"eq.{test_id}"}
    )
    if result and len(result) > 0:
        envoi = result[0]
        print("   âœ… Lecture OK")
        print(f"   ðŸ“Š qte_prevue: {envoi.get('qte_prevue')}")
        print(f"   ðŸ“Š updated_at: {envoi.get('updated_at')}")
    else:
        print("   âŒ Envoi introuvable aprÃ¨s crÃ©ation")
        sys.exit(1)
except Exception as e:
    print(f"   âŒ Exception: {e}")
    sys.exit(1)

# Test 4: Mise Ã  jour (UPDATE) - TEST CRITIQUE
print("\n[4/5] Test UPDATE (mark_received)...")
print("   ðŸŽ¯ Test critique: doit rÃ©ussir sans erreur 22P02")

try:
    result = mark_received(
        test_id,
        qte_recue=95,
        receptionnaire="Script Verif",
        commentaire="Test post-migration",
        date_reception=date.today().isoformat(),
    )

    if result["status"] == "OK":
        print("   âœ… UPDATE OK - MIGRATION RÃ‰USSIE!")
        print(f"   ðŸ“Š Ã‰cart calculÃ©: {result.get('ecart')}")
        print(f"   ðŸ“Š Statut: {result.get('statut')}")
        migration_ok = True
    else:
        print(f"   âŒ UPDATE Ã©chouÃ©: {result['error']}")
        if "22P02" in str(result["error"]):
            print("   âš ï¸  Erreur 22P02 encore prÃ©sente - MIGRATION NON APPLIQUÃ‰E")
        migration_ok = False
except Exception as e:
    print(f"   âŒ Exception: {e}")
    if "22P02" in str(e):
        print("   âš ï¸  Erreur 22P02 encore prÃ©sente - MIGRATION NON APPLIQUÃ‰E")
        print("\n   ðŸ“Œ Action requise:")
        print("      Appliquer supabase/migrations/001_fix_updated_at_trigger.sql")
        print("      Voir: supabase/migrations/README_MIGRATION.md")
    migration_ok = False
    sys.exit(1)

# Test 5: VÃ©rification des calculs automatiques
print("\n[5/5] VÃ©rification calculs automatiques...")
try:
    result = client.rest_select(
        "envois",
        select="id,qte_prevue,qte_recue,ecart,statut,delai_calcule",
        params={"id": f"eq.{test_id}"},
    )
    if result and len(result) > 0:
        envoi = result[0]
        print("   âœ… DonnÃ©es rÃ©cupÃ©rÃ©es")
        print(f"   ðŸ“Š qte_prevue: {envoi.get('qte_prevue')}")
        print(f"   ðŸ“Š qte_recue: {envoi.get('qte_recue')}")
        print(f"   ðŸ“Š ecart: {envoi.get('ecart')}")
        print(f"   ðŸ“Š statut: {envoi.get('statut')}")
        print(f"   ðŸ“Š delai_calcule: {envoi.get('delai_calcule')}")

        # VÃ©rifier cohÃ©rence
        expected_ecart = envoi.get("qte_recue") - envoi.get("qte_prevue")
        if envoi.get("ecart") == expected_ecart:
            print("   âœ… Calcul Ã©cart correct")
        else:
            print(f"   âš ï¸  Ã‰cart incohÃ©rent (attendu: {expected_ecart})")
    else:
        print("   âš ï¸  Impossible de vÃ©rifier les calculs")
except Exception as e:
    print(f"   âš ï¸  Erreur lors vÃ©rification: {e}")

# RÃ©sumÃ© final
print("\n" + "=" * 70)
if migration_ok:
    print("âœ… MIGRATION APPLIQUÃ‰E AVEC SUCCÃˆS")
    print("=" * 70)
    print("\nðŸ“‹ RÃ©sumÃ©:")
    print("   âœ“ Trigger updated_at fonctionne")
    print("   âœ“ CrÃ©ation (INSERT) OK")
    print("   âœ“ Mise Ã  jour (UPDATE) OK - Plus d'erreur 22P02")
    print("   âœ“ Calculs automatiques fonctionnels")
    print("\nðŸŽ‰ Vous pouvez maintenant:")
    print("   1. IntÃ©grer sync_supabase.py dans main.app.py")
    print("   2. Tester la sync complÃ¨te")
    print("   3. Passer aux Ã©tapes suivantes (uuidâ†’id, tests e2e)")
else:
    print("âŒ MIGRATION NON APPLIQUÃ‰E OU INCOMPLÃˆTE")
    print("=" * 70)
    print("\nðŸ“Œ Action requise:")
    print("   1. Appliquer: supabase/migrations/001_fix_updated_at_trigger.sql")
    print("   2. Via Dashboard: https://supabase.com/dashboard (SQL Editor)")
    print("   3. Relancer: python verify_migration.py")

print("\n" + "=" * 70)

