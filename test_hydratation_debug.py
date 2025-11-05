# -*- coding: utf-8 -*-

"""

Test de diagnostic du problème d'hydratation du formulaire d'édition



Ce test vérifie :

1. La récupération d'un envoi par ID via get_envoi_by_id()

2. La structure des données retournées

3. La simulation du processus d'hydratation

"""


import os

import sys


# Ajouter le répertoire principal au path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


from main_app import *

import logging


# Configuration de logging détaillé

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)


def test_data_layer_get_envoi_by_id():
    """Test de la récupération d'envoi par ID"""

    print("=" * 60)

    print("🔍 TEST: Diagnostic du problème d'hydratation")

    print("=" * 60)

    try:

        # 1. Initialiser le data layer (même mécanisme que main_app)

        fb = FirebaseManager()

        print("✅ FirebaseManager initialisé")

        # 2. Récupérer tous les envois pour avoir des IDs valides

        rows, headers = fb.get_all_envois()

        print(f"✅ Trouvé {len(rows)} envois dans la base")

        if not rows:

            print("❌ PROBLÈME: Aucun envoi en base pour le test")

            return

        # 3. Prendre le premier envoi comme échantillon

        first_row = rows[0]

        idx = {header.lower(): i for i, header in enumerate(headers)}

        print(f"\n📊 En-têtes disponibles: {headers}")

        print(f"📊 Index mapping: {idx}")

        # Récupérer l'ID du premier envoi

        envoi_id = None

        if "id" in idx:

            envoi_id = first_row[idx["id"]]

        else:

            # Essayer d'autres colonnes possibles pour l'ID

            for possible_id in [0, 1]:  # Premières colonnes souvent l'ID

                if possible_id < len(first_row):

                    envoi_id = first_row[possible_id]

                    print(f"🔍 ID potentiel trouvé à l'index {possible_id}: {envoi_id}")

                    break

        if not envoi_id:

            print("❌ PROBLÈME: Impossible de trouver l'ID de l'envoi")

            return

        print(f"\n🎯 Test avec envoi ID: {envoi_id}")

        print(f"🎯 Données brutes de l'envoi: {first_row}")

        # 4. Tester get_envoi_by_id()

        print(f"\n🔄 Appel de fb.get_envoi_by_id('{envoi_id}')...")

        envoi_data = fb.get_envoi_by_id(envoi_id)

        if envoi_data:

            print("✅ get_envoi_by_id() a retourné des données")

            print(f"📋 Clés disponibles: {list(envoi_data.keys())}")

            print(f"📋 Type de retour: {type(envoi_data)}")

            # Vérifier les champs critiques pour l'hydratation

            critical_fields = [
                "type",
                "description",
                "reference",
                "quantite_prevue",
                "expediteur",
                "destinataire",
                "adresse",
                "poids_kg",
                "transporteur",
                "mode",
                "cout_transport",
            ]

            print("\n🧪 Vérification des champs critiques:")

            for field in critical_fields:

                value = envoi_data.get(field, "❌ MANQUANT")

                print(f"  • {field}: '{value}'")

            # Simuler l'hydratation

            print("\n🎨 Simulation d'hydratation:")

            print(f"  • Type envoi: '{envoi_data.get('type', '')}'")

            print(f"  • Quantité prévue: '{envoi_data.get('quantite_prevue', '')}'")

            print(f"  • Expéditeur: '{envoi_data.get('expediteur', '')}'")

            print(f"  • Destinataire: '{envoi_data.get('destinataire', '')}'")

            print(f"  • Mode transport: '{envoi_data.get('mode', '')}'")

        else:

            print("❌ PROBLÈME: get_envoi_by_id() a retourné None ou vide")

            print("🔍 Vérification de l'implémentation de get_envoi_by_id...")

            # Vérifier si la méthode existe

            if hasattr(fb, "get_envoi_by_id"):

                print("✅ Méthode get_envoi_by_id existe")

            else:

                print("❌ PROBLÈME CRITIQUE: Méthode get_envoi_by_id n'existe pas!")

    except Exception as e:

        print(f"❌ ERREUR durant le test: {e}")

        import traceback

        traceback.print_exc()


def test_sqlite_adapter_get_envoi_by_id():
    """Test spécifique de l'adapter SQLite"""

    print("\n" + "=" * 60)

    print("🔍 TEST: SQLiteAdapter.get_envoi_by_id()")

    print("=" * 60)

    try:

        # Test direct de l'adapter SQLite

        from main_app import SQLiteAdapter

        adapter = SQLiteAdapter()

        rows, headers = adapter.get_all_envois()

        if not rows:

            print("❌ Aucun envoi dans SQLite")

            return

        # Prendre le premier ID

        first_row = rows[0]

        envoi_id = first_row[0]  # Première colonne généralement l'ID

        print(f"🎯 Test SQLite avec ID: {envoi_id}")

        # Test get_envoi_by_id

        if hasattr(adapter, "get_envoi_by_id"):

            envoi_data = adapter.get_envoi_by_id(envoi_id)

            print(f"✅ SQLiteAdapter.get_envoi_by_id retourné: {envoi_data}")

        else:

            print("❌ SQLiteAdapter n'a pas de méthode get_envoi_by_id")

    except Exception as e:

        print(f"❌ Erreur test SQLite: {e}")

        import traceback

        traceback.print_exc()


if __name__ == "__main__":

    test_data_layer_get_envoi_by_id()

    test_sqlite_adapter_get_envoi_by_id()

    print(
        "\n🎯 CONCLUSION: Vérifiez les logs ci-dessus pour identifier le problème d'hydratation"
    )
