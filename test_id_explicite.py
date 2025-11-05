# -*- coding: utf-8 -*-

"""

Test spécifique du problème d'ID vide lors de la création d'envoi

"""


import os

import sys

import uuid


# Ajouter le répertoire principal au path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


import logging


# Configuration de logging détaillé

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)


def test_creation_avec_id():
    """Test de création d'envoi avec ID explicite"""

    print("=" * 60)

    print("🔍 TEST: Création envoi avec ID explicite")

    print("=" * 60)

    try:

        from main_app import FirebaseManager

        # 1. Initialiser FirebaseManager

        fb = FirebaseManager()

        print("✅ FirebaseManager initialisé")

        # 2. Créer un envoi avec un ID généré

        envoi_id = str(uuid.uuid4())

        print(f"🆔 ID généré: {envoi_id}")

        test_payload = {
            "id": envoi_id,  # ✅ ID explicite
            "type": "Pièces",
            "description": "Test ID explicite",
            "reference": "TEST-ID-001",
            "quantite_prevue": 15,
            "quantite_receptionnee": 0,
            "ecart": 15,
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
            "poids_kg": 6.5,
            "transporteur": "Test Transport",
            "mode": "Route",
            "cout_transport": 60.0,
        }

        ok, err = fb.create_envoi(test_payload)

        if ok:

            print("✅ Envoi avec ID explicite créé")

        else:

            print(f"❌ Erreur création: {err}")

            return

        # 3. Vérifier la récupération

        rows, headers = fb.get_all_envois()

        print(f"📊 Envois total: {len(rows)}")

        # 4. Tester get_envoi_by_id avec l'ID généré

        print(f"\n🔄 Test get_envoi_by_id('{envoi_id}')...")

        envoi_data = fb.get_envoi_by_id(envoi_id)

        if envoi_data:

            print("✅ Récupération par ID fonctionne")

            print(f"🔑 ID récupéré: '{envoi_data.get('id', 'MANQUANT')}'")

            print(f"🔑 Type: '{envoi_data.get('type', 'MANQUANT')}'")

            print(f"🔑 Quantité: '{envoi_data.get('quantite_prevue', 'MANQUANT')}'")

            print("\n🎨 SIMULATION D'HYDRATATION FINALE:")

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

            print("❌ Récupération par ID échoue")

        # 5. Vérifier dans la liste générale

        print("\n🔍 Recherche dans la liste générale...")

        found_in_list = False

        for i, row in enumerate(rows):

            # L'ID doit être dans la première colonne

            if len(row) > 0 and str(row[0]) == envoi_id:

                print(f"✅ Trouvé à la ligne {i}: {row}")

                found_in_list = True

                break

        if not found_in_list:

            print("❌ Pas trouvé dans la liste générale")

            print("🔍 Premières lignes disponibles:")

            for i, row in enumerate(rows[:3]):

                id_val = row[0] if len(row) > 0 else "VIDE"

                print(
                    f"  Ligne {i}: ID='{id_val}', Type='{row[1] if len(row) > 1 else 'VIDE'}'"
                )

    except Exception as e:

        print(f"❌ ERREUR durant le test: {e}")

        import traceback

        traceback.print_exc()


if __name__ == "__main__":

    test_creation_avec_id()
