# -*- coding: utf-8 -*-
"""
Test d'intÃ©gration live Supabase - sans mocks.

Ce test:
1. CrÃ©e un envoi avec id=uuid4(), qte_prevue=50
2. Lit l'envoi via get_envoi() et vÃ©rifie sa prÃ©sence
3. Mark received avec qte_recue=40
4. Relit et vÃ©rifie: qte_recue=40, ecart=-10, statut="Action requise"
"""

import sys
from pathlib import Path
from uuid import uuid4
from datetime import date

# Ajouter le rÃ©pertoire parent au path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.sync_supabase import upsert_envoi, mark_received, get_envoi

print("=" * 70)
print("ðŸ§ª TEST SYNC SUPABASE LIVE - IntÃ©gration ComplÃ¨te")
print("=" * 70)

# Variables de rapport
success_count = 0
fail_count = 0
test_results = []


def test_step(name: str, condition: bool, details: str = ""):
    """Enregistrer un rÃ©sultat de test."""
    global success_count, fail_count, test_results

    if condition:
        success_count += 1
        status = "âœ… OK"
    else:
        fail_count += 1
        status = "âŒ FAIL"

    test_results.append((status, name, details))
    print(f"{status} - {name} | {details}")


# Test 1: CrÃ©ation envoi
print("\n[1/4] CrÃ©ation envoi (qte_prevue=50)...")
test_id = str(uuid4())
test_payload = {
    "id": test_id,
    "type": "Test Live",
    "description": "Test intÃ©gration automatique",
    "expediteur": "Script Test Live",
    "destinataire": "Supabase Production",
    "date_envoi": date.today().isoformat(),
    "statut": "En transit",
    "qte_prevue": 50,
}

result_create = upsert_envoi(test_payload)
test_step(
    "CrÃ©ation envoi",
    result_create
    and hasattr(result_create, "data")
    and result_create.data
    and len(result_create.data) > 0
    and result_create.data[0].get("id") == test_id,
    f"ID={test_id[:8]}..., rows={len(result_create.data) if result_create and hasattr(result_create, 'data') and result_create.data else 0}",
)

if not (result_create and hasattr(result_create, "data") and result_create.data):
    print("\nâŒ Ã‰chec crÃ©ation: Pas de donnÃ©es retournÃ©es")
    print("ArrÃªt des tests")
    sys.exit(1)

# Test 2: Lecture envoi crÃ©Ã©
print("\n[2/4] Lecture envoi depuis Supabase...")
result_read = get_envoi(test_id)
test_step(
    "Lecture envoi crÃ©Ã©",
    result_read and hasattr(result_read, "data") and result_read.data is not None,
    f"qte_prevue={result_read.data.get('qte_prevue') if result_read and hasattr(result_read, 'data') and result_read.data else 'N/A'}, "
    f"expediteur={result_read.data.get('expediteur') if result_read and hasattr(result_read, 'data') and result_read.data else 'N/A'}",
)

if not (result_read and hasattr(result_read, "data") and result_read.data):
    print("\nâŒ Envoi introuvable: Pas de donnÃ©es retournÃ©es")
    print("ArrÃªt des tests")
    sys.exit(1)

# VÃ©rifier les donnÃ©es
envoi_data = result_read.data
test_step(
    "VÃ©rification qte_prevue",
    envoi_data.get("qte_prevue") == 50 or envoi_data.get("qte_prevue") == 50.0,
    f"Attendu: 50, ReÃ§u: {envoi_data.get('qte_prevue')}",
)

# Test 3: Mark received
print("\n[3/4] Mark received (qte_recue=40)...")
result_mark = mark_received(
    id=test_id,
    qte_recue=40,
    receptionnaire="Script Test Live",
    commentaire="Test automatique rÃ©ception live",
    date_reception=date.today().isoformat(),
)

expected_ecart = -10  # 40 - 50
expected_statut = "Action requise"  # Car qte_recue != qte_prevue

test_step(
    "Mark received",
    result_mark and hasattr(result_mark, "data") and result_mark.data,
    f"rows={len(result_mark.data) if result_mark and hasattr(result_mark, 'data') and result_mark.data else 0}",
)

if not (result_mark and hasattr(result_mark, "data") and result_mark.data):
    print("\nâŒ Erreur mark_received: Pas de donnÃ©es retournÃ©es")
else:
    # RÃ©cupÃ©rer les donnÃ©es retournÃ©es
    mark_data = result_mark.data[0] if result_mark.data else {}

    # VÃ©rifier les valeurs calculÃ©es retournÃ©es
    test_step(
        "VÃ©rification ecart retournÃ©",
        abs(mark_data.get("ecart", 0) - expected_ecart) < 0.001,
        f"Attendu: {expected_ecart}, ReÃ§u: {mark_data.get('ecart')}",
    )

    test_step(
        "VÃ©rification statut retournÃ©",
        mark_data.get("statut") == expected_statut,
        f"Attendu: '{expected_statut}', ReÃ§u: '{mark_data.get('statut')}'",
    )

# Test 4: Relecture pour vÃ©rifier calculs persistÃ©s
print("\n[4/4] Relecture pour vÃ©rifier calculs persistÃ©s...")
result_verify = get_envoi(test_id)

if result_verify and hasattr(result_verify, "data") and result_verify.data:
    envoi_final = result_verify.data

    test_step(
        "VÃ©rification qte_recue persistÃ©e",
        envoi_final.get("qte_recue") == 40 or envoi_final.get("qte_recue") == 40.0,
        f"Attendu: 40, ReÃ§u: {envoi_final.get('qte_recue')}",
    )

    test_step(
        "VÃ©rification ecart persistÃ©",
        abs((envoi_final.get("ecart") or 0) - expected_ecart) < 0.001,
        f"Attendu: {expected_ecart}, ReÃ§u: {envoi_final.get('ecart')}",
    )

    test_step(
        "VÃ©rification statut persistÃ©",
        envoi_final.get("statut") == expected_statut,
        f"Attendu: '{expected_statut}', ReÃ§u: '{envoi_final.get('statut')}'",
    )

    test_step(
        "VÃ©rification receptionnaire",
        envoi_final.get("receptionnaire") == "Script Test Live",
        f"ReÃ§u: {envoi_final.get('receptionnaire')}",
    )
else:
    test_step(
        "Relecture finale",
        False,
        "Erreur: Pas de donnÃ©es retournÃ©es",
    )

# RÃ©sumÃ© final
print("\n" + "=" * 70)
print("ðŸ“Š RÃ‰SUMÃ‰ DES TESTS")
print("=" * 70)

for status, name, details in test_results:
    print(f"  {status} - {name}")
    if details:
        print(f"       {details}")

print(f"\nTotal: {success_count} rÃ©ussis, {fail_count} Ã©chouÃ©s")
print(f"Envoi test ID: {test_id}")

# Code de sortie
if fail_count == 0:
    print("\nâœ… TOUS LES TESTS PASSÃ‰S - Sync Supabase Live fonctionnelle!")
    sys.exit(0)
else:
    print(f"\nâŒ {fail_count} TEST(S) Ã‰CHOUÃ‰(S)")
    sys.exit(1)

