#!/usr/bin/env python3

"""Test simple de l'hydratation des formulaires."""


import sys

import sqlite3

from pathlib import Path


sys.path.insert(0, str(Path(__file__).parent))


def test_data_format():
    """Teste le format des données retournées par get_envoi_by_id"""

    # 1. Vérifier qu'il y a des données dans la base

    db_path = "data.db"

    if not Path(db_path).exists():

        print(f"❌ Base de données {db_path} n'existe pas")

        return

    conn = sqlite3.connect(db_path)

    cursor = conn.cursor()

    # Compter les envois

    cursor.execute("SELECT COUNT(*) FROM envois")

    count = cursor.fetchone()[0]

    print(f"✅ {count} envois dans la base")

    if count == 0:

        print("❌ Aucun envoi à tester")

        conn.close()

        return

    # Récupérer le premier envoi pour tester

    cursor.execute(
        "SELECT id, expediteur, destinataire, commentaire FROM envois LIMIT 1"
    )

    row = cursor.fetchone()

    test_id = row[0]

    print(f"✅ Test avec envoi ID: {test_id}")

    print(f"   Expéditeur: {row[1]}")

    print(f"   Destinataire: {row[2]}")

    print(f"   Commentaire: {row[3]}")

    conn.close()

    # 2. Créer une instance simplifiée pour tester get_envoi_by_id

    print("\n--- Test get_envoi_by_id ---")

    # Importer et créer une instance minimale de MainWindow

    from main_app import MainWindow

    from PyQt5.QtWidgets import QApplication

    # Créer l'application Qt (nécessaire même pour un test)

    app = QApplication.instance()

    if app is None:

        app = QApplication(sys.argv)

    try:

        # Créer la fenêtre principale

        main_window = MainWindow()

        # Tester la récupération des données

        envoi_data = main_window.get_envoi_by_id(test_id)

        if envoi_data is None:

            print(f"❌ get_envoi_by_id({test_id}) retourne None")

        else:

            print(f"✅ get_envoi_by_id({test_id}) retourne un dictionnaire:")

            print(f"   Type: {type(envoi_data)}")

            print(f"   Clés: {list(envoi_data.keys())}")

            print("   Valeurs principales:")

            for key in [
                "id",
                "expediteur",
                "destinataire",
                "commentaire",
                "date_envoi",
            ]:

                if key in envoi_data:

                    print(
                        f"     {key}: {envoi_data[key]} (type: {type(envoi_data[key])})"
                    )

            # Test spécifique pour les champs attendus dans _hydrate_form_with_data

            expected_fields = [
                "expediteur",
                "destinataire",
                "pays",
                "transporteur",
                "commentaire",
                "date_envoi",
                "nb_colis",
                "poids_kg",
                "valeur_eur",
                "reference",
                "recu",
            ]

            print("\n   Champs attendus pour l'hydratation:")

            missing_fields = []

            for field in expected_fields:

                if field in envoi_data:

                    print(f"     ✅ {field}: {envoi_data[field]}")

                else:

                    print(f"     ❌ {field}: MANQUANT")

                    missing_fields.append(field)

            if missing_fields:

                print(f"\n⚠️  Champs manquants: {missing_fields}")

            else:

                print("\n✅ Tous les champs attendus sont présents")

    except Exception as e:

        print(f"❌ Erreur lors du test: {e}")

        import traceback

        traceback.print_exc()


if __name__ == "__main__":

    test_data_format()
