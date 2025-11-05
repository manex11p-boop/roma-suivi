# -*- coding: utf-8 -*-

"""

Test complet via MainWindow pour accéder au SQLiteAdapter

"""


import os

import sys

import uuid


# Ajouter le répertoire principal au path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_mainwindow_sqlite():
    """Test SQLiteAdapter via MainWindow"""

    print("=" * 60)

    print("🔍 TEST: SQLiteAdapter via MainWindow")

    print("=" * 60)

    try:

        from PyQt5.QtWidgets import QApplication

        from main_app import MainWindow

        import sys

        # 1. Créer l'application Qt (nécessaire pour MainWindow)

        app = (
            QApplication(sys.argv)
            if not QApplication.instance()
            else QApplication.instance()
        )

        # 2. Créer MainWindow (ceci initialisera SQLiteAdapter)

        main_window = MainWindow()

        print("✅ MainWindow initialisé")

        # 3. Vérifier que _data_layer est SQLiteAdapter

        if hasattr(main_window, "_data_layer"):

            print(f"✅ _data_layer présent: {type(main_window._data_layer)}")

            sqlite_adapter = main_window._data_layer

        else:

            print("❌ _data_layer non trouvé")

            return

        # 4. Créer un envoi avec un ID généré

        envoi_id = str(uuid.uuid4())

        print(f"🆔 ID généré: {envoi_id}")

        test_payload = {
            "id": envoi_id,  # ✅ ID explicite
            "type": "Pièces",
            "description": "Test MainWindow SQLite",
            "reference": "MW-SQLITE-001",
            "quantite_prevue": 35,
            "quantite_receptionnee": 0,
            "ecart": 35,
            "expediteur": "admin",
            "destinataire": "MainWindow Client",
            "adresse": "789 MainWindow Street",
            "date_envoi": "2025-10-29",
            "statut": "En attente",
            "receptionnaire": "",
            "date_reception": "",
            "etat_recep": "",
            "commentaire_recep": "",
            "date_prevue": "2025-11-05",
            "poids_kg": 12.5,
            "transporteur": "MW Transport",
            "mode": "Air",
            "cout_transport": 120.0,
        }

        ok, err = sqlite_adapter.create_envoi(test_payload)

        if ok:

            print("✅ Envoi MainWindow SQLite créé")

        else:

            print(f"❌ Erreur création MainWindow: {err}")

            return

        # 5. Tester get_envoi_by_id avec l'ID généré

        print(f"\n🔄 Test MainWindow SQLiteAdapter.get_envoi_by_id('{envoi_id}')...")

        envoi_data = sqlite_adapter.get_envoi_by_id(envoi_id)

        if envoi_data:

            print("✅ MainWindow SQLiteAdapter récupération par ID fonctionne")

            print(f"🔑 Type de retour: {type(envoi_data)}")

            print(f"🔑 ID récupéré: '{envoi_data.get('id', 'MANQUANT')}'")

            print(f"🔑 Type: '{envoi_data.get('type', 'MANQUANT')}'")

            print(f"🔑 Quantité: '{envoi_data.get('quantite_prevue', 'MANQUANT')}'")

            print("\n🎨 SIMULATION D'HYDRATATION MainWindow SQLite:")

            hydration_fields = [
                "type",
                "quantite_prevue",
                "expediteur",
                "destinataire",
                "mode",
            ]

            for field in hydration_fields:

                value = envoi_data.get(field, "")

                status = "✅" if value else "❌"

                print(f"  {status} {field}: '{value}'")

            # 6. Test de mapping des colonnes

            print("\n🗂️  TOUTES LES COLONNES RÉCUPÉRÉES:")

            for key, value in envoi_data.items():

                print(f"    {key}: '{value}'")

        else:

            print("❌ MainWindow SQLiteAdapter récupération par ID échoue")

        # 7. Comparaison FirebaseManager vs SQLiteAdapter

        print("\n🔄 Comparaison FirebaseManager vs SQLiteAdapter...")

        # Test FirebaseManager

        firebase_data = main_window.get_envoi_by_id(envoi_id)  # Méthode sur MainWindow

        if firebase_data:

            print("✅ FirebaseManager aussi OK")

            print("🎯 SUCCÈS TOTAL : Les deux adapters fonctionnent!")

        else:

            print("❌ FirebaseManager échoue sur le même ID")

        # Quitter l'app

        app.quit()

    except Exception as e:

        print(f"❌ ERREUR durant le test MainWindow: {e}")

        import traceback

        traceback.print_exc()


if __name__ == "__main__":

    test_mainwindow_sqlite()
