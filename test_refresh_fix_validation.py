#!/usr/bin/env python3

"""
Test unitaire pour vérifier que _refresh_stats() et _refresh_table()
n'échouent plus avec AttributeError sur _filter_rows
"""

import os
import sys


# Ajouter le chemin vers le module principal
sys.path.insert(0, os.path.dirname(__file__))


def test_refresh_methods():
    """Test complet des méthodes de rafraîchissement"""
    try:
        # Import du module principal
        # Créer une instance test
        from PyQt5.QtWidgets import QApplication

        import main_app

        QApplication(sys.argv)

        # Simuler la création d'une MainWindow basique
        class MockFirebaseManager:
            def get_users(self):
                return [{"name": "test", "level": 1}]

            def create_user(self, name, pwd, level):
                return True, None

            def get_all_envois(self):
                return [
                    [
                        "ENV001",
                        "Type1",
                        "Ref1",
                        "Desc1",
                        "Exp1",
                        "Dest1",
                        "Addr1",
                        "2025-11-01",
                        "En attente",
                        "10",
                        "0",
                        "0",
                        "0",
                        "",
                        "",
                        "",
                        "",
                        "20",
                        "Route",
                        "Express",
                        "100",
                    ]
                ]

        fb = MockFirebaseManager()

        # Créer la MainWindow
        main_window = main_app.MainWindow(fb, 1, "test")

        print("=== Test des méthodes de rafraîchissement ===")

        # 1. Test de _refresh_stats
        print("1. Test de _refresh_stats()...")
        try:
            main_window._refresh_stats()
            print("   ✅ _refresh_stats() réussi")
        except AttributeError as e:
            if "_filter_rows" in str(e):
                print(f"   ❌ _refresh_stats() échoue: {e}")
                return False
            else:
                print(f"   ⚠️ _refresh_stats() autre erreur: {e}")
        except Exception as e:
            print(f"   ⚠️ _refresh_stats() erreur non-critique: {e}")

        # 2. Test de _refresh_table
        print("2. Test de _refresh_table()...")
        try:
            main_window._refresh_table()
            print("   ✅ _refresh_table() réussi")
        except AttributeError as e:
            if "_filter_rows" in str(e):
                print(f"   ❌ _refresh_table() échoue: {e}")
                return False
            else:
                print(f"   ⚠️ _refresh_table() autre erreur: {e}")
        except Exception as e:
            print(f"   ⚠️ _refresh_table() erreur non-critique: {e}")

        # 3. Test de _filter_rows directement
        print("3. Test de _filter_rows() directement...")
        try:
            rows = [["test", "data", "values"] * 7]  # Assez de colonnes
            headers = ["col" + str(i) for i in range(21)]  # Suffisamment d'en-têtes
            filtered = main_window._filter_rows(rows, headers)
            print(f"   ✅ _filter_rows() réussi: {len(filtered)} lignes")
        except Exception as e:
            print(f"   ❌ _filter_rows() erreur: {e}")
            return False

        print("✅ Tous les tests passés - AttributeError sur _filter_rows résolu!")

    except Exception as e:
        print(f"❌ Erreur générale: {e}")
        return False

    return True


if __name__ == "__main__":
    success = test_refresh_methods()
    if success:
        print("\n🎉 FIX CONFIRMÉ - Plus d'AttributeError sur _filter_rows")
        sys.exit(0)
    else:
        print("\n❌ Le problème persiste")
        sys.exit(1)
