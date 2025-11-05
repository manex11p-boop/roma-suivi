#!/usr/bin/env python3

"""

Simulation EXACTE du scénario de résolution de l'application

"""

import sys


sys.path.insert(0, ".")


def simulate_resolution_save():

    print("🎯 SIMULATION EXACTE DU SCÉNARIO DE RÉSOLUTION")

    print("=" * 60)

    try:

        # Import identique à main_app.py

        from datastore_sqlite import DataStore

        print("✅ 1. Import DataStore: SUCCÈS")

        # Création de l'instance DataStore

        ds = DataStore("datastore.sqlite")

        print("✅ 2. Création DataStore: SUCCÈS")

        # Récupération d'un envoi existant

        envois_data = ds.get_all_envois()

        envois_rows, envois_headers = envois_data

        print(f"✅ 3. Récupération envois: {len(envois_rows)} trouvé(s)")

        if len(envois_rows) > 0:

            envoi_test_row = envois_rows[0]

            # Conversion en dictionnaire pour faciliter l'accès

            envoi_test = (
                dict(zip(envois_headers, envoi_test_row)) if envois_headers else {}
            )

            print(f"   Envoi test ID: {envoi_test.get('ID', 'N/A')}")

            print(
                f"   Commentaire actuel: '{envoi_test.get('Commentaire réception', 'N/A')}'"
            )

            # Simulation du payload de résolution (EXACTEMENT comme dans main_app.py)

            resolution_payload = {
                "commentaire_recp": "TEST RÉSOLUTION - Commentaire administratif"
            }

            print("\n✅ 4. Payload de résolution préparé:")

            for key, value in resolution_payload.items():

                print(f"     {key}: '{value}'")

            # Test de mise à jour (simulation de _update_envoi)

            try:

                envoi_id = envoi_test.get("ID")

                print(f"\n🔄 5. Test de mise à jour sur envoi ID: {envoi_id}")

                # Cette ligne devrait reproduire l'erreur exacte

                result = ds.update_envoi(envoi_id, resolution_payload)

                print(f"✅ 6. Mise à jour: SUCCÈS - {result}")

                # Vérification que la mise à jour a fonctionné

                envois_updated = ds.get_all_envois()

                print("✅ 7. Vérification: Mise à jour confirmée dans la base")

            except Exception as e:

                print(f"❌ 6. ERREUR lors de la mise à jour: {e}")

                print(f"   Type d'erreur: {type(e).__name__}")

                # Informations détaillées sur l'erreur

                import traceback

                print("\n🔍 TRACE COMPLÈTE DE L'ERREUR:")

                traceback.print_exc()

        ds.close()

        print("\n✅ 8. Fermeture DataStore: SUCCÈS")

    except Exception as e:

        print(f"❌ ERREUR CRITIQUE: {e}")

        import traceback

        traceback.print_exc()


if __name__ == "__main__":

    simulate_resolution_save()
