#!/usr/bin/env python

# -*- coding: utf-8 -*-

"""

Test avancé pour vérifier que les références sont correctement chargées et sauvegardées.

"""


import os

import sys


# Ajout du répertoire de travail au path pour les imports

sys.path.insert(0, os.getcwd())


# Import avec gestion d'erreur

try:

    from main import FirebaseManager

    print("✅ Import FirebaseManager réussi")

except Exception as e:

    print(f"❌ Erreur import: {e}")

    sys.exit(1)


def test_complete_reference_workflow():
    """Test complet du workflow des références."""

    print("🔍 Début du test complet des références\n")

    # 1. Créer FirebaseManager

    print("1️⃣ Création FirebaseManager...")

    fb = FirebaseManager()

    # 2. Vérifier le chargement des données existantes

    print(f"2️⃣ Données chargées: {len(fb._local_envois)} envois")

    if len(fb._local_envois) > 0:

        print("   📋 Premiers envois avec références:")

        for i, envoi in enumerate(fb._local_envois[:3]):

            ref = envoi.get("reference", "")

            id_envoi = envoi.get("id", "")

            print(f"      • Envoi {i+1}: ID={id_envoi[:12]}..., ref='{ref}'")

    # 3. Créer un nouvel envoi test avec référence

    print("\n3️⃣ Création d'un envoi test avec référence...")

    test_payload = {
        "id": "env_test_reference_2025",
        "type_envoi": "Test Reference",
        "reference": "REF-CORRECT-2025",
        "description": "Test de correction des références",
        "expediteur": "Test Sender",
        "destinataire": "Test Recipient",
        "adresse": "123 Test Street",
        "date_envoi": "2025-01-20",
        "statut": "En attente",
        "quantite_prevue": 10,
        "quantite_receptionnee": 0,
        "ecart": 0,
    }

    ok, err = fb.create_envoi(test_payload)

    if ok:

        print("   ✅ Envoi créé avec succès")

    else:

        print(f"   ❌ Erreur création: {err}")

        return False

    # 4. Vérifier que l'envoi est dans _local_envois avec la bonne référence

    print("\n4️⃣ Vérification des données internes...")

    found = False

    for envoi in fb._local_envois:

        if envoi.get("id") == "env_test_reference_2025":

            ref = envoi.get("reference", "")

            print(f"   ✅ Envoi trouvé: référence='{ref}'")

            if ref == "REF-CORRECT-2025":

                print("   ✅ Référence correcte dans les données internes")

                found = True

            else:

                print(
                    f"   ❌ Référence incorrecte: attendue 'REF-CORRECT-2025', trouvée '{ref}'"
                )

                return False

            break

    if not found:

        print("   ❌ Envoi test non trouvé dans _local_envois")

        return False

    # 5. Tester get_all_envois (affichage table)

    print("\n5️⃣ Test d'affichage tableau...")

    rows, headers = fb.get_all_envois()

    # Trouver la colonne référence

    ref_col = -1

    for i, header in enumerate(headers):

        if "référence" in header.lower():

            ref_col = i

            print(f"   📍 Colonne référence à l'index {ref_col}")

            break

    if ref_col < 0:

        print("   ❌ Colonne référence non trouvée dans les headers")

        return False

    # Chercher notre envoi test dans les rows

    test_found = False

    for row in rows:

        if len(row) > 0 and row[0] == "env_test_reference_2025":

            if ref_col < len(row):

                ref_val = row[ref_col]

                print(f"   ✅ Envoi test trouvé dans tableau: référence='{ref_val}'")

                if ref_val == "REF-CORRECT-2025":

                    print("   ✅ Référence correcte dans l'affichage")

                    test_found = True

                else:

                    print(f"   ❌ Référence affichage incorrecte: '{ref_val}'")

                    return False

            else:

                print("   ❌ Row trop courte pour accéder à la colonne référence")

                return False

            break

    if not test_found:

        print("   ❌ Envoi test non trouvé dans le tableau d'affichage")

        return False

    # 6. Test sauvegarde/export

    print("\n6️⃣ Test de sauvegarde...")

    try:

        envois, receptions = fb.export_snapshot()

        print(f"   📤 Export: {len(envois)} envois")

        # Vérifier que notre envoi test est exporté correctement

        for envoi in envois:

            if envoi.get("ID") == "env_test_reference_2025":

                ref = envoi.get("Référence", "")

                print(f"   ✅ Envoi test exporté: Référence='{ref}'")

                if ref == "REF-CORRECT-2025":

                    print("   ✅ Référence correcte dans l'export")

                else:

                    print(f"   ❌ Référence export incorrecte: '{ref}'")

                    return False

                break

        else:

            print("   ❌ Envoi test non trouvé dans l'export")

            return False

    except Exception as e:

        print(f"   ❌ Erreur export: {e}")

        return False

    print("\n🎉 TOUS LES TESTS PASSÉS AVEC SUCCÈS!")

    print("✅ Les références sont maintenant correctement gérées")

    return True


if __name__ == "__main__":

    success = test_complete_reference_workflow()

    sys.exit(0 if success else 1)
