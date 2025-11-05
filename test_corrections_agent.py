#!/usr/bin/env python3

# -*- coding: utf-8 -*-

"""

Test de validation des corrections Agent Code Mentor

Vérifie que l'affichage des colonnes fonctionne correctement

"""


import sys

import os


# Configuration du path Agent Code Mentor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_corrections_agent_code_mentor():
    """Test de validation des corrections d'affichage"""

    print("🎯 AGENT CODE MENTOR - TEST DES CORRECTIONS")

    print("=" * 50)

    try:

        # Import des composants essentiels

        from main_app import safe_get_column, to_float, safe_numeric

        print("✅ Imports réussis")

        # Test de la fonction safe_get_column avec des données fictives

        test_data = {
            "Qté prévue": 100,
            "Qté reçue": 95,
            "Écart": -5,
            "Poids (kg)": 25.5,
            "Coût transport": 150.75,
        }

        # Mock headers pour simulate _idx()

        mock_headers = list(test_data.keys())

        mock_idx = {key: i for i, key in enumerate(mock_headers)}

        print("\n🧪 Test des fonctions de lecture sécurisée:")

        # Test safe_get_column

        qte_prev = safe_get_column(test_data, mock_idx, "Qté prévue", 0)

        qte_rec = safe_get_column(test_data, mock_idx, "Qté reçue", 0)

        ecart = safe_get_column(test_data, mock_idx, "Écart", 0)

        print(f"  • Qté prévue: {qte_prev} (attendu: 100)")

        print(f"  • Qté reçue: {qte_rec} (attendu: 95)")

        print(f"  • Écart: {ecart} (attendu: -5)")

        # Test conversions de type

        qte_prev_float = to_float(qte_prev, 0)

        qte_rec_float = to_float(qte_rec, 0)

        ecart_numeric = safe_numeric(ecart, 0.0)

        print("\n🔢 Test des conversions de type:")

        print(
            f"  • to_float(qte_prévue): {qte_prev_float} (type: {type(qte_prev_float)})"
        )

        print(f"  • to_float(qte_reçue): {qte_rec_float} (type: {type(qte_rec_float)})")

        print(f"  • safe_numeric(écart): {ecart_numeric} (type: {type(ecart_numeric)})")

        # Validation

        success = (
            qte_prev == 100
            and qte_rec == 95
            and ecart == -5
            and isinstance(qte_prev_float, (int, float))
            and isinstance(qte_rec_float, (int, float))
            and isinstance(ecart_numeric, (int, float))
        )

        if success:

            print("\n✅ TOUTES LES CORRECTIONS FONCTIONNENT CORRECTEMENT!")

            print("✅ L'affichage des colonnes devrait maintenant être correct")

        else:

            print("\n❌ Des problèmes persistent dans les corrections")

        return success

    except Exception as e:

        print(f"\n❌ Erreur lors du test: {e}")

        import traceback

        traceback.print_exc()

        return False


if __name__ == "__main__":

    success = test_corrections_agent_code_mentor()

    print("\n" + "=" * 50)

    if success:

        print("🎉 RÉSULTAT: Corrections Agent Code Mentor validées!")

        print("💡 Vous pouvez maintenant utiliser l'interface normalement")

    else:

        print("💥 RÉSULTAT: Des ajustements supplémentaires sont nécessaires")
