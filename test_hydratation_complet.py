# -*- coding: utf-8 -*-

"""

Test complet du problème d'hydratation avec création d'envoi de test



Ce test :

1. Crée un envoi de test

2. Vérifie la récupération par get_envoi_by_id

3. Teste l'hydratation avec les vrais noms de colonnes

"""


import os

import sys


# Ajouter le répertoire principal au path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


import logging


# Configuration de logging détaillé

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)


def test_hydratation_complete():
    """Test complet du problème d'hydratation"""

    print("=" * 60)

    print("🔍 TEST: Hydratation complète avec créa d'envoi test")

    print("=" * 60)

    try:

        # Import direct des composants nécessaires

        from main_app import FirebaseManager, create_app

        # 1. Initialiser le système

        fb = FirebaseManager()

        print("✅ FirebaseManager initialisé")

        # 2. Créer un envoi de test s'il n'y en a pas

        rows, headers = fb.get_all_envois()

        print(f"📊 Envois existants: {len(rows)}")

        if len(rows) == 0:

            print("🏗️  Création d'un envoi de test...")

            test_payload = {
                "type": "Pièces",
                "description": "Test pour hydratation",
                "reference": "TEST-001",
                "quantite_prevue": 10,
                "quantite_receptionnee": 0,
                "ecart": 10,
                "expediteur": "admin",
                "destinataire": "Test Client",
                "adresse": "123 Test Street",
                "date_envoi": "2025-10-29",
                "statut": "En attente",
                "receptionnaire": "",
                "date_reception": "",
                "etat_recep": "",
                "commentaire_recep": "",
                "date_prevue": "2025-11-05",
                "poids_kg": 5.5,
                "transporteur": "Test Transport",
                "mode": "Route",
                "cout_transport": 50.0,
            }

            ok, err = fb.create_envoi(test_payload)

            if ok:

                print("✅ Envoi de test créé")

            else:

                print(f"❌ Erreur création envoi: {err}")

                return

        # 3. Re-récupérer les envois après création

        rows, headers = fb.get_all_envois()

        print(f"📊 Envois après création: {len(rows)}")

        print(f"📊 En-têtes tableau: {headers}")

        if not rows:

            print("❌ Aucun envoi disponible pour le test")

            return

        # 4. Prendre le premier envoi et récupérer son ID

        first_row = rows[0]

        idx = {header.lower(): i for i, header in enumerate(headers)}

        print(f"📊 Index mapping: {idx}")

        print(f"📊 Première ligne: {first_row}")

        # Récupérer l'ID (première colonne généralement)

        envoi_id = first_row[0]

        print(f"🎯 ID de test: {envoi_id}")

        # 5. Tester get_envoi_by_id avec FirebaseManager

        print(f"\n🔄 Test fb.get_envoi_by_id('{envoi_id}')...")

        envoi_data_fb = fb.get_envoi_by_id(envoi_id)

        if envoi_data_fb:

            print("✅ FirebaseManager.get_envoi_by_id() fonctionne")

            print(f"🔑 Clés FB: {list(envoi_data_fb.keys())}")

            # Test de quelques champs critiques

            print("\n🔍 Vérification des champs FirebaseManager:")

            critical_fields = [
                "type",
                "quantite_prevue",
                "expediteur",
                "destinataire",
                "mode",
            ]

            for field in critical_fields:

                value = envoi_data_fb.get(field, "❌ MANQUANT")

                print(f"  • {field}: '{value}'")

        else:

            print("❌ FirebaseManager.get_envoi_by_id() retourne None")

        # 6. Tester avec SQLiteAdapter (si en mode SQLite)

        print("\n🔄 Test du datastore SQLite...")

        # Simuler la création d'une MainWindow pour avoir accès au SQLiteAdapter

        app, main_window = create_app(datastore_type="sqlite")

        if main_window and hasattr(main_window, "_data_layer"):

            print("✅ SQLite data layer disponible")

            # Tester get_envoi_by_id du SQLiteAdapter

            envoi_data_sqlite = main_window._data_layer.get_envoi_by_id(envoi_id)

            if envoi_data_sqlite:

                print("✅ SQLiteAdapter.get_envoi_by_id() fonctionne")

                print(f"🔑 Clés SQLite: {list(envoi_data_sqlite.keys())}")

                print("\n🔍 Vérification des champs SQLiteAdapter:")

                critical_fields = [
                    "type",
                    "quantite_prevue",
                    "expediteur",
                    "destinataire",
                    "mode",
                ]

                for field in critical_fields:

                    value = envoi_data_sqlite.get(field, "❌ MANQUANT")

                    print(f"  • {field}: '{value}'")

                # COMPARAISON CRITIQUE

                print("\n🔍 COMPARAISON FB vs SQLite:")

                for field in critical_fields:

                    fb_val = envoi_data_fb.get(field, "ABSENT")

                    sqlite_val = envoi_data_sqlite.get(field, "ABSENT")

                    status = "✅" if fb_val == sqlite_val else "❌"

                    print(f"  {status} {field}: FB='{fb_val}' | SQLite='{sqlite_val}'")

                # DIAGNOSTIC HYDRATATION

                print("\n🎨 SIMULATION D'HYDRATATION avec données SQLite:")

                hydration_mapping = {
                    "Type envoi": envoi_data_sqlite.get("type", ""),
                    "Quantité prévue": envoi_data_sqlite.get("quantite_prevue", ""),
                    "Expéditeur": envoi_data_sqlite.get("expediteur", ""),
                    "Destinataire": envoi_data_sqlite.get("destinataire", ""),
                    "Mode transport": envoi_data_sqlite.get("mode", ""),
                }

                for label, value in hydration_mapping.items():

                    status = "✅" if value else "❌"

                    print(f"  {status} {label}: '{value}'")

            else:

                print("❌ SQLiteAdapter.get_envoi_by_id() retourne None")

            # Nettoyer

            if app:

                app.quit()

        else:

            print("❌ Impossible de créer SQLite data layer")

        print("\n🎯 DIAGNOSTIC COMPLET TERMINÉ")

    except Exception as e:

        print(f"❌ ERREUR durant le test: {e}")

        import traceback

        traceback.print_exc()


if __name__ == "__main__":

    test_hydratation_complete()
