#!/usr/bin/env python3

# -*- coding: utf-8 -*-


"""

Test rapide de l'état actuel de l'application

"""


import sys

import os

import logging


sys.path.append(os.path.dirname(__file__))


def test_etat_actuel():
    """Test rapide de l'état de l'application après correction"""

    print("🔍 TEST ÉTAT ACTUEL - APRÈS CORRECTION HYBRIDE")

    print("=" * 60)

    logging.getLogger().setLevel(logging.ERROR)

    from main_app import MainWindow, FirebaseManager

    from PyQt5.QtWidgets import QApplication

    app = QApplication(sys.argv)

    try:

        fb = FirebaseManager()

        window = MainWindow(fb, level=1, username="test_hybride")

        # Créer le mapping d'index standard

        idx = {
            "id": 0,
            "reference": 3,
            "dest": 4,
            "date_envoi": 6,
            "statut": 7,
            "qprev": 8,
            "qrec": 9,
            "ecart": 10,
            "date_recep": 13,
            "date_prev": 16,
        }

        print("🧪 TESTS DE DIFFÉRENTS CAS D'USAGE:")

        print("-" * 60)

        # Test 1: Nouvel envoi normal (aucune réception)

        print("\n1️⃣ Nouvel envoi normal (pas de réception):")

        envoi_nouveau = [
            "NEW_001",
            "Matériel",
            "Description",
            "REF-001",
            "Client Test",
            "Adresse",
            "2025-10-28",
            "En attente",
            "100.0",
            "0",
            "100.0",
            "",
            "",
            "",
            "",
            "",
            "2025-10-30",
        ]

        statut1 = window._calculate_official_status(envoi_nouveau, idx)

        print(
            f"   Statut: '{statut1}' ✅ {'OK' if statut1 == 'En attente' else 'PROBLÈME'}"
        )

        # Test 2: Envoi existant avec référence vide (pas de réception)

        print("\n2️⃣ Envoi existant sans référence (pas de réception):")

        envoi_ref_vide = [
            "OLD_001",
            "Matériel",
            "Description",
            "",
            "Client Test",  # ref vide
            "Adresse",
            "2025-10-28",
            "En attente",
            "100.0",
            "0",
            "100.0",
            "",
            "",
            "",
            "",
            "",
            "2025-10-30",
        ]

        statut2 = window._calculate_official_status(envoi_ref_vide, idx)

        print(
            f"   Statut: '{statut2}' ✅ {'OK' if statut2 == 'En attente' else 'PROBLÈME'}"
        )

        # Test 3: Envoi existant avec destinataire vide (pas de réception)

        print("\n3️⃣ Envoi existant sans destinataire (pas de réception):")

        envoi_dest_vide = [
            "OLD_002",
            "Matériel",
            "Description",
            "REF-002",
            "",  # dest vide
            "Adresse",
            "2025-10-28",
            "En attente",
            "100.0",
            "0",
            "100.0",
            "",
            "",
            "",
            "",
            "",
            "2025-10-30",
        ]

        statut3 = window._calculate_official_status(envoi_dest_vide, idx)

        print(
            f"   Statut: '{statut3}' ✅ {'OK' if statut3 == 'En attente' else 'PROBLÈME'}"
        )

        # Test 4: Envoi existant avec REF ET DEST vides (pas de réception) - DOIT être Action requise

        print("\n4️⃣ Envoi existant sans REF ni DEST (pas de réception):")

        envoi_tout_vide = [
            "OLD_003",
            "Matériel",
            "Description",
            "",
            "",  # ref ET dest vides
            "Adresse",
            "2025-10-28",
            "En attente",
            "100.0",
            "0",
            "100.0",
            "",
            "",
            "",
            "",
            "",
            "2025-10-30",
        ]

        statut4 = window._calculate_official_status(envoi_tout_vide, idx)

        print(
            f"   Statut: '{statut4}' ✅ {'OK' if statut4 == 'Action requise' else 'PROBLÈME'}"
        )

        # Test 5: Envoi avec réception MAIS référence vide - DOIT être Action requise

        print("\n5️⃣ Envoi avec réception mais sans référence:")

        envoi_recep_ref_vide = [
            "REC_001",
            "Matériel",
            "Description",
            "",
            "Client Test",
            "Adresse",
            "2025-10-28",
            "En attente",
            "100.0",
            "100.0",
            "0.0",
            "",
            "",
            "2025-10-29",
            "",
            "",
            "2025-10-30",  # AVEC réception
        ]

        statut5 = window._calculate_official_status(envoi_recep_ref_vide, idx)

        print(
            f"   Statut: '{statut5}' ✅ {'OK' if statut5 == 'Action requise' else 'PROBLÈME'}"
        )

        # Test 6: Envoi avec quantité 0 - TOUJOURS Action requise

        print("\n6️⃣ Envoi avec quantité zéro:")

        envoi_qte_zero = [
            "QTE_001",
            "Matériel",
            "Description",
            "REF-003",
            "Client Test",
            "Adresse",
            "2025-10-28",
            "En attente",
            "0",
            "0",
            "0",
            "",
            "",
            "",
            "",
            "",
            "2025-10-30",
        ]

        statut6 = window._calculate_official_status(envoi_qte_zero, idx)

        print(
            f"   Statut: '{statut6}' ✅ {'OK' if statut6 == 'Action requise' else 'PROBLÈME'}"
        )

        # Résumé

        print(f"\n{'='*60}")

        print("📊 RÉSUMÉ:")

        tests = [
            ("Nouvel envoi normal", statut1, "En attente"),
            ("Existant sans REF", statut2, "En attente"),
            ("Existant sans DEST", statut3, "En attente"),
            ("Existant sans REF ni DEST", statut4, "Action requise"),
            ("Réception sans REF", statut5, "Action requise"),
            ("Quantité zéro", statut6, "Action requise"),
        ]

        succes = 0

        for desc, actual, expected in tests:

            ok = actual == expected

            if ok:

                succes += 1

            print(
                f"   {'✅' if ok else '❌'} {desc}: '{actual}' (attendu: '{expected}')"
            )

        print(
            f"\n🎯 Score: {succes}/{len(tests)} ({'✅ SUCCÈS' if succes == len(tests) else '⚠️ AJUSTEMENTS REQUIS'})"
        )

        app.quit()

        return succes == len(tests)

    except Exception as e:

        print(f"❌ Erreur: {e}")

        import traceback

        traceback.print_exc()

        app.quit()

        return False


if __name__ == "__main__":

    success = test_etat_actuel()

    print(f"\n{'='*60}")

    if success:

        print("🎉 LOGIQUE HYBRIDE PARFAITE")

        print("✅ Prêt pour test en application réelle")

    else:

        print("🔧 AJUSTEMENTS REQUIS")
