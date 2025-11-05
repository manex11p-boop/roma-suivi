# -*- coding: utf-8 -*-

"""

Test SQLiteAdapter avec ID explicite

"""


import os

import sys

import uuid


# Ajouter le répertoire principal au path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_sqlite_avec_id():
    """Test SQLiteAdapter avec ID explicite"""

    print("=" * 60)

    print("🔍 TEST: SQLiteAdapter avec ID explicite")

    print("=" * 60)

    try:

        from main_app import SQLiteAdapter

        # 1. Initialiser SQLiteAdapter

        sqlite_adapter = SQLiteAdapter()

        print("✅ SQLiteAdapter initialisé")

        # 2. Créer un envoi avec un ID généré

        envoi_id = str(uuid.uuid4())

        print(f"🆔 ID généré: {envoi_id}")

        test_payload = {
            "id": envoi_id,  # ✅ ID explicite
            "type": "Pièces",
            "description": "Test SQLite ID explicite",
            "reference": "SQLITE-ID-001",
            "quantite_prevue": 25,
            "quantite_receptionnee": 0,
            "ecart": 25,
            "expediteur": "admin",
            "destinataire": "SQLite Client",
            "adresse": "456 SQLite Street",
            "date_envoi": "2025-10-29",
            "statut": "En attente",
            "receptionnaire": "",
            "date_reception": "",
            "etat_recep": "",
            "commentaire_recep": "",
            "date_prevue": "2025-11-05",
            "poids_kg": 8.5,
            "transporteur": "SQLite Transport",
            "mode": "Mer",
            "cout_transport": 80.0,
        }

        ok, err = sqlite_adapter.create_envoi(test_payload)

        if ok:

            print("✅ Envoi SQLite avec ID explicite créé")

        else:

            print(f"❌ Erreur création SQLite: {err}")

            return

        # 3. Tester get_envoi_by_id avec l'ID généré

        print(f"\n🔄 Test SQLiteAdapter.get_envoi_by_id('{envoi_id}')...")

        envoi_data = sqlite_adapter.get_envoi_by_id(envoi_id)

        if envoi_data:

            print("✅ SQLiteAdapter récupération par ID fonctionne")

            print(f"🔑 ID récupéré: '{envoi_data.get('id', 'MANQUANT')}'")

            print(f"🔑 Type: '{envoi_data.get('type', 'MANQUANT')}'")

            print(f"🔑 Quantité: '{envoi_data.get('quantite_prevue', 'MANQUANT')}'")

            print("\n🎨 SIMULATION D'HYDRATATION SQLite:")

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

        else:

            print("❌ SQLiteAdapter récupération par ID échoue")

        # 4. Vérifier dans la liste générale SQLite

        rows, headers = sqlite_adapter.get_all_envois()

        print(f"\n📊 SQLite - Envois total: {len(rows)}")

        print("🔍 Recherche dans la liste SQLite...")

        found_in_list = False

        for i, row in enumerate(rows):

            # L'ID doit être dans la première colonne

            if len(row) > 0 and str(row[0]) == envoi_id:

                print(f"✅ Trouvé à la ligne SQLite {i}: ID={row[0]}")

                found_in_list = True

                break

        if not found_in_list:

            print("❌ Pas trouvé dans la liste SQLite")

    except Exception as e:

        print(f"❌ ERREUR durant le test SQLite: {e}")

        import traceback

        traceback.print_exc()


if __name__ == "__main__":

    test_sqlite_avec_id()
