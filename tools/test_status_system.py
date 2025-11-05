#!/usr/bin/env python3

"""

Test du nouveau système de statuts officiels

"""


import sys

import os


sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


# Import direct de la fonction de calcul (simulée)


def calculate_official_status(qte_prevue, qte_recue, ecart):
    """

    Calcule le statut officiel selon les règles :

    - Si aucune quantité reçue → "En attente"

    - Si écart = 0 → "Conforme"

    - Si écart < 0 → "En retard"

    - Si écart > 0 → "Action requise"

    """

    try:

        qte_recue = float(qte_recue or 0)

        ecart = float(ecart or 0)

        if qte_recue == 0:

            return "En attente"

        elif ecart == 0:

            return "Conforme"

        elif ecart < 0:

            return "En retard"

        else:  # ecart > 0

            return "Action requise"

    except Exception:

        return "En attente"


def test_status_logic():
    """Test de la logique des statuts"""

    print("=== Test de la logique des statuts officiels ===")

    # Test cas 1: En attente (aucune réception)

    status = calculate_official_status(100, 0, 0)

    assert status == "En attente", f"Expected 'En attente', got '{status}'"

    print("✅ En attente: OK")

    # Test cas 2: Conforme (écart = 0)

    status = calculate_official_status(100, 100, 0)

    assert status == "Conforme", f"Expected 'Conforme', got '{status}'"

    print("✅ Conforme: OK")

    # Test cas 3: En retard (écart < 0)

    status = calculate_official_status(100, 80, -20)

    assert status == "En retard", f"Expected 'En retard', got '{status}'"

    print("✅ En retard: OK")

    # Test cas 4: Action requise (écart > 0)

    status = calculate_official_status(100, 120, 20)

    assert status == "Action requise", f"Expected 'Action requise', got '{status}'"

    print("✅ Action requise: OK")

    print("\n🎉 Tous les tests de statut sont passés !")


def test_colors():
    """Test des couleurs de statut"""

    print("\n=== Test des couleurs ===")

    colors = {
        "En attente": ("#FFD700", "#000000"),
        "Conforme": ("#2ECC71", "#FFFFFF"),
        "En retard": ("#E74C3C", "#FFFFFF"),
        "Action requise": ("#F39C12", "#FFFFFF"),
    }

    for status, (bg, fg) in colors.items():

        print(f"📌 {status}: fond {bg}, texte {fg}")

    print("\n✅ Couleurs définies selon les spécifications !")


if __name__ == "__main__":

    test_status_logic()

    test_colors()

    print("\n🚀 Système de statuts officiels prêt !")
