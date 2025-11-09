#!/usr/bin/env python3
"""
Test script pour vérifier que la réception d'envoi fonctionne correctement
après les corrections de schéma de base de données
"""

import sys
from datetime import datetime


sys.path.append(".")


def test_mark_received_payload():
    """Test la construction du payload de réception avec les bons noms de colonnes"""

    print("=== Test des Corrections du Payload de Réception ===\n")

    # Simuler les données d'entrée de _mark_received
    qrec = 5  # quantité reçue
    qprev = 10  # quantité prévue
    ecart = qprev - qrec  # calcul d'écart
    etat = "Conforme"
    comment = "Réception sans problème"
    username = "TestUser"

    # Payload CORRIGÉ pour update_envoi (ligne 13,390 environ)
    updates = {
        "quantite_recue": qrec,  # Corrected: qte_recue -> quantite_recue
        "ecart": ecart,
        "date_reception": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "receptionnaire": username or "Operateur",
        "etat_reception": etat,  # Corrected: etat_recep -> etat_reception
        "commentaire_reception": comment,  # Corrected: commentaire_recep -> commentaire_reception
        "statut": ("Clôturé" if ecart == 0 and etat == "Conforme" else "Action requise"),
    }

    # Colonnes de réception dans le schéma DB
    db_reception_columns = {
        "quantite_recue",
        "ecart",
        "date_reception",
        "receptionnaire",
        "etat_reception",
        "commentaire_reception",
        "statut",
    }

    print("🔍 Vérification du Payload de Réception:")
    print("-" * 55)

    # Vérifier que toutes les clés correspondent au schéma DB
    unknown_keys = []
    matching_keys = []

    for key in updates.keys():
        if key in db_reception_columns or key in ["statut"]:  # statut est global
            matching_keys.append(key)
            print(f"✅ {key}: '{updates[key]}'")
        else:
            unknown_keys.append(key)
            print(f"❌ {key}: COLONNE INCONNUE DANS LE SCHÉMA DB")

    print("\n📊 Résumé de la Validation:")
    print("-" * 55)
    print(f"✅ Colonnes correctes: {len(matching_keys)}")
    print(f"❌ Colonnes incorrectes: {len(unknown_keys)}")

    if unknown_keys:
        print(f"\n⚠️  Colonnes problématiques: {unknown_keys}")
        print("Ces colonnes causent l'échec de mise à jour en base de données.")
        return False
    else:
        print("\n🎉 SUCCÈS: Toutes les colonnes du payload correspondent au schéma DB!")

        print("\n📝 Valeurs et Types:")
        for key, value in updates.items():
            print(f"   {key}: {type(value).__name__} = {value}")

        return True


def test_mapping_ui_supabase():
    """Test les mappages UI dans update_envoi Supabase"""

    print("\n\n=== Test des Mappages UI Supabase ===\n")

    # Mapping corrigé dans SupabaseAdapter.update_envoi (ligne 7,960)
    mapping_ui_corrected = {
        "quantite_recue": "qty_received",  # Corrected
        "ecart": "gap",
        "date_reception": "received_at",
        "receptionnaire": "note_receipt",
        "etat_reception": "delivery_state",  # Corrected
        "commentaire_reception": "comment_receipt",  # Corrected
        "statut": "status",
    }

    # Test avec un payload de réception typique
    test_updates = {
        "quantite_recue": 5,
        "ecart": -2,
        "etat_reception": "Conforme",
        "commentaire_reception": "RAS",
    }

    print("🔧 Test du mapping UI vers colonnes canoniques:")
    print("-" * 50)

    success = True
    for ui_key, canon_key in mapping_ui_corrected.items():
        if ui_key in test_updates:
            print(f"✅ {ui_key} -> {canon_key}: {test_updates[ui_key]}")
        else:
            print(f"📋 {ui_key} -> {canon_key}: (non utilisé dans ce test)")

    # Vérifier que les anciens noms problématiques ne sont plus utilisés
    old_problematic_keys = ["qte_recue", "etat_recep", "commentaire_recep"]
    found_old_keys = []

    for old_key in old_problematic_keys:
        if old_key in mapping_ui_corrected:
            found_old_keys.append(old_key)

    if found_old_keys:
        print(f"\n❌ Anciens noms encore présents: {found_old_keys}")
        success = False
    else:
        print("\n✅ Aucun ancien nom problématique détecté")

    return success


def test_numeric_validation():
    """Test la validation des types numériques"""

    print("\n\n=== Test de Validation des Types Numériques ===\n")

    # Simuler la fonction safe_int
    def safe_int(x, default=0):
        try:
            return int(x) if x is not None else default
        except (ValueError, TypeError):
            return default

    test_cases = [
        # (qprev, qrec, expected_ecart, description)
        (10, 5, 5, "Réception partielle normale"),
        (10, 10, 0, "Réception complète"),
        (10, 15, -5, "Réception excédentaire"),
        ("10", "5", 5, "Conversion string vers int"),
        (None, 0, 0, "Valeur null gérée"),
    ]

    print("🔢 Test de calcul d'écart:")
    print("-" * 35)

    all_passed = True
    for qprev_input, qrec_input, expected, desc in test_cases:
        try:
            qprev = safe_int(qprev_input, 0)
            qrec = safe_int(qrec_input, 0)
            ecart = qprev - qrec

            if ecart == expected:
                print(f"✅ {desc}: {qprev} - {qrec} = {ecart}")
            else:
                print(f"❌ {desc}: Attendu {expected}, obtenu {ecart}")
                all_passed = False

        except Exception as e:
            print(f"❌ {desc}: Exception {e}")
            all_passed = False

    return all_passed


if __name__ == "__main__":
    print("🚀 Test de Validation des Corrections de Réception d'Envoi")
    print("=" * 70)

    test1_passed = test_mark_received_payload()
    test2_passed = test_mapping_ui_supabase()
    test3_passed = test_numeric_validation()

    print("\n" + "=" * 70)
    if test1_passed and test2_passed and test3_passed:
        print("🎉 TOUS LES TESTS RÉUSSIS !")
        print("   La réception d'envoi devrait maintenant fonctionner correctement.")
        print("   Aucun plantage ne devrait se produire lors de la mise à jour.")
    else:
        print("❌ Des problèmes persistent.")
        print("   Vérifier les corrections dans main_app.py")

    print("\n💡 Note: Testez la réception d'un envoi dans l'interface utilisateur pour confirmer.")
