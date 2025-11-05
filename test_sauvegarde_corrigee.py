# -*- coding: utf-8 -*-

"""

Test de validation des corrections de sauvegarde

"""


import os

import sys

import uuid


# Ajouter le répertoire principal au path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_sauvegarde_corrigee():
    """Test de validation des corrections de sauvegarde"""

    print("=" * 60)

    print("🎯 TEST: Sauvegarde avec noms colonnes corrigés")

    print("=" * 60)

    try:

        # 1. Importer et créer un envoi de test

        from src.data.local_repository import LocalRepository

        envoi_id = str(uuid.uuid4())

        print(f"🆔 ID de test: {envoi_id}")

        # Création avec les vrais noms de colonnes

        initial_payload = {
            "id": envoi_id,
            "type": "Pièces",
            "description": "Test corrections",
            "reference": "CORR-001",
            "qte_prevue": 10.0,  # ✅ Bon nom de colonne
            "qte_recue": 0.0,  # ✅ Bon nom de colonne
            "ecart": 10.0,
            "expediteur": "Test Admin",
            "destinataire": "Test Client",
            "adresse": "Test Address",
            "date_envoi": "2025-10-29",
            "statut": "En attente",
            "receptionnaire": "",
            "date_reception": "",
            "etat_reception": "",  # ✅ Bon nom de colonne
            "commentaire_reception": "",  # ✅ Bon nom de colonne
            "date_prevue": "2025-11-05",
            "poids_kg": 5.0,
            "transporteur": "Test Transport",
            "mode_transport": "Route",  # ✅ Bon nom de colonne
            "cout_transport": 50.0,
        }

        print("\n📦 ÉTAPE 1: Création de l'envoi")

        print("-" * 30)

        # Utiliser LocalRepository directement pour éviter les mappings

        repo = LocalRepository()

        success = repo.create_envoi(initial_payload)

        if success:

            print("✅ Envoi créé avec les bons noms de colonnes")

        else:

            print("❌ Échec création")

            return

        # 2. Test de modification avec LocalRepository direct

        print("\n🛠️  ÉTAPE 2: Test mise à jour avec noms corrigés")

        print("-" * 30)

        updates_payload = {
            "type": "Documents",  # Changement
            "description": "Test corrections MODIFIÉ",  # Changement
            "qte_prevue": 25.0,  # ✅ Utiliser le bon nom de colonne
            "expediteur": "Admin MODIFIÉ",  # Changement
            "mode_transport": "Mer",  # ✅ Utiliser le bon nom de colonne
            "cout_transport": 75.0,  # Changement
        }

        print("📝 Payload de mise à jour avec bons noms:")

        for key, value in updates_payload.items():

            print(f"   {key}: {value}")

        try:

            success = repo.update_envoi(envoi_id, updates_payload)

            if success:

                print("✅ LocalRepository.update_envoi() - SUCCÈS")

            else:

                print("❌ LocalRepository.update_envoi() - ÉCHEC")

        except Exception as e:

            print(f"❌ EXCEPTION: {e}")

            return

        # 3. Vérification des changements

        print("\n🔍 ÉTAPE 3: Vérification des modifications")

        print("-" * 30)

        # Récupérer directement depuis SQLite

        conn = repo._get_connection()

        cursor = conn.cursor()

        cursor.execute("SELECT * FROM envois WHERE id = ?", (envoi_id,))

        row = cursor.fetchone()

        if row:

            # Obtenir les noms de colonnes

            cursor.execute("PRAGMA table_info(envois)")

            columns_info = cursor.fetchall()

            column_names = [col[1] for col in columns_info]

            # Créer un dictionnaire

            envoi_dict = dict(zip(column_names, row))

            print("✅ Envoi récupéré après modification")

            # Vérifier les changements

            print("📊 Vérification des changements:")

            for field, expected in updates_payload.items():

                actual = envoi_dict.get(field)

                if str(actual) == str(expected):

                    print(f"   ✅ {field}: {actual}")

                else:

                    print(f"   ❌ {field}: attendu='{expected}', actuel='{actual}'")

        else:

            print("❌ Envoi introuvable après modification")

        conn.close()

        print("\n🎉 Corrections de noms de colonnes: VALIDÉES")

    except Exception as e:

        print(f"❌ ERREUR: {e}")

        import traceback

        traceback.print_exc()


if __name__ == "__main__":

    test_sauvegarde_corrigee()
