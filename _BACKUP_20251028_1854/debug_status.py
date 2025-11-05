#!/usr/bin/env python3

# -*- coding: utf-8 -*-

"""

Test de débogage pour la logique des statuts

"""


import sys

import os

import logging

from datetime import datetime, timedelta


# Configuration du logging pour voir les messages de debug

logging.basicConfig(level=logging.DEBUG, format="%(levelname)s: %(message)s")


# Ajouter le répertoire parent au path

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


from main_app import MainWindow, safe_get_column


def debug_status_calculation():
    """Test de débogage détaillé"""

    print("=== DEBUG Calcul des Statuts ===\n")

    # Simuler une instance MainWindow pour accéder aux méthodes

    class MockMainWindow(MainWindow):

        def __init__(self):

            # Initialiser seulement ce qu'il faut

            pass

    app_mock = MockMainWindow()

    # Headers typiques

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

    print("Index des colonnes:")

    for key, value in idx.items():

        print(f"  {key}: {value}")

    # Test simple avec un envoi en retard

    print("\nTest envoi en retard:")

    envoi_test = [
        "TEST-001",  # 0: ID
        "Matériaux",  # 1: Type
        "Test envoi retard",  # 2: Description
        "Exp A",  # 3: Expéditeur
        "Dest B",  # 4: Destinataire
        "Adresse test",  # 5: Adresse
        datetime.now().isoformat(),  # 6: Date d'envoi
        "En attente",  # 7: Statut
        100,  # 8: Quantité prévue
        0,  # 9: Quantité reçue
        100,  # 10: Écart
        "",  # 11: Délai
        "",  # 12: Réceptionnaire
        "",  # 13: Date de réception (vide)
        "",  # 14: Commentaire réception
        "",  # 15: État réception (vide)
        (datetime.now() - timedelta(days=2)).isoformat(),  # 16: Date prévue (passée)
        50.0,  # 17: Poids
        "Transport A",  # 18: Transporteur
        "Route",  # 19: Mode
        1000.0,  # 20: Coût
    ]

    print(f"Données envoi test: {len(envoi_test)} éléments")

    print(f"Date prévue: {envoi_test[16]}")

    print(f"Quantité reçue: {envoi_test[9]}")

    print(f"Écart: {envoi_test[10]}")

    # Tester les fonctions d'accès aux colonnes

    print("\nTest accès aux colonnes:")

    qte_recue = safe_get_column(envoi_test, idx, "Quantité réceptionnée", 0)

    date_prevue = safe_get_column(envoi_test, idx, "Date prévue", "")

    print(f"Quantité réceptionnée récupérée: {qte_recue}")

    print(f"Date prévue récupérée: {date_prevue}")

    # Test de is_overdue

    from main_app import is_overdue

    date_envoi = safe_get_column(envoi_test, idx, "Date d'envoi", "")

    overdue_result = is_overdue(date_envoi, date_prevue)

    print(f"is_overdue({date_envoi[:19]}, {date_prevue[:19]}): {overdue_result}")

    # Calculer le statut

    print("\nCalcul du statut:")

    status = app_mock._calculate_official_status(envoi_test, idx)

    print(f"Statut calculé: {status}")


if __name__ == "__main__":

    debug_status_calculation()
