#!/usr/bin/env python3

# -*- coding: utf-8 -*-

"""

🚨 DIAGNOSTIC CRITIQUE - Problème de Statut Persistant



Ce test vise à identifier pourquoi un nouvel envoi passe ENCORE en "Action requise"

malgré la correction précédente.

"""


import sys

import os


sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))


def diagnostic_critique():
    """Diagnostic approfondi du problème persistant"""

    print("🚨 DIAGNOSTIC CRITIQUE - STATUT PERSISTANT")

    print("=" * 60)

    try:

        from PyQt5.QtWidgets import QApplication

        import main_app

        from datetime import datetime, timezone, timedelta

        # Application Qt

        app = QApplication.instance() or QApplication([])

        # Mock Firebase

        class MockFirebaseManager:

            def get_all_envois(self):

                return ([], [])

            def get_users(self):

                return []

            def check_login(self, username, password):

                return True, 1

        fb = MockFirebaseManager()

        main_window = main_app.MainWindow(fb, 1, "test_user")

        print("📊 TEST AVEC DONNÉES EXACTES DE CRÉATION:")

        print("-" * 50)

        # Simuler EXACTEMENT ce qui se passe lors de _create_envoi

        # Données comme dans le payload ligne 2579-2596

        now = datetime.now(timezone.utc)

        eta = now + timedelta(days=2)  # Dans le futur

        # Headers réels du système

        headers = [
            "id",
            "type_envoi",
            "description",
            "référence",
            "destinataire",
            "adresse",
            "date d'envoi",
            "statut",
            "qté prévue",
            "qté reçue",
            "écart",
            "délai (calculé)",
            "receptionnaire",
            "date de réception",
            "etat_recep",
            "commentaire_recep",
            "date prévue",
            "poids (kg)",
            "transporteur",
            "mode",
            "coût transport",
        ]

        idx = main_window._idx(headers)

        print("🔍 INDEX MAPPING GÉNÉRÉ:")

        for key, value in idx.items():

            print(f"   {key}: {value}")

        # Données du nouvel envoi EXACTEMENT comme créées

        nouvel_envoi = [
            "env_nouveau_123",  # 0: id
            "Matériel",  # 1: type_envoi
            "Test diagnostic",  # 2: description
            "REF-DIAG-001",  # 3: référence
            "Client Diagnostic",  # 4: destinataire
            "Adresse Test",  # 5: adresse
            now.isoformat(),  # 6: date d'envoi
            "En attente",  # 7: statut (défini à la création)
            100.0,  # 8: qté prévue
            0,  # 9: qté reçue (NOUVEAU = 0)
            100.0,  # 10: écart (= qté prévue car pas reçu)
            "",  # 11: délai calculé
            "",  # 12: receptionnaire (VIDE)
            "",  # 13: date de réception (VIDE)
            "",  # 14: etat_recep (VIDE)
            "",  # 15: commentaire_recep
            eta.isoformat(),  # 16: date prévue
            50.0,  # 17: poids kg
            "Transport Test",  # 18: transporteur
            "Route",  # 19: mode
            150.0,  # 20: coût transport
        ]

        print("\n📋 DONNÉES DU NOUVEL ENVOI:")

        for i, (header, value) in enumerate(zip(headers, nouvel_envoi)):

            marker = " ⚠️ " if i in [9, 13, 14] else "    "

            print(f"{marker}{i:2d}: {header:20} = '{value}'")

        print("\n🧮 ÉTAPES DE CALCUL DÉTAILLÉES:")

        # Reproduire EXACTEMENT la logique de _calculate_official_status

        # avec debug complet

        # Extraction des données (ligne 4323-4341)

        print("\n1️⃣ EXTRACTION DES DONNÉES:")

        qte_recue = main_app.to_float(
            nouvel_envoi[idx["qrec"]] if idx["qrec"] < len(nouvel_envoi) else 0, 0
        )

        ecart = main_app.to_float(
            nouvel_envoi[idx["ecart"]] if idx["ecart"] < len(nouvel_envoi) else 0, 0
        )

        date_reception_effective = (
            nouvel_envoi[idx["date_recep"]]
            if idx["date_recep"] < len(nouvel_envoi)
            else ""
        )

        etat_reception = nouvel_envoi[15] if 15 < len(nouvel_envoi) else ""

        print(f"   qte_recue: {qte_recue}")

        print(f"   ecart: {ecart}")

        print(f"   date_reception_effective: '{date_reception_effective}'")

        print(f"   etat_reception: '{etat_reception}'")

        # Test de has_reception_data (ligne 4355)

        print("\n2️⃣ VÉRIFICATION has_reception_data:")

        has_reception_data = date_reception_effective or qte_recue > 0

        print(
            f"   date_reception_effective: '{date_reception_effective}' -> bool: {bool(date_reception_effective)}"
        )

        print(f"   qte_recue > 0: {qte_recue} > 0 = {qte_recue > 0}")

        print(f"   has_reception_data: {has_reception_data}")

        if has_reception_data:

            print("   ❌ PROBLÈME: has_reception_data est True mais devrait être False")

        else:

            print("   ✅ OK: has_reception_data est False comme attendu")

        # Test conditions Action requise

        print("\n3️⃣ TEST CONDITIONS ACTION REQUISE:")

        # Condition 1B (ligne 4363-4364)

        condition1B = ecart != 0 and qte_recue > 0

        print(
            f"   1B. Écart avec réception: ecart({ecart}) != 0 AND qte_recue({qte_recue}) > 0 = {condition1B}"
        )

        # Condition 1C (ligne 4366-4372)

        condition1C = etat_reception and etat_reception.lower() in [
            "endommagé",
            "incomplet",
            "non-conforme",
            "refusé",
        ]

        print(
            f"   1C. État non conforme: '{etat_reception}' in ['endommagé'...] = {condition1C}"
        )

        # Appel réel de la fonction

        print("\n4️⃣ APPEL FONCTION RÉELLE:")

        statut_calcule = main_window._calculate_official_status(nouvel_envoi, idx)

        print(f"   Statut calculé: '{statut_calcule}'")

        # DIAGNOSTIC FINAL

        print("\n🎯 DIAGNOSTIC FINAL:")

        if statut_calcule == "En attente":

            print("   ✅ SUCCÈS: Le nouvel envoi reste en 'En attente'")

            return True

        elif statut_calcule == "Action requise":

            print("   ❌ PROBLÈME PERSISTANT: Passe encore en 'Action requise'")

            print("   🔍 CAUSES POSSIBLES:")

            if has_reception_data:

                print("      - has_reception_data = True (devrait être False)")

                if date_reception_effective:

                    print(
                        f"        -> date_reception_effective non vide: '{date_reception_effective}'"
                    )

                if qte_recue > 0:

                    print(f"        -> qte_recue > 0: {qte_recue}")

            if condition1B:

                print("      - Condition écart déclenchée incorrectement")

            if condition1C:

                print("      - État de réception non conforme détecté")

            # Vérifier s'il y a une autre logique cachée

            print("   🔍 VÉRIFICATION EXHAUSTIVE DU CODE...")

            return False

        else:

            print(f"   ❓ STATUT INATTENDU: '{statut_calcule}'")

            return False

    except Exception as e:

        print(f"❌ Erreur lors du diagnostic: {e}")

        import traceback

        traceback.print_exc()

        return False


def main():

    success = diagnostic_critique()

    print("\n" + "=" * 60)

    if not success:

        print("🚨 PROBLÈME CONFIRMÉ - ACTION CORRECTIVE REQUISE")

        print("   Le problème de statut persiste malgré la correction précédente")

    else:

        print("✅ PROBLÈME RÉSOLU")

    return success


if __name__ == "__main__":

    main()
