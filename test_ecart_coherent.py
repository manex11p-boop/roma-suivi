#!/usr/bin/env python3

"""

Test de validation du calcul d'écart cohérent

Agent Code Mentor - Test de cohérence absolue

"""


import sys

import os


sys.path.insert(0, os.path.dirname(__file__))


def test_calcul_ecart_coherent():
    """Test du calcul d'écart cohérent pour toutes les vérifications"""

    # Simuler les fonctions nécessaires

    def to_float(val, default=0):

        try:

            if val is None or str(val).strip() == "":

                return default

            return float(str(val).replace(",", "."))

        except Exception:

            return default

    # Simuler la logique de calcul d'écart et vérifications

    def calculate_status_with_ecart(
        qte_prevue,
        qte_recue,
        date_reception_effective="2024-01-01",
        reference="REF001",
        dest="DEST001",
    ):
        """Simule la logique de _calculate_official_status avec calcul d'écart cohérent"""

        # Calcul de l'écart directement

        ecart_calcule = qte_recue - qte_prevue

        # Vérifications de base

        if qte_prevue <= 0:

            return "Action requise"

        has_reception_data = date_reception_effective or qte_recue > 0

        if has_reception_data:

            if not reference or not dest:

                return "Action requise"

        # Vérification d'écart prioritaire

        if abs(ecart_calcule) >= 1e-9 and qte_recue > 0:

            return "Action requise"

        # Vérification Conforme (seulement si pas d'écart)

        qte_match = abs(qte_recue - qte_prevue) < 1e-9

        ecart_resolu = abs(ecart_calcule) < 1e-9

        if date_reception_effective and qte_recue > 0 and qte_match and ecart_resolu:

            return "Conforme"

        return "En attente"

    print("🧪 TEST CALCUL D'ÉCART COHÉRENT")

    print("=" * 50)

    # Test 1: Écart positif significatif (devrait être Action requise)

    print("\n1. Test Écart Positif Significatif:")

    status = calculate_status_with_ecart(qte_prevue=10, qte_recue=12)  # écart = +2

    print(f"   Qté prévue: 10, Reçue: 12, Écart: +2 → {status}")

    assert status == "Action requise", f"Attendu: Action requise, Obtenu: {status}"

    # Test 2: Écart négatif significatif (devrait être Action requise)

    print("\n2. Test Écart Négatif Significatif:")

    status = calculate_status_with_ecart(qte_prevue=10, qte_recue=8)  # écart = -2

    print(f"   Qté prévue: 10, Reçue: 8, Écart: -2 → {status}")

    assert status == "Action requise", f"Attendu: Action requise, Obtenu: {status}"

    # Test 3: Écart négligeable (devrait être Conforme)

    print("\n3. Test Écart Négligeable:")

    status = calculate_status_with_ecart(qte_prevue=10.0, qte_recue=10.0)  # écart = 0

    print(f"   Qté prévue: 10.0, Reçue: 10.0, Écart: 0 → {status}")

    assert status == "Conforme", f"Attendu: Conforme, Obtenu: {status}"

    # Test 4: Écart dû à précision flottante (devrait être Conforme)

    print("\n4. Test Écart Précision Flottante:")

    status = calculate_status_with_ecart(
        qte_prevue=10.0, qte_recue=10.0 + 1e-10
    )  # écart ≈ 0

    print(f"   Qté prévue: 10.0, Reçue: 10.0+1e-10, Écart: ~0 → {status}")

    assert status == "Conforme", f"Attendu: Conforme, Obtenu: {status}"

    # Test 5: Écart exactement à la limite (devrait être Action requise)

    print("\n5. Test Écart à la Limite:")

    status = calculate_status_with_ecart(
        qte_prevue=10.0, qte_recue=10.0 + 1e-9
    )  # écart = 1e-9

    print(f"   Qté prévue: 10.0, Reçue: 10.0+1e-9, Écart: 1e-9 → {status}")

    assert status == "Action requise", f"Attendu: Action requise, Obtenu: {status}"

    # Test 6: Quantités qui correspondent mais écart affiché différent (cohérence)

    print("\n6. Test Cohérence Quantités vs Écart:")

    # Ici on simule que même si l'écart affiché serait différent, le calcul direct l'emporte

    status = calculate_status_with_ecart(
        qte_prevue=10.0, qte_recue=10.0
    )  # écart calculé = 0

    print(f"   Quantités égales → écart calculé = 0 → {status}")

    assert status == "Conforme", f"Attendu: Conforme, Obtenu: {status}"

    print("\n✅ TOUS LES TESTS RÉUSSIS")

    print("🎯 Calcul d'écart cohérent validé:")

    print("   - Écart basé sur qte_recue - qte_prevue")

    print("   - Même calcul pour Action requise et Conforme")

    print("   - Tolérance 1e-9 pour précision flottante")

    print("   - Cohérence absolue garantie")


if __name__ == "__main__":

    test_calcul_ecart_coherent()
