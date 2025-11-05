#!/usr/bin/env python3

# -*- coding: utf-8 -*-

"""

Test complet de validation de la nouvelle logique des statuts

Selon l'ordre de priorité critique défini

"""


import sys

import os

from datetime import datetime, timedelta


# Ajouter le répertoire parent au path

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


from main_app import MainWindow


def test_complete_status_logic():
    """Test complet de la nouvelle logique des statuts"""

    print("=== TEST COMPLET - Logique des Statuts ===")

    print(
        "Ordre de priorité: 1.Action requise  2.En retard  3.En attente  4.Conforme\n"
    )

    # Simuler une instance MainWindow

    class MockMainWindow(MainWindow):

        def __init__(self):

            pass

    app_mock = MockMainWindow()

    # Headers standard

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

    # Fonction helper pour créer un envoi test

    def create_test_envoi(
        qte_prevue=100,
        qte_recue=0,
        ecart=None,
        date_reception="",
        etat_reception="",
        date_prevue_offset_days=7,
    ):

        if ecart is None:

            ecart = qte_prevue - qte_recue

        return [
            f"TEST-{datetime.now().microsecond}",  # ID
            "Matériaux",  # Type
            "Test envoi",  # Description
            "Exp A",  # Expéditeur
            "Dest B",  # Destinataire
            "Adresse test",  # Adresse
            datetime.now().isoformat(),  # Date d'envoi
            "Status",  # Statut (sera recalculé)
            qte_prevue,  # Quantité prévue
            qte_recue,  # Quantité reçue
            ecart,  # Écart
            "",  # Délai
            "Réceptionnaire" if date_reception else "",  # Réceptionnaire
            date_reception,  # Date de réception
            "",  # Commentaire réception
            etat_reception,  # État réception
            (
                datetime.now() + timedelta(days=date_prevue_offset_days)
            ).isoformat(),  # Date prévue
            50.0,  # Poids
            "Transport A",  # Transporteur
            "Route",  # Mode
            1000.0,  # Coût
        ]

    tests = [
        {
            "nom": "1. PRIORITÉ 1 - Action requise (écart quantité)",
            "envoi": create_test_envoi(
                qte_prevue=100, qte_recue=80, date_reception=datetime.now().isoformat()
            ),
            "attendu": "Action requise",
            "raison": "Écart de quantité (100 prévues, 80 reçues)",
        },
        {
            "nom": "2. PRIORITÉ 1 - Action requise (état endommagé)",
            "envoi": create_test_envoi(
                qte_prevue=100,
                qte_recue=100,
                date_reception=datetime.now().isoformat(),
                etat_reception="Endommagé",
            ),
            "attendu": "Action requise",
            "raison": "État réception: Endommagé",
        },
        {
            "nom": "3. PRIORITÉ 2 - En retard (date dépassée, pas de réception)",
            "envoi": create_test_envoi(date_prevue_offset_days=-2),
            "attendu": "En retard",
            "raison": "Date prévue dépassée, pas de réception",
        },
        {
            "nom": "4. PRIORITÉ 3 - En attente (nouvel envoi)",
            "envoi": create_test_envoi(),
            "attendu": "En attente",
            "raison": "Nouvel envoi, pas encore de réception",
        },
        {
            "nom": "5. PRIORITÉ 4 - Conforme (tout OK)",
            "envoi": create_test_envoi(
                qte_prevue=100,
                qte_recue=100,
                date_reception=datetime.now().isoformat(),
                etat_reception="Conforme",
            ),
            "attendu": "Conforme",
            "raison": "Quantités concordantes, réception effective, état conforme",
        },
        {
            "nom": "6. Test priorité: Action requise > En retard",
            "envoi": create_test_envoi(
                qte_prevue=100,
                qte_recue=80,
                date_reception=datetime.now().isoformat(),
                date_prevue_offset_days=-5,
            ),
            "attendu": "Action requise",
            "raison": "Écart + retard = Action requise prioritaire",
        },
    ]

    print("Tests de validation:")

    success_count = 0

    for i, test in enumerate(tests, 1):

        status = app_mock._calculate_official_status(test["envoi"], idx)

        success = status == test["attendu"]

        success_count += success

        print(f"\n{test['nom']}")

        print(f"   Raison: {test['raison']}")

        print(f"   Statut calculé: {status}")

        print(f"   Statut attendu: {test['attendu']}")

        print(f"   Résultat: {'✓ PASS' if success else '✗ FAIL'}")

        if not success:

            print(f"   ⚠️  ÉCHEC: attendu '{test['attendu']}', obtenu '{status}'")

    print("\n=== RÉSULTATS FINAUX ===")

    print(f"Tests réussis: {success_count}/{len(tests)}")

    print(f"Taux de réussite: {(success_count/len(tests)*100):.1f}%")

    if success_count == len(tests):

        print(
            "🎉 TOUS LES TESTS PASSENT ! La nouvelle logique des statuts est CORRECTE."
        )

    else:

        print("❌ CERTAINS TESTS ÉCHOUENT. Révision nécessaire.")

    # Test des couleurs

    print("\n=== COULEURS SELON SPÉCIFICATIONS ===")

    for test_status in ["Conforme", "En retard", "Action requise", "En attente"]:

        bg_color, fg_color = app_mock._get_status_colors(test_status)

        print(f"{test_status:15}: {bg_color} (fond) / {fg_color} (texte)")


if __name__ == "__main__":

    test_complete_status_logic()
