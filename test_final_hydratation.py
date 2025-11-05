# -*- coding: utf-8 -*-

"""

Test final de validation des corrections d'hydratation

"""


import os

import sys

import uuid


# Ajouter le répertoire principal au path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_hydratation_finale():
    """Test final pour valider les corrections d'hydratation"""

    print("=" * 60)

    print("🎯 TEST FINAL: Validation des corrections d'hydratation")

    print("=" * 60)

    try:

        # 1. Test FirebaseManager (déjà validé comme fonctionnel)

        print("🔥 TEST FIREBASEMANAGER:")

        print("-" * 40)

        from main_app import FirebaseManager

        fb = FirebaseManager()

        print("✅ FirebaseManager initialisé")

        # Créer un envoi avec ID

        envoi_id = str(uuid.uuid4())

        test_payload = {
            "id": envoi_id,
            "type": "Pièces",
            "description": "Test final Firebase",
            "reference": "FINAL-FB-001",
            "quantite_prevue": 50,
            "quantite_receptionnee": 0,
            "ecart": 50,
            "expediteur": "admin",
            "destinataire": "Final Client",
            "adresse": "Final Street",
            "date_envoi": "2025-10-29",
            "statut": "En attente",
            "receptionnaire": "",
            "date_reception": "",
            "etat_recep": "",
            "commentaire_recep": "",
            "date_prevue": "2025-11-05",
            "poids_kg": 15.0,
            "transporteur": "Final Transport",
            "mode": "Route",
            "cout_transport": 100.0,
        }

        ok, err = fb.create_envoi(test_payload)

        if ok:

            print("✅ Envoi Firebase créé")

            # Test hydratation

            envoi_data = fb.get_envoi_by_id(envoi_id)

            if envoi_data:

                print("✅ get_envoi_by_id Firebase fonctionne")

                # Vérifier les champs critiques pour l'hydratation

                critical_fields = {
                    "id": envoi_data.get("id"),
                    "type": envoi_data.get("type"),
                    "quantite_prevue": envoi_data.get("quantite_prevue"),
                    "expediteur": envoi_data.get("expediteur"),
                    "destinataire": envoi_data.get("destinataire"),
                    "mode": envoi_data.get("mode"),
                }

                firebase_ok = True

                for field, value in critical_fields.items():

                    status = "✅" if value else "❌"

                    print(f"  {status} {field}: '{value}'")

                    if not value:

                        firebase_ok = False

                if firebase_ok:

                    print("🎉 FIREBASEMANAGER : SUCCÈS COMPLET")

                else:

                    print("❌ FIREBASEMANAGER : ÉCHEC")

            else:

                print("❌ get_envoi_by_id Firebase échoue")

        else:

            print(f"❌ Création Firebase échoue: {err}")

        # 2. Test LocalRepository (accès direct SQLite)

        print("\n💾 TEST LOCALREPOSITORY (SQLite direct):")

        print("-" * 40)

        from repository_local import LocalRepository

        repo = LocalRepository()

        print("✅ LocalRepository initialisé")

        # Créer un envoi dans SQLite directement

        sqlite_id = str(uuid.uuid4())

        sqlite_payload = test_payload.copy()

        sqlite_payload["id"] = sqlite_id

        sqlite_payload["description"] = "Test final SQLite direct"

        sqlite_payload["reference"] = "FINAL-SQLITE-001"

        ok, err = repo.create_envoi(sqlite_payload)

        if ok:

            print("✅ Envoi SQLite créé")

            # Test récupération directe

            envoi = repo.get_envoi_by_id(sqlite_id)

            if envoi:

                print("✅ get_envoi_by_id SQLite fonctionne")

                print(f"🔍 Type retourné: {type(envoi)}")

                # Convertir en dict si c'est un objet

                if hasattr(envoi, "__dict__"):

                    envoi_dict = envoi.__dict__

                elif hasattr(envoi, "_asdict"):

                    envoi_dict = envoi._asdict()

                else:

                    envoi_dict = envoi

                print(f"📋 Données récupérées: {type(envoi_dict)}")

                if isinstance(envoi_dict, dict):

                    critical_fields_sqlite = {
                        "id": envoi_dict.get("id"),
                        "type": envoi_dict.get("type"),
                        "quantite_prevue": envoi_dict.get("quantite_prevue"),
                        "expediteur": envoi_dict.get("expediteur"),
                        "destinataire": envoi_dict.get("destinataire"),
                        "mode": envoi_dict.get("mode"),
                    }

                    sqlite_ok = True

                    for field, value in critical_fields_sqlite.items():

                        status = "✅" if value else "❌"

                        print(f"  {status} {field}: '{value}'")

                        if not value:

                            sqlite_ok = False

                    if sqlite_ok:

                        print("🎉 LOCALREPOSITORY : SUCCÈS COMPLET")

                    else:

                        print("❌ LOCALREPOSITORY : ÉCHEC")

                else:

                    print(f"⚠️ Format de retour inattendu: {type(envoi_dict)}")

            else:

                print("❌ get_envoi_by_id SQLite échoue")

        else:

            print(f"❌ Création SQLite échoue: {err}")

        # 3. Résumé final

        print("\n" + "=" * 60)

        print("🏁 RÉSUMÉ FINAL DES CORRECTIONS D'HYDRATATION")

        print("=" * 60)

        if firebase_ok:

            print("✅ FirebaseManager.get_envoi_by_id : CORRIGÉ")

        else:

            print("❌ FirebaseManager.get_envoi_by_id : PROBLÈME RESTE")

        if "sqlite_ok" in locals() and sqlite_ok:

            print("✅ LocalRepository.get_envoi_by_id : OK")

        else:

            print("❌ LocalRepository.get_envoi_by_id : À VÉRIFIER")

        print("\n🎯 NEXT: Test de l'hydratation complète via l'interface utilisateur")

    except Exception as e:

        print(f"❌ ERREUR durant le test final: {e}")

        import traceback

        traceback.print_exc()


if __name__ == "__main__":

    test_hydratation_finale()
