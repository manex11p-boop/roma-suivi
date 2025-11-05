#!/usr/bin/env python3

"""

Test de résolution end-to-end avec l'application réelle

"""

import sys

import uuid


# Ajouter le répertoire principal au path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_end_to_end_complet():
    """Test complet du flux hydratation → modification → sauvegarde"""

    print("=" * 70)

    print("🎯 TEST END-TO-END: Hydratation → Modification → Sauvegarde")

    print("=" * 70)

    try:

        from main_app import FirebaseManager

        from src.data.local_repository import LocalRepository

        # 1. Créer un envoi avec les vrais noms DB

        envoi_id = str(uuid.uuid4())

        print(f"🆔 ID de test: {envoi_id}")

        # Création avec vrais noms DB

        repo = LocalRepository()

        initial_payload = {
            "id": envoi_id,
            "type": "Pièces",
            "description": "Test end-to-end",
            "reference": "E2E-001",
            "qte_prevue": 10.0,  # ✅ Vrai nom DB
            "qte_recue": 0.0,  # ✅ Vrai nom DB
            "ecart": 10.0,
            "expediteur": "Test Admin",
            "destinataire": "Test Client",
            "adresse": "Test Address",
            "date_envoi": "2025-10-29",
            "statut": "En attente",
            "receptionnaire": "",
            "date_reception": "",
            "etat_reception": "",
            "commentaire_reception": "",
            "date_prevue": "2025-11-05",
            "poids_kg": 5.0,
            "transporteur": "Test Transport",
            "mode_transport": "Route",  # ✅ Vrai nom DB
            "cout_transport": 50.0,
        }

        print("\n📦 ÉTAPE 1: Création de l'envoi")

        print("-" * 40)

        success = repo.create_envoi(initial_payload)

        if success:

            print("✅ Envoi créé")

        else:

            print("❌ Échec création")

            return

        # 2. Test hydratation via FirebaseManager

        print("\n💧 ÉTAPE 2: Test hydratation (get_envoi_by_id)")

        print("-" * 40)

        fb = FirebaseManager()

        envoi_data = fb.get_envoi_by_id(envoi_id)

        if envoi_data:

            print("✅ Hydratation réussie")

            # Vérifier les champs critiques pour l'hydratation

            critical_fields = [
                "id",
                "type",
                "quantite_prevue",
                "expediteur",
                "destinataire",
                "mode",
            ]

            hydration_ok = True

            print("🔍 Champs d'hydratation:")

            for field in critical_fields:

                value = envoi_data.get(field, "MANQUANT")

                if value and value != "MANQUANT":

                    print(f"   ✅ {field}: '{value}'")

                else:

                    print(f"   ❌ {field}: '{value}'")

                    hydration_ok = False

            if not hydration_ok:

                print("❌ Hydratation incomplète - STOP")

                return

        else:

            print("❌ Hydratation échouée - STOP")

            return

        # 3. Simuler modification via l'interface (comme _update_envoi)

        print("\n🛠️  ÉTAPE 3: Simulation modification interface")

        print("-" * 40)

        # Simuler les changements faits par l'utilisateur dans l'interface

        # Ces données viennent des champs du formulaire

        nouveaux_values = {
            "type": "Documents",  # Changé
            "description": "Test end-to-end MODIFIÉ",  # Changé
            "quantite_prevue": 25.0,  # Changé (nom interface)
            "expediteur": "Admin MODIFIÉ",  # Changé
            "mode": "Mer",  # Changé (nom interface)
            "cout_transport": 75.0,  # Changé
        }

        print("📝 Modifications simulées (noms interface):")

        for key, value in nouveaux_values.items():

            print(f"   {key}: {value}")

        # Simuler la conversion faite par _update_envoi (interface → DB)

        interface_to_db_mapping = {
            "quantite_prevue": "qte_prevue",
            "mode": "mode_transport",
            # Les autres restent identiques
        }

        # Convertir pour la DB

        db_payload = {}

        for key, value in nouveaux_values.items():

            db_key = interface_to_db_mapping.get(key, key)

            db_payload[db_key] = value

        print("\n📝 Payload converti pour DB:")

        for key, value in db_payload.items():

            print(f"   {key}: {value}")

        # 4. Sauvegarde via LocalRepository (comme SQLiteAdapter)

        print("\n💾 ÉTAPE 4: Sauvegarde")

        print("-" * 40)

        try:

            success = repo.update_envoi(envoi_id, db_payload)

            if success:

                print("✅ Sauvegarde réussie")

            else:

                print("❌ Sauvegarde échouée")

                return

        except Exception as e:

            print(f"❌ EXCEPTION sauvegarde: {e}")

            return

        # 5. Vérification finale

        print("\n🔍 ÉTAPE 5: Vérification finale")

        print("-" * 40)

        # Récupérer l'envoi mis à jour via l'interface

        updated_envoi = fb.get_envoi_by_id(envoi_id)

        if updated_envoi:

            print("✅ Récupération après modification réussie")

            print("📊 Vérification des changements:")

            for interface_key, expected_value in nouveaux_values.items():

                actual_value = updated_envoi.get(interface_key)

                if str(actual_value) == str(expected_value):

                    print(f"   ✅ {interface_key}: {actual_value}")

                else:

                    print(
                        f"   ❌ {interface_key}: attendu='{expected_value}', actuel='{actual_value}'"
                    )

            print("\n🎉 TEST END-TO-END: COMPLET")

        else:

            print("❌ Récupération finale échouée")

    except Exception as e:

        print(f"❌ ERREUR: {e}")

        import traceback

        traceback.print_exc()


if __name__ == "__main__":

    test_end_to_end_complet()
