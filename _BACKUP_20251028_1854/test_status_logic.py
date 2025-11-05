#!/usr/bin/env python3

# -*- coding: utf-8 -*-

"""

Test de vérification de la nouvelle logique des statuts

Teste que les statuts sont calculés correctement selon l'ordre de priorité

"""


import sys

import os

from datetime import datetime, timedelta


# Ajouter le répertoire parent au path

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


from main_app import MainWindow

from src.data.datastore_sqlite import DataStore


def test_status_logic():
    """Test pour vérifier la nouvelle logique des statuts"""

    print("=== TEST Nouvelle Logique des Statuts ===\n")

    # Simuler une instance MainWindow pour accéder aux méthodes

    class MockMainWindow(MainWindow):

        def __init__(self):

            # Initialiser seulement ce qu'il faut

            self._data_layer = DataStore()

            self.alert_cost_per_kg = 1000

    app_mock = MockMainWindow()

    # Test 1: Nouvel envoi (doit être "En attente")

    print("1. Test nouvel envoi (pas de réception):")

    envoi_nouveau = [
        "TEST-001",  # ID
        "Matériaux",  # Type
        "Test nouvel envoi",  # Description
        "Expéditeur A",  # Expéditeur
        "Destinataire B",  # Destinataire
        "Adresse test",  # Adresse
        datetime.now().isoformat(),  # Date d'envoi
        "En attente",  # Statut (sera recalculé)
        100,  # Quantité prévue
        0,  # Quantité reçue (pas encore)
        100,  # Écart
        "",  # Délai
        "",  # Réceptionnaire
        "",  # Date de réception (vide)
        "",  # Commentaire réception
        "",  # État réception (vide)
        (datetime.now() + timedelta(days=7)).isoformat(),  # Date prévue (future)
        50.0,  # Poids
        "Transport A",  # Transporteur
        "Route",  # Mode
        1000.0,  # Coût
    ]

    headers = [
        "ID",
        "Type",
        "Description",
        "Expéditeur",
        "Destinataire",
        "Adresse",
        "Date d'envoi",
        "Statut",
        "Quantité prévue",
        "Quantité réceptionnée",
        "Écart",
        "Délai (calculé)",
        "Réceptionnaire",
        "Date de réception",
        "Commentaire réception",
        "État réception",
        "Date prévue",
        "Poids (kg)",
        "Transporteur",
        "Mode",
        "Coût transport",
    ]

    idx = app_mock._idx(headers)

    status = app_mock._calculate_official_status(envoi_nouveau, idx)

    print(f"   Statut calculé: {status}")

    print("   ✓ Attendu: En attente" + (" ✓" if status == "En attente" else " ✗"))

    # Test 2: Envoi en retard (date prévue dépassée, pas de réception)

    print("\n2. Test envoi en retard:")

    envoi_retard = envoi_nouveau.copy()

    envoi_retard[16] = (
        datetime.now() - timedelta(days=2)
    ).isoformat()  # Date prévue passée

    status = app_mock._calculate_official_status(envoi_retard, idx)

    print(f"   Statut calculé: {status}")

    print("   ✓ Attendu: En retard" + (" ✓" if status == "En retard" else " ✗"))

    # Test 3: Envoi avec écart (action requise)

    print("\n3. Test envoi avec écart (action requise):")

    envoi_ecart = envoi_nouveau.copy()

    envoi_ecart[9] = 80  # Quantité reçue (80 au lieu de 100)

    envoi_ecart[10] = 20  # Écart (100 - 80)

    envoi_ecart[13] = datetime.now().isoformat()  # Date de réception

    status = app_mock._calculate_official_status(envoi_ecart, idx)

    print(f"   Statut calculé: {status}")

    print(
        "   ✓ Attendu: Action requise" + (" ✓" if status == "Action requise" else " ✗")
    )

    # Test 4: Envoi conforme (tout OK)

    print("\n4. Test envoi conforme:")

    envoi_conforme = envoi_nouveau.copy()

    envoi_conforme[9] = 100  # Quantité reçue = quantité prévue

    envoi_conforme[10] = 0  # Écart = 0

    envoi_conforme[13] = datetime.now().isoformat()  # Date de réception

    envoi_conforme[15] = "Conforme"  # État réception

    status = app_mock._calculate_official_status(envoi_conforme, idx)

    print(f"   Statut calculé: {status}")

    print("   ✓ Attendu: Conforme" + (" ✓" if status == "Conforme" else " ✗"))

    # Test 5: Envoi endommagé (action requise prioritaire)

    print("\n5. Test envoi endommagé (priorité action requise):")

    envoi_endommage = envoi_nouveau.copy()

    envoi_endommage[9] = 100  # Quantité reçue = quantité prévue

    envoi_endommage[10] = 0  # Écart = 0

    envoi_endommage[13] = datetime.now().isoformat()  # Date de réception

    envoi_endommage[15] = "Endommagé"  # État réception problématique

    status = app_mock._calculate_official_status(envoi_endommage, idx)

    print(f"   Statut calculé: {status}")

    print(
        "   ✓ Attendu: Action requise" + (" ✓" if status == "Action requise" else " ✗")
    )

    # Test des couleurs

    print("\n6. Test des couleurs:")

    for test_status in ["En attente", "En retard", "Action requise", "Conforme"]:

        bg_color, fg_color = app_mock._get_status_colors(test_status)

        print(f"   {test_status}: {bg_color} (fond) / {fg_color} (texte)")

    print("\n✓ Tests terminés!")


if __name__ == "__main__":

    test_status_logic()
