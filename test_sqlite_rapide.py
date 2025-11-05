# -*- coding: utf-8 -*-

"""

Test rapide SQLiteAdapter via _data_layer

"""


import os

import sys

import uuid


# Ajouter le répertoire principal au path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_sqlite_rapide():
    """Test SQLiteAdapter rapidement via _data_layer simulé"""

    print("=" * 60)

    print("🔍 TEST RAPIDE: SQLiteAdapter corrections")

    print("=" * 60)

    try:

        # Import direct depuis src.data

        from src.data.local_repository import LocalRepository

        # Créer SQLiteAdapter simulé (même logique que dans MainWindow)

        class SQLiteAdapterTest:

            def __init__(self):

                self.repo = LocalRepository()

            def get_all_envois(self):

                # Headers uniformisés

                headers = [
                    "ID",
                    "Type",
                    "Référence",
                    "Description",
                    "Expéditeur",
                    "Destinataire",
                    "Adresse",
                    "Date envoi",
                    "Statut",
                    "Qté prévue",
                    "Qté réceptionnée",
                    "Écart",
                    "Réceptionnaire",
                    "Date réception",
                    "État réception",
                    "Commentaire réception",
                    "Date prévue",
                    "Date prévue",
                    "Poids (kg)",
                    "Transporteur",
                    "Mode",
                    "Coût transport",
                ]

                rows = self.repo.get_all_envois()

                return rows, headers

            def get_envoi_by_id(self, envoi_id):
                """Version corrigée avec header_to_db_mapping"""

                rows, headers = self.get_all_envois()

                # Mapping des headers français vers les noms de colonnes DB

                header_to_db_mapping = {
                    "ID": "id",
                    "Type": "type",
                    "Référence": "reference",
                    "Description": "description",
                    "Expéditeur": "expediteur",
                    "Destinataire": "destinataire",
                    "Adresse": "adresse",
                    "Date envoi": "date_envoi",
                    "Statut": "statut",
                    "Qté prévue": "quantite_prevue",
                    "Qté réceptionnée": "quantite_receptionnee",
                    "Écart": "ecart",
                    "Réceptionnaire": "receptionnaire",
                    "Date réception": "date_reception",
                    "État réception": "etat_recep",
                    "Commentaire réception": "commentaire_recep",
                    "Date prévue": "date_prevue",
                    "Poids (kg)": "poids_kg",
                    "Transporteur": "transporteur",
                    "Mode": "mode",
                    "Coût transport": "cout_transport",
                }

                # Trouver l'index de la colonne ID

                try:

                    id_index = headers.index("ID")

                except ValueError:

                    print(f"❌ Colonne 'ID' non trouvée dans headers: {headers}")

                    return None

                # Chercher la ligne avec l'ID correspondant

                for row in rows:

                    if len(row) > id_index and str(row[id_index]) == str(envoi_id):

                        # Construire le dictionnaire avec les noms de colonnes DB

                        result = {}

                        for i, header in enumerate(headers):

                            if i < len(row):

                                db_column_name = header_to_db_mapping.get(
                                    header, header.lower()
                                )

                                result[db_column_name] = row[i]

                        return result

                return None

            def create_envoi(self, payload):
                """Création d'envoi"""

                return self.repo.create_envoi(payload)

        # 1. Initialiser SQLiteAdapterTest

        sqlite_adapter = SQLiteAdapterTest()

        print("✅ SQLiteAdapterTest initialisé")

        # 2. Créer un envoi avec un ID généré

        envoi_id = str(uuid.uuid4())

        print(f"🆔 ID généré: {envoi_id}")

        test_payload = {
            "id": envoi_id,
            "type": "Pièces",
            "description": "Test SQLite Rapide",
            "reference": "SQLITE-RAPIDE-001",
            "quantite_prevue": 25,
            "quantite_receptionnee": 0,
            "ecart": 25,
            "expediteur": "admin",
            "destinataire": "SQLite Client",
            "adresse": "SQLite Street",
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

            print("✅ Envoi SQLite créé")

            # 3. Tester get_envoi_by_id

            envoi_data = sqlite_adapter.get_envoi_by_id(envoi_id)

            if envoi_data:

                print("✅ SQLiteAdapter get_envoi_by_id fonctionne")

                # Vérifier les champs critiques

                critical_fields = {
                    "id": envoi_data.get("id"),
                    "type": envoi_data.get("type"),
                    "quantite_prevue": envoi_data.get("quantite_prevue"),
                    "expediteur": envoi_data.get("expediteur"),
                    "destinataire": envoi_data.get("destinataire"),
                    "mode": envoi_data.get("mode"),
                }

                sqlite_ok = True

                for field, value in critical_fields.items():

                    status = "✅" if value else "❌"

                    print(f"  {status} {field}: '{value}'")

                    if not value:

                        sqlite_ok = False

                if sqlite_ok:

                    print("🎉 SQLITEADAPTER : SUCCÈS COMPLET")

                else:

                    print("❌ SQLITEADAPTER : ÉCHEC")

            else:

                print("❌ get_envoi_by_id échoue")

        else:

            print(f"❌ Création échoue: {err}")

    except Exception as e:

        print(f"❌ ERREUR durant le test: {e}")

        import traceback

        traceback.print_exc()


if __name__ == "__main__":

    test_sqlite_rapide()
