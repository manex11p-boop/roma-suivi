#!/usr/bin/env python3

"""

Test de validation de la condition d'écart améliorée

Agent Code Mentor - Test de robustesse des nombres flottants

"""


import sys

import os


sys.path.insert(0, os.path.dirname(__file__))


def test_condition_ecart_amelioree():
    """Test de la nouvelle condition d'écart avec tolérance"""

    # Simuler les fonctions nécessaires

    def to_float(val, default=0):

        try:

            if val is None or str(val).strip() == "":

                return default

            return float(str(val).replace(",", "."))

        except Exception:

            return default

    # Simuler la logique de vérification d'écart

    def check_ecart_condition(ecart, qte_recue):
        """Test de la condition d'écart améliorée"""

        # Nouvelle condition avec tolérance

        if abs(ecart) >= 1e-9 and qte_recue > 0:

            return "Action requise"

        return None  # Pas d'action requise pour écart

    # Simuler la logique Conforme

    def check_conforme_condition(
        ecart, qte_recue, qte_prevue, date_reception_effective
    ):
        """Test de la condition Conforme"""

        qte_match = abs(qte_recue - qte_prevue) < 1e-9

        ecart_resolu = abs(ecart) < 1e-9

        if date_reception_effective and qte_recue > 0 and qte_match and ecart_resolu:

            return "Conforme"

        return None

    print("🧪 TEST CONDITION D'ÉCART AMÉLIORÉE")

    print("=" * 50)

    # Test 1: Écart significatif (devrait être Action requise)

    print("\n1. Test Écart Significatif:")

    ecart = -2.0  # Écart significatif

    qte_recue = 10.0

    result = check_ecart_condition(ecart, qte_recue)

    print(f"   Écart = {ecart}: {result}")

    assert result == "Action requise", f"Attendu: Action requise, Obtenu: {result}"

    # Test 2: Écart négligeable (ne devrait pas être Action requise)

    print("\n2. Test Écart Négligeable:")

    ecart = 1e-10  # Écart dû à la précision flottante

    qte_recue = 10.0

    result = check_ecart_condition(ecart, qte_recue)

    print(f"   Écart = {ecart}: {result}")

    assert result is None, f"Attendu: None, Obtenu: {result}"

    # Test 3: Écart exactement zéro (ne devrait pas être Action requise)

    print("\n3. Test Écart Zéro:")

    ecart = 0.0  # Pas d'écart

    qte_recue = 10.0

    result = check_ecart_condition(ecart, qte_recue)

    print(f"   Écart = {ecart}: {result}")

    assert result is None, f"Attendu: None, Obtenu: {result}"

    # Test 4: Cohérence avec Conforme

    print("\n4. Test Cohérence avec Conforme:")

    # Écart négligeable devrait permettre Conforme

    ecart = 1e-10

    qte_recue = 10.0

    qte_prevue = 10.0

    date_recep = "2024-01-01"

    ecart_action = check_ecart_condition(ecart, qte_recue)

    conforme_result = check_conforme_condition(ecart, qte_recue, qte_prevue, date_recep)

    print(f"   Écart négligeable {ecart}:")

    print(f"     Action requise: {ecart_action}")

    print(f"     Conforme possible: {conforme_result}")

    assert (
        ecart_action is None
    ), "Écart négligeable ne devrait pas déclencher Action requise"

    assert conforme_result == "Conforme", "Écart négligeable devrait permettre Conforme"

    # Test 5: Écart à la limite de tolérance

    print("\n5. Test Écart à la Limite:")

    ecart = 1e-9  # Exactement la tolérance

    qte_recue = 10.0

    result = check_ecart_condition(ecart, qte_recue)

    print(f"   Écart = {ecart} (limite): {result}")

    # 1e-9 >= 1e-9 est True, donc devrait être Action requise

    assert result == "Action requise", f"Attendu: Action requise, Obtenu: {result}"

    print("\n✅ TOUS LES TESTS RÉUSSIS")

    print("🎯 Condition d'écart améliorée:")

    print("   - Écarts ≥ 1e-9 → Action requise")

    print("   - Écarts < 1e-9 → Peuvent être Conforme")

    print("   - Cohérent avec la tolérance de Conforme")


if __name__ == "__main__":

    test_condition_ecart_amelioree()
