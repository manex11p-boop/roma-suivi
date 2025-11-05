#!/usr/bin/env python3

# -*- coding: utf-8 -*-


"""

Test spécifique pour diagnostiquer le problème avec les nouveaux envois

"""


import sys

import os


sys.path.append(os.path.dirname(__file__))


from main_app import MainWindow

from PyQt5.QtWidgets import QApplication

import logging


def simulate_new_envoi_creation():
    """Simule la création d'un nouvel envoi et teste le statut"""

    print("🔍 TEST DIAGNOSTIC - NOUVEL ENVOI")

    print("=" * 50)

    # Créer l'application

    app = QApplication(sys.argv)

    try:

        # Initialiser MainWindow avec des valeurs par défaut

        from main_app import FirebaseManager

        fb = FirebaseManager()

        window = MainWindow(fb, level=1, username="test_user")

        window.charger_donnees()

        # Simuler les données d'un nouvel envoi

        envoi_data = [
            "ENV_NEW_001",  # 0: id
            "Matériel",  # 1: type_envoi
            "Description test",  # 2: description
            "REF-TEST-001",  # 3: référence (NON VIDE)
            "Client Test",  # 4: destinataire (NON VIDE)
            "Adresse test",  # 5: adresse
            "2025-10-28",  # 6: date d'envoi
            "En attente",  # 7: statut (initial)
            "100.0",  # 8: qté prévue (> 0)
            "0",  # 9: qté reçue (0 - pas de réception)
            "100.0",  # 10: écart
            "",  # 11: délai (calculé)
            "",  # 12: receptionnaire
            "",  # 13: date de réception (VIDE - pas de réception)
            "",  # 14: etat_recep (VIDE)
            "",  # 15: commentaire_recep
            "2025-10-30",  # 16: date prévue
            "50.0",  # 17: poids (kg)
            "Transporteur Test",  # 18: transporteur
            "Route",  # 19: mode
            "150.0",  # 20: coût transport
        ]

        print("📋 DONNÉES DU NOUVEL ENVOI:")

        for i, value in enumerate(envoi_data):

            print(f"   {i:2d}: {value}")

        # Obtenir l'index mapping

        idx = window._idx

        print("\n🔍 INDEX MAPPING:")

        for key, value in idx.items():

            print(f"   {key}: {value}")

        # Calculer le statut

        statut_calcule = window._calculate_official_status(envoi_data, idx)

        print("\n🎯 RÉSULTAT:")

        print(f"   Statut calculé: '{statut_calcule}'")

        print("   Attendu: 'En attente'")

        if statut_calcule == "En attente":

            print("   ✅ SUCCÈS: Le nouvel envoi a le bon statut")

        else:

            print("   ❌ ÉCHEC: Le nouvel envoi a un statut incorrect")

            # Diagnostics détaillés

            print("\n🔍 DIAGNOSTICS DÉTAILLÉS:")

            # Vérifier les champs critiques

            qte_prevue = float(envoi_data[8]) if envoi_data[8] else 0

            reference = str(envoi_data[3]).strip()

            destinataire = str(envoi_data[4]).strip()

            print(f"   Qté prévue: {qte_prevue} (> 0: {qte_prevue > 0})")

            print(f"   Référence: '{reference}' (non vide: {bool(reference)})")

            print(f"   Destinataire: '{destinataire}' (non vide: {bool(destinataire)})")

            # Vérifier les données de réception

            qte_recue = float(envoi_data[9]) if envoi_data[9] else 0

            date_reception = envoi_data[13]

            print(f"   Qté reçue: {qte_recue}")

            print(f"   Date réception: '{date_reception}'")

            print(f"   has_reception_data: {bool(date_reception) or qte_recue > 0}")

        app.quit()

        return statut_calcule == "En attente"

    except Exception as e:

        print(f"❌ Erreur: {e}")

        import traceback

        traceback.print_exc()

        app.quit()

        return False


if __name__ == "__main__":

    # Désactiver les logs pour un output plus propre

    logging.getLogger().setLevel(logging.ERROR)

    success = simulate_new_envoi_creation()

    print(f"\n{'='*50}")

    if success:

        print("🎉 DIAGNOSTIC: PROBLÈME RÉSOLU")

    else:

        print("🚨 DIAGNOSTIC: PROBLÈME PERSISTE")
