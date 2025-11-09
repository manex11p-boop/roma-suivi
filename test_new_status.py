#!/usr/bin/env python3
"""
Test script for the new _calculate_official_status function
"""

import sys


sys.path.append(".")


def safe_int(x, default=0):
    """Mock safe_int function for testing"""
    try:
        return int(x) if x is not None else default
    except (ValueError, TypeError):
        return default


def test_new_status_logic():
    """Test the new status calculation logic"""

    # Mock the MainWindow class with just the method we need
    class MockMainWindow:
        COL_STATUS = 8
        COL_ECART = 11

        def _calculate_official_status(self, row_data, idx):
            """
            Calcule le statut officiel basé sur les données de la ligne.
            Priorité: Action requise > En attente > Conforme
            """
            try:
                # Récupérer les valeurs nécessaires
                statut = str(row_data[idx.get("statut", self.COL_STATUS)]).lower()
                ecart = safe_int(row_data[idx.get("ecart", self.COL_ECART)], 0)

                # 1. Vérifier les conditions "Action requise" (priorité maximale)
                if "action" in statut or ecart < 0:
                    return "Action requise", "#FF4500", "#FFFFFF"  # Rouge foncé avec texte blanc

                # 2. Vérifier les conditions "En attente"
                if "attente" in statut or "retard" in statut or ecart > 0:
                    return "En attente", "#FF9506", "#FFFFFF"  # Orange avec texte blanc

                # 3. Par défaut ou si conforme
                if "clôturé" in statut or "conforme" in statut or ecart == 0:
                    return "Conforme", "#16A085", "#FFFFFF"  # Vert avec texte blanc

                # Statut par défaut si aucune condition n'est remplie
                return "En attente", "#FF9506", "#FFFFFF"

            except Exception:
                # En cas d'erreur, retourner un statut par défaut
                return "En attente", "#FF9506", "#FFFFFF"

    # Create test instance
    main_window = MockMainWindow()

    # Mock index dictionary
    idx = {"statut": 8, "ecart": 11}

    print("=== Test de la nouvelle logique de calcul de statut ===\n")

    # Test cases - Structure: [ID, Type, Ref, Desc, Exp, Dest, Addr, DateEnv, Statut, QtePrev, QteRec, Ecart, ...]
    test_cases = [
        # (row_data, expected_status, description)
        (
            [""] * 8 + ["action requise"] + [""] * 2 + [0],
            "Action requise",
            "Statut contient 'action'",
        ),
        ([""] * 8 + ["en attente"] + [""] * 2 + [0], "En attente", "Statut contient 'attente'"),
        ([""] * 8 + ["clôturé"] + [""] * 2 + [0], "Conforme", "Statut clôturé"),
        ([""] * 8 + ["conforme"] + [""] * 2 + [0], "Conforme", "Statut conforme"),
        (
            [""] * 8 + ["normal"] + [""] * 2 + [-5],
            "Action requise",
            "Écart négatif (priorité sur statut)",
        ),
        ([""] * 8 + ["normal"] + [""] * 2 + [3], "En attente", "Écart positif"),
        ([""] * 8 + ["normal"] + [""] * 2 + [0], "Conforme", "Écart zéro"),
        ([""] * 8 + ["en retard"] + [""] * 2 + [0], "En attente", "Statut en retard"),
    ]

    # Run tests
    passed = 0
    total = len(test_cases)

    for i, (row_data, expected, description) in enumerate(test_cases, 1):
        try:
            result_status, result_color, result_fg = main_window._calculate_official_status(
                row_data, idx
            )
            if result_status == expected:
                print(f"✅ Test {i}: PASS - {description}")
                print(f"   Résultat: {result_status} (couleur: {result_color})")
                passed += 1
            else:
                print(f"❌ Test {i}: FAIL - {description}")
                print(f"   Attendu: {expected}")
                print(f"   Obtenu: {result_status} (couleur: {result_color})")
            print()
        except Exception as e:
            print(f"❌ Test {i}: ERROR - {description}")
            print(f"   Exception: {e}")
            print()

    print(f"=== Résumé: {passed}/{total} tests réussis ===")

    if passed == total:
        print("🎉 Tous les tests sont passés! La logique de statut fonctionne correctement.")
    else:
        print("⚠️  Certains tests ont échoué. Vérification nécessaire.")


if __name__ == "__main__":
    test_new_status_logic()
