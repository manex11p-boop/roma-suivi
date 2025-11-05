# -*- coding: utf-8 -*-

"""

Test de diagnostic pour la sauvegarde des modifications d'envoi

"""


import os

import sys

import uuid


# Ajouter le répertoire principal au path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_diagnostic_sauvegarde():
    """Test de diagnostic du processus de sauvegarde complet"""

    print("=" * 70)

    print("🔧 DIAGNOSTIC: Processus de sauvegarde des modifications")

    print("=" * 70)

    try:

        # 1. Importer les composants nécessaires

        from src.data.local_repository import LocalRepository

        from main_app import FirebaseManager

        # 2. Créer un envoi de test

        envoi_id = str(uuid.uuid4())

        print(f"🆔 ID de test généré: {envoi_id}")

        # Payload de création initial

        initial_payload = {
            "id": envoi_id,
            "type": "Pièces",
            "description": "Test diagnostic sauvegarde",
            "reference": "DIAG-SAVE-001",
            "quantite_prevue": 10.0,
            "quantite_receptionnee": 0.0,
            "ecart": 10.0,
            "expediteur": "Test Admin",
            "destinataire": "Test Client",
            "adresse": "Test Address",
            "date_envoi": "2025-10-29",
            "statut": "En attente",
            "receptionnaire": "",
            "date_reception": "",
            "etat_recep": "",
            "commentaire_recep": "",
            "date_prevue": "2025-11-05",
            "poids_kg": 5.0,
            "transporteur": "Test Transport",
            "mode": "Route",
            "cout_transport": 50.0,
        }

        print("\n📦 ÉTAPE 1: Création de l'envoi initial")

        print("-" * 50)

        # Test via FirebaseManager (qui utilise SQLite en arrière-plan)

        fb = FirebaseManager()

        ok, err = fb.create_envoi(initial_payload)

        if ok:

            print("✅ Envoi initial créé avec succès")

        else:

            print(f"❌ Échec création: {err}")

            return

        # 3. Vérifier que l'envoi existe

        print("\n🔍 ÉTAPE 2: Vérification de l'existence de l'envoi")

        print("-" * 50)

        envoi_data = fb.get_envoi_by_id(envoi_id)

        if envoi_data:

            print("✅ Envoi trouvé après création")

            print(f"   📋 Type: {envoi_data.get('type')}")

            print(f"   📋 Quantité prévue: {envoi_data.get('quantite_prevue')}")

            print(f"   📋 Expéditeur: {envoi_data.get('expediteur')}")

        else:

            print("❌ Envoi introuvable après création - STOP")

            return

        # 4. Test de modification via LocalRepository direct

        print("\n🛠️ ÉTAPE 3: Test LocalRepository.update_envoi directement")

        print("-" * 50)

        repo = LocalRepository()

        # Payload de modification

        updates_payload = {
            "type": "Documents",  # Changement
            "description": "Test diagnostic sauvegarde MODIFIÉ",  # Changement
            "quantite_prevue": 25.0,  # Changement
            "expediteur": "Test Admin MODIFIÉ",  # Changement
            "transporteur": "Nouveau Transporteur",  # Changement
            "cout_transport": 75.0,  # Changement
        }

        print("📝 Payload de mise à jour:")

        for key, value in updates_payload.items():

            print(f"   {key}: {value} ({type(value).__name__})")

        # Test du update_envoi

        try:

            success = repo.update_envoi(envoi_id, updates_payload)

            if success:

                print("✅ LocalRepository.update_envoi() - SUCCÈS")

            else:

                print("❌ LocalRepository.update_envoi() - ÉCHEC")

        except Exception as e:

            print(f"❌ EXCEPTION dans LocalRepository.update_envoi(): {e}")

            import traceback

            traceback.print_exc()

        # 5. Vérifier les changements

        print("\n🔍 ÉTAPE 4: Vérification des modifications")

        print("-" * 50)

        # Récupérer l'envoi mis à jour

        updated_envoi = fb.get_envoi_by_id(envoi_id)

        if updated_envoi:

            print("✅ Envoi récupéré après modification")

            # Comparer les valeurs

            changes_detected = []

            unchanged_fields = []

            for field, expected_value in updates_payload.items():

                actual_value = updated_envoi.get(field)

                if str(actual_value) == str(expected_value):

                    changes_detected.append(f"✅ {field}: {actual_value}")

                else:

                    unchanged_fields.append(
                        f"❌ {field}: attendu='{expected_value}', actuel='{actual_value}'"
                    )

            print("\n📊 RÉSULTAT DES MODIFICATIONS:")

            if changes_detected:

                print("✅ Champs modifiés avec succès:")

                for change in changes_detected:

                    print(f"   {change}")

            if unchanged_fields:

                print("❌ Champs qui n'ont pas été modifiés:")

                for unchanged in unchanged_fields:

                    print(f"   {unchanged}")

            else:

                print("🎉 TOUTES les modifications ont été appliquées avec succès!")

        else:

            print("❌ Envoi introuvable après modification")

        # 6. Test via SQLiteAdapter (comme dans l'interface utilisateur)

        print("\n🔧 ÉTAPE 5: Test via SQLiteAdapter (simulation interface)")

        print("-" * 50)

        # Simuler SQLiteAdapter

        class SQLiteAdapterTest:

            def __init__(self):

                self.repo = LocalRepository()

            def update_envoi(self, envoi_id, updates):
                """Méthode update_envoi simulée du SQLiteAdapter"""

                try:

                    success = self.repo.update_envoi(envoi_id, updates)

                    return success, "OK" if success else "Envoi non trouvé"

                except Exception as e:

                    return False, str(e)

        sqlite_adapter = SQLiteAdapterTest()

        # Nouveau payload

        ui_updates = {
            "description": "Via SQLiteAdapter MODIFIÉ",
            "quantite_prevue": 99.0,
            "cout_transport": 150.0,
        }

        print("📝 Payload UI simulation:")

        for key, value in ui_updates.items():

            print(f"   {key}: {value}")

        ok, err = sqlite_adapter.update_envoi(envoi_id, ui_updates)

        if ok:

            print("✅ SQLiteAdapter.update_envoi() - SUCCÈS")

            # Vérifier les changements

            final_envoi = fb.get_envoi_by_id(envoi_id)

            if final_envoi:

                print("📊 Vérification finale:")

                for field, expected in ui_updates.items():

                    actual = final_envoi.get(field)

                    status = "✅" if str(actual) == str(expected) else "❌"

                    print(f"   {status} {field}: {actual}")

        else:

            print(f"❌ SQLiteAdapter.update_envoi() - ÉCHEC: {err}")

    except Exception as e:

        print(f"❌ ERREUR GÉNÉRALE: {e}")

        import traceback

        traceback.print_exc()


if __name__ == "__main__":

    test_diagnostic_sauvegarde()
