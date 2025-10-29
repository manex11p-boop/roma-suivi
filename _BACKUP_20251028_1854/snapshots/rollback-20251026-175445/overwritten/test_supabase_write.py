# -*- coding: utf-8 -*-
"""
Test d'Ã©criture bout-Ã -bout vers Supabase avec normalisation.
Valide que les colonnes critiques sont correctement typÃ©es et acceptÃ©es.
"""

import uuid
import time
from src.sync_supabase import upsert_envoi, get_envoi

print("=" * 80)
print("TEST D'Ã‰CRITURE SUPABASE - Validation des colonnes")
print("=" * 80)

# 1. CrÃ©er un payload avec tous les types de donnÃ©es
test_id = str(uuid.uuid4())
reference = f"TEST-AUDIT-{int(time.time())}"

payload = {
    "id": test_id,
    "reference": reference,
    # Colonnes numÃ©riques critiques (avec diffÃ©rents formats)
    "qte_prevue": "100",  # String â†’ devrait Ãªtre converti en int
    "qte_recue": "85,5",  # Comma decimal â†’ devrait Ãªtre converti en int (85)
    "poids_kg": "25,7",  # Mapping vers 'poids' + comma â†’ float
    "cout_transport": 450.50,  # Mapping vers 'cout'
    # Colonnes texte
    "expediteur": "  ExpÃ©diteur Test  ",  # Espaces Ã  trimmer
    "destinataire": "Destinataire Test",
    "statut": "En cours",
    "type": "Colis",
    "transporteur": "DHL",
    "mode": "Express",
    # Dates
    "date_envoi": "2025-01-15",
    # Optionnel
    "commentaire_reception": None,
}

print("\n1ï¸âƒ£  Payload AVANT normalisation:")
print(
    f"   qte_prevue: {payload.get('qte_prevue')} (type: {type(payload.get('qte_prevue')).__name__})"
)
print(
    f"   qte_recue: {payload.get('qte_recue')} (type: {type(payload.get('qte_recue')).__name__})"
)
print(
    f"   poids_kg: {payload.get('poids_kg')} (type: {type(payload.get('poids_kg')).__name__})"
)
print(
    f"   cout_transport: {payload.get('cout_transport')} (type: {type(payload.get('cout_transport')).__name__})"
)

# 2. Upsert (qui normalise automatiquement)
print("\n2ï¸âƒ£  Envoi vers Supabase...")
success = upsert_envoi(payload)

if not success:
    print("âŒ Ã‰chec de l'upsert - probablement en outbox")
    print("   VÃ©rifiez la connectivitÃ© Supabase et les politiques RLS")
    exit(1)

print(f"âœ… Upsert rÃ©ussi - ID: {test_id[:12]}...")

# 3. VÃ©rifier par re-lecture
print("\n3ï¸âƒ£  VÃ©rification par re-lecture...")
time.sleep(0.5)  # Petite pause pour la rÃ©plication

result = get_envoi(test_id)

if result and hasattr(result, "data") and result.data:
    envoi = result.data
    print("\nðŸ“¦ Envoi rÃ©cupÃ©rÃ© de Supabase:")
    print("=" * 80)
    print(f"  ID: {envoi.get('id', 'N/A')[:12]}...")
    print(f"  Reference: {envoi.get('reference', 'N/A')}")
    print(
        f"  qte_prevue: {envoi.get('qte_prevue')} (type: {type(envoi.get('qte_prevue')).__name__})"
    )
    print(
        f"  qte_recue: {envoi.get('qte_recue')} (type: {type(envoi.get('qte_recue')).__name__})"
    )
    print(f"  ecart: {envoi.get('ecart')} (type: {type(envoi.get('ecart')).__name__})")
    print(f"  poids: {envoi.get('poids')} (type: {type(envoi.get('poids')).__name__})")
    print(f"  cout: {envoi.get('cout')} (type: {type(envoi.get('cout')).__name__})")
    print(f"  expediteur: '{envoi.get('expediteur')}' (trimmed)")
    print(f"  statut: {envoi.get('statut')}")

    # 4. Validations
    print("\n4ï¸âƒ£  Validations:")
    checks = []

    # VÃ©rifier types
    checks.append(("qte_prevue is int", isinstance(envoi.get("qte_prevue"), int)))
    checks.append(("qte_recue is int", isinstance(envoi.get("qte_recue"), int)))
    checks.append(("ecart is int", isinstance(envoi.get("ecart"), int)))
    checks.append(("poids is float", isinstance(envoi.get("poids"), (int, float))))
    checks.append(("cout is float", isinstance(envoi.get("cout"), (int, float))))

    # VÃ©rifier valeurs
    checks.append(("qte_prevue == 100", envoi.get("qte_prevue") == 100))
    checks.append(("qte_recue == 85", envoi.get("qte_recue") == 85))  # 85,5 â†’ 85
    checks.append(("ecart == -15", envoi.get("ecart") == -15))  # 85 - 100
    checks.append(("poids ~= 25.7", abs(envoi.get("poids", 0) - 25.7) < 0.1))
    checks.append(("cout == 450.50", envoi.get("cout") == 450.50))

    # VÃ©rifier trimming
    checks.append(("expediteur trimmed", envoi.get("expediteur") == "ExpÃ©diteur Test"))

    all_pass = True
    for check_name, result in checks:
        status = "âœ…" if result else "âŒ"
        print(f"  {status} {check_name}")
        if not result:
            all_pass = False

    print("\n" + "=" * 80)
    if all_pass:
        print("âœ… TOUS LES TESTS PASSENT - Ã‰criture Supabase OK!")
        print("   Les colonnes sont correctement typÃ©es et acceptÃ©es.")
    else:
        print("âŒ CERTAINS TESTS ONT Ã‰CHOUÃ‰")
        print("   VÃ©rifiez les politiques RLS et les types de colonnes Supabase")
else:
    print("âŒ Envoi non trouvÃ© aprÃ¨s insertion")
    print("   ProblÃ¨me possible:")
    print("   - Politiques RLS bloquent la lecture")
    print("   - ID non retournÃ© par l'insert")
    print("   - DÃ©lai de rÃ©plication")

print("\n" + "=" * 80)
print("FIN DU TEST")
print("=" * 80)

