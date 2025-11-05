#!/usr/bin/env python3

# -*- coding: utf-8 -*-


"""

Test direct de la fonction _calculate_official_status

"""


import sys

import os


sys.path.append(os.path.dirname(__file__))


def test_calculate_status_directly():
    """Test direct de la fonction _calculate_official_status"""

    print("🔍 TEST DIRECT - FONCTION _calculate_official_status")

    print("=" * 60)

    # Importer la fonction depuis main_app

    from main_app import MainWindow, FirebaseManager

    from PyQt5.QtWidgets import QApplication

    app = QApplication(sys.argv)

    try:

        # Créer une instance de MainWindow pour avoir accès à la méthode

        fb = FirebaseManager()

        window = MainWindow(fb, level=1, username="test_user")

        # Créer le mapping d'index typique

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

        print("📋 INDEX MAPPING UTILISÉ:")

        for key, value in idx.items():

            print(f"   {key}: {value}")

        # Test 1: Nouvel envoi valide (doit être "En attente")

        print("\n🧪 TEST 1: Nouvel envoi avec données VALIDES")

        envoi_nouveau = [
            "ENV_001",  # 0: id
            "Matériel",  # 1: type_envoi
            "Description",  # 2: description
            "REF-VALID-001",  # 3: référence (NON VIDE) ✅
            "Client Valid",  # 4: destinataire (NON VIDE) ✅
            "Adresse",  # 5: adresse
            "2025-10-28",  # 6: date d'envoi
            "En attente",  # 7: statut (initial)
            "100.0",  # 8: qté prévue (> 0) ✅
            "0",  # 9: qté reçue (0 - nouveau)
            "100.0",  # 10: écart
            "",  # 11: délai
            "",  # 12: receptionnaire
            "",  # 13: date de réception (VIDE - nouveau)
            "",  # 14: etat_recep
            "",  # 15: commentaire_recep
            "2025-10-30",  # 16: date prévue
        ]

        statut1 = window._calculate_official_status(envoi_nouveau, idx)

        print(
            f"   Données: Référence='{envoi_nouveau[3]}', Destinataire='{envoi_nouveau[4]}', Qté={envoi_nouveau[8]}"
        )

        print(f"   Statut calculé: '{statut1}' (attendu: 'En attente')")

        print(f"   ✅ Résultat: {'SUCCÈS' if statut1 == 'En attente' else 'ÉCHEC'}")

        # Test 2: Nouvel envoi avec référence vide (doit être "Action requise")

        print("\n🧪 TEST 2: Nouvel envoi avec référence VIDE")

        envoi_ref_vide = envoi_nouveau.copy()

        envoi_ref_vide[3] = ""  # Référence vide

        statut2 = window._calculate_official_status(envoi_ref_vide, idx)

        print(
            f"   Données: Référence='{envoi_ref_vide[3]}', Destinataire='{envoi_ref_vide[4]}', Qté={envoi_ref_vide[8]}"
        )

        print(f"   Statut calculé: '{statut2}' (attendu: 'Action requise')")

        print(f"   ✅ Résultat: {'SUCCÈS' if statut2 == 'Action requise' else 'ÉCHEC'}")

        # Test 3: Nouvel envoi avec référence seulement des espaces

        print("\n🧪 TEST 3: Nouvel envoi avec référence ESPACES UNIQUEMENT")

        envoi_ref_espaces = envoi_nouveau.copy()

        envoi_ref_espaces[3] = "   "  # Seulement des espaces

        statut3 = window._calculate_official_status(envoi_ref_espaces, idx)

        print(
            f"   Données: Référence='{envoi_ref_espaces[3]}', Destinataire='{envoi_ref_espaces[4]}', Qté={envoi_ref_espaces[8]}"
        )

        print(f"   Statut calculé: '{statut3}' (attendu: 'Action requise')")

        print(f"   ✅ Résultat: {'SUCCÈS' if statut3 == 'Action requise' else 'ÉCHEC'}")

        # Test 4: Nouvel envoi avec destinataire vide

        print("\n🧪 TEST 4: Nouvel envoi avec destinataire VIDE")

        envoi_dest_vide = envoi_nouveau.copy()

        envoi_dest_vide[4] = ""  # Destinataire vide

        statut4 = window._calculate_official_status(envoi_dest_vide, idx)

        print(
            f"   Données: Référence='{envoi_dest_vide[3]}', Destinataire='{envoi_dest_vide[4]}', Qté={envoi_dest_vide[8]}"
        )

        print(f"   Statut calculé: '{statut4}' (attendu: 'Action requise')")

        print(f"   ✅ Résultat: {'SUCCÈS' if statut4 == 'Action requise' else 'ÉCHEC'}")

        # Test 5: Nouvel envoi avec quantité 0

        print("\n🧪 TEST 5: Nouvel envoi avec quantité ZÉRO")

        envoi_qte_zero = envoi_nouveau.copy()

        envoi_qte_zero[8] = "0"  # Quantité zéro

        statut5 = window._calculate_official_status(envoi_qte_zero, idx)

        print(
            f"   Données: Référence='{envoi_qte_zero[3]}', Destinataire='{envoi_qte_zero[4]}', Qté={envoi_qte_zero[8]}"
        )

        print(f"   Statut calculé: '{statut5}' (attendu: 'Action requise')")

        print(f"   ✅ Résultat: {'SUCCÈS' if statut5 == 'Action requise' else 'ÉCHEC'}")

        # Résumé

        print(f"\n{'='*60}")

        print("📊 RÉSUMÉ DES TESTS:")

        resultats = [
            ("Nouvel envoi VALIDE", statut1, "En attente"),
            ("Référence VIDE", statut2, "Action requise"),
            ("Référence ESPACES", statut3, "Action requise"),
            ("Destinataire VIDE", statut4, "Action requise"),
            ("Quantité ZÉRO", statut5, "Action requise"),
        ]

        success_count = 0

        for test_name, actual, expected in resultats:

            success = actual == expected

            if success:

                success_count += 1

            status_icon = "✅" if success else "❌"

            print(f"   {status_icon} {test_name}: '{actual}' (attendu: '{expected}')")

        print(f"\n🎯 SCORE: {success_count}/{len(resultats)} tests réussis")

        app.quit()

        return success_count == len(resultats)

    except Exception as e:

        print(f"❌ Erreur: {e}")

        import traceback

        traceback.print_exc()

        app.quit()

        return False


if __name__ == "__main__":

    success = test_calculate_status_directly()

    print(f"\n{'='*60}")

    if success:

        print("🎉 TOUS LES TESTS RÉUSSIS - LOGIQUE CORRECTE")

    else:

        print("🚨 ÉCHEC - LOGIQUE À CORRIGER")
