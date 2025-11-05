#!/usr/bin/env python3

"""Test script to verify status calculation with official StatusService."""


import os

import sys




# Add the project root to sys.path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


from status_service import (
    StatusService,
    STATUT_EN_ATTENTE,
    STATUT_ACTION,
    STATUT_CONFORME,
)


def test_status_calculation():

    print("🔬 Test StatusService - Status Calculation")

    print("=" * 60)

    service = StatusService()

    # Test 1: New envoi (no reception) -> En attente

    envoi_new = {
        "admin_override": "",
        "etat_reception": "",
        "qte_prevue": 100.0,
        "qte_recue": None,
        "date_reception": "",
        "receptionnaire": "",
    }

    status1 = service.calculate(envoi_new)

    print(f"Test 1 - Envoi neuf: {status1} (attendu: {STATUT_EN_ATTENTE})")

    assert status1 == STATUT_EN_ATTENTE, f"Expected {STATUT_EN_ATTENTE}, got {status1}"

    # Test 2: Reception with gap -> Action requise

    envoi_gap = {
        "admin_override": "",
        "etat_reception": "Conforme",
        "qte_prevue": 100.0,
        "qte_recue": 85.0,  # Gap of 15
        "date_reception": "2025-11-03 14:30:00",
        "receptionnaire": "Operator",
    }

    status2 = service.calculate(envoi_gap)

    print(f"Test 2 - Réception avec écart: {status2} (attendu: {STATUT_ACTION})")

    assert status2 == STATUT_ACTION, f"Expected {STATUT_ACTION}, got {status2}"

    # Test 3: Perfect reception -> Conforme

    envoi_perfect = {
        "admin_override": "",
        "etat_reception": "Conforme",
        "qte_prevue": 100.0,
        "qte_recue": 100.0,  # No gap
        "date_reception": "2025-11-03 14:30:00",
        "receptionnaire": "Operator",
    }

    status3 = service.calculate(envoi_perfect)

    print(f"Test 3 - Réception conforme: {status3} (attendu: {STATUT_CONFORME})")

    assert status3 == STATUT_CONFORME, f"Expected {STATUT_CONFORME}, got {status3}"

    # Test 4: Problem reception -> Action requise

    envoi_problem = {
        "admin_override": "",
        "etat_reception": "Endommagé",  # Problem state
        "qte_prevue": 100.0,
        "qte_recue": 100.0,
        "date_reception": "2025-11-03 14:30:00",
        "receptionnaire": "Operator",
    }

    status4 = service.calculate(envoi_problem)

    print(f"Test 4 - Réception avec problème: {status4} (attendu: {STATUT_ACTION})")

    assert status4 == STATUT_ACTION, f"Expected {STATUT_ACTION}, got {status4}"

    # Test 5: Admin override -> Conforme

    envoi_admin = {
        "admin_override": "conforme",
        "etat_reception": "Endommagé",  # Would normally be Action requise
        "qte_prevue": 100.0,
        "qte_recue": 50.0,  # Gap would normally be Action requise
        "date_reception": "2025-11-03 14:30:00",
        "receptionnaire": "Admin",
    }

    status5 = service.calculate(envoi_admin)

    print(f"Test 5 - Override admin: {status5} (attendu: {STATUT_CONFORME})")

    assert status5 == STATUT_CONFORME, f"Expected {STATUT_CONFORME}, got {status5}"

    print("\n✅ Tous les tests StatusService passent!")

    print("Les 3 statuts sont correctement calculés:")

    print(f"  🟠 {STATUT_EN_ATTENTE}: Nouveaux envois")

    print(f"  🔴 {STATUT_ACTION}: Problèmes/écarts")

    print(f"  🟢 {STATUT_CONFORME}: Réceptions conformes/admin override")


if __name__ == "__main__":

    test_status_calculation()
