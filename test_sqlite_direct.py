# -*- coding: utf-8 -*-

"""

Test avec SQLiteAdapter directement pour éviter les problèmes FirebaseManager

"""


import os

import sys

import uuid


# Ajouter le répertoire principal au path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_sqlite_adapter_direct():
    """Test avec SQLiteAdapter directement"""

    print("=" * 60)

    print("🔧 TEST: SQLiteAdapter en direct")

    print("=" * 60)

    try:

        from src.data.local_repository import LocalRepository

        # Créer SQLiteAdapter simulé (comme dans MainWindow)

        class SQLiteAdapterDirect:

            def __init__(self):

                self.repo = LocalRepository()

            def get_all_envois(self):
                """Headers uniformisés pour cohérence avec l'interface"""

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
                    "Poids (kg)",
                    "Transporteur",
                    "Mode",
                    "Coût transport",
                ]

                rows = self.repo.get_all_envois()

                return rows, headers

            def get_envoi_by_id(self, envoi_id):
                """Version corrigée - LocalRepository retourne des dictionnaires, pas des tuples"""

                # LocalRepository.get_all_envois() retourne une liste de dictionnaires

                envois_list = self.repo.get_all_envois()

                # Mapping DB vers Interface pour l'hydratation

                db_to_interface_mapping = {
                    "id": "id",
                    "type": "type",
                    "reference": "reference",
                    "description": "description",
                    "expediteur": "expediteur",
                    "destinataire": "destinataire",
                    "adresse": "adresse",
                    "date_envoi": "date_envoi",
                    "statut": "statut",
                    "qte_prevue": "quantite_prevue",  # DB → Interface
                    "qte_recue": "quantite_receptionnee",  # DB → Interface
                    "ecart": "ecart",
                    "receptionnaire": "receptionnaire",
                    "date_reception": "date_reception",
                    "etat_reception": "etat_recep",  # DB → Interface
                    "commentaire_reception": "commentaire_recep",  # DB → Interface
                    "date_prevue": "date_prevue",
                    "poids_kg": "poids_kg",
                    "transporteur": "transporteur",
                    "mode_transport": "mode",  # DB → Interface
                    "cout_transport": "cout_transport",
                }

                # Chercher l'envoi avec l'ID correspondant

                for envoi in envois_list:

                    if str(envoi.get("id", "")) == str(envoi_id):

                        # Convertir de DB vers Interface

                        result = {}

                        for db_key, interface_key in db_to_interface_mapping.items():

                            if db_key in envoi:

                                result[interface_key] = envoi[db_key]

                        print("🔄 Envoi trouvé, conversion DB → Interface:")

                        for db_key, interface_key in [
                            ("qte_prevue", "quantite_prevue"),
                            ("mode_transport", "mode"),
                        ]:

                            if db_key in envoi:

                                print(f"   {db_key} → {interface_key}: {envoi[db_key]}")

                        return result

                return None

            def update_envoi(self, envoi_id, updates):
                """Version corrigée qui mappe interface vers DB"""

                # Mapping Interface vers DB pour la sauvegarde

                interface_to_db_mapping = {
                    "quantite_prevue": "qte_prevue",
                    "quantite_receptionnee": "qte_recue",
                    "etat_recep": "etat_reception",
                    "commentaire_recep": "commentaire_reception",
                    "mode": "mode_transport",
                    # Les autres restent identiques
                }

                # Convertir le payload

                db_updates = {}

                for key, value in updates.items():

                    db_key = interface_to_db_mapping.get(key, key)

                    db_updates[db_key] = value

                print("🔄 Conversion Interface → DB:")

                for interface_key, interface_value in updates.items():

                    db_key = interface_to_db_mapping.get(interface_key, interface_key)

                    print(f"   {interface_key} → {db_key}: {interface_value}")

                try:

                    success = self.repo.update_envoi(envoi_id, db_updates)

                    return success, "OK" if success else "Envoi non trouvé"

                except Exception as e:

                    return False, str(e)

            def create_envoi(self, payload):
                """Création avec mapping interface vers DB"""

                interface_to_db_mapping = {
                    "quantite_prevue": "qte_prevue",
                    "quantite_receptionnee": "qte_recue",
                    "etat_recep": "etat_reception",
                    "commentaire_recep": "commentaire_reception",
                    "mode": "mode_transport",
                }

                # Convertir le payload

                db_payload = {}

                for key, value in payload.items():

                    db_key = interface_to_db_mapping.get(key, key)

                    db_payload[db_key] = value

                try:

                    success = self.repo.create_envoi(db_payload)

                    return success, "OK" if success else "Échec création"

                except Exception as e:

                    return False, str(e)

        # 1. Test complet

        envoi_id = str(uuid.uuid4())

        print(f"🆔 ID de test: {envoi_id}")

        adapter = SQLiteAdapterDirect()

        # 2. Création avec noms interface

        print("\n📦 ÉTAPE 1: Création")

        print("-" * 30)

        initial_payload = {
            "id": envoi_id,
            "type": "Pièces",
            "description": "Test adapter direct",
            "reference": "ADAPT-001",
            "quantite_prevue": 10.0,  # Nom interface
            "quantite_receptionnee": 0.0,  # Nom interface
            "ecart": 10.0,
            "expediteur": "Test Admin",
            "destinataire": "Test Client",
            "adresse": "Test Address",
            "date_envoi": "2025-10-29",
            "statut": "En attente",
            "receptionnaire": "",
            "date_reception": "",
            "etat_recep": "",  # Nom interface
            "commentaire_recep": "",  # Nom interface
            "date_prevue": "2025-11-05",
            "poids_kg": 5.0,
            "transporteur": "Test Transport",
            "mode": "Route",  # Nom interface
            "cout_transport": 50.0,
        }

        ok, err = adapter.create_envoi(initial_payload)

        if ok:

            print("✅ Création réussie")

        else:

            print(f"❌ Création échouée: {err}")

            return

        # 3. Hydratation

        print("\n💧 ÉTAPE 2: Hydratation (get_envoi_by_id)")

        print("-" * 30)

        envoi_data = adapter.get_envoi_by_id(envoi_id)

        if envoi_data:

            print("✅ Hydratation réussie")

            critical_fields = [
                "id",
                "type",
                "quantite_prevue",
                "expediteur",
                "destinataire",
                "mode",
            ]

            for field in critical_fields:

                value = envoi_data.get(field, "MANQUANT")

                print(f"   {field}: '{value}'")

        else:

            print("❌ Hydratation échouée")

            return

        # 4. Modification

        print("\n🛠️  ÉTAPE 3: Modification")

        print("-" * 30)

        updates = {
            "type": "Documents",
            "quantite_prevue": 25.0,  # Nom interface
            "mode": "Mer",  # Nom interface
            "cout_transport": 75.0,
        }

        ok, err = adapter.update_envoi(envoi_id, updates)

        if ok:

            print("✅ Modification réussie")

        else:

            print(f"❌ Modification échouée: {err}")

            return

        # 5. Vérification finale

        print("\n🔍 ÉTAPE 4: Vérification")

        print("-" * 30)

        final_envoi = adapter.get_envoi_by_id(envoi_id)

        if final_envoi:

            print("✅ Vérification finale:")

            for field, expected in updates.items():

                actual = final_envoi.get(field)

                status = "✅" if str(actual) == str(expected) else "❌"

                print(f"   {status} {field}: {actual}")

            print("\n🎉 TEST SQLiteAdapter DIRECT: COMPLET")

        else:

            print("❌ Vérification finale échouée")

    except Exception as e:

        print(f"❌ ERREUR: {e}")

        import traceback

        traceback.print_exc()


if __name__ == "__main__":

    test_sqlite_adapter_direct()
