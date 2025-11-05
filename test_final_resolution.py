#!/usr/bin/env python3

"""

Test final de résolution avec gestion correcte des transactions

"""

import sqlite3

import sys


def test_final_resolution():

    print("🎯 TEST FINAL DE RÉSOLUTION")

    print("=" * 50)

    try:

        sys.path.insert(0, ".")

        from src.data.local_repository import LocalRepository

        # 1. Préparer un envoi valide dans la base

        conn = sqlite3.connect("datastore.sqlite")

        # Supprimer l'envoi test s'il existe déjà

        conn.execute("DELETE FROM envois WHERE id = 'TEST_FINAL'")

        # Créer un envoi test avec toutes les données nécessaires

        conn.execute(
            """

            INSERT INTO envois (

                id, reference, type_envoi, description, expediteur, destinataire,

                adresse, date_envoi, statut, updated_at

            ) VALUES (

                'TEST_FINAL', 'REF_FINAL', 'Colis', 'Test final résolution',

                'Expéditeur', 'Destinataire', 'Adresse', '2025-10-30',

                'En cours', datetime('now')

            )

        """
        )

        conn.commit()

        conn.close()

        print("✅ Envoi test créé avec ID: TEST_FINAL")

        # 2. Tester la résolution avec le LocalRepository

        repo = LocalRepository()

        resolution_data = {
            "statut": "Conforme",
            "commentaire_recp": "RÉSOLUTION ADMINISTRATIVE - Test final",
            "date_reception": "2025-10-30 15:45:00",
            "updated_at": "2025-10-30 15:45:00",
        }

        print(f"📦 Données de résolution: {resolution_data}")

        # Exécuter la mise à jour

        print("\n🔄 Exécution de update_envoi('TEST_FINAL', data)...")

        success = repo.update_envoi("TEST_FINAL", resolution_data)

        if success:

            print("✅ SUCCÈS - Résolution sauvegardée!")

            # Vérifier les données sauvegardées

            conn = sqlite3.connect("datastore.sqlite")

            cursor = conn.execute(
                """

                SELECT statut, commentaire_recp, date_reception, updated_at

                FROM envois WHERE id = 'TEST_FINAL'

            """
            )

            row = cursor.fetchone()

            if row:

                print("\n📄 Données vérifiées:")

                print(f"   Statut: {row[0]}")

                print(f"   Commentaire: {row[1]}")

                print(f"   Date réception: {row[2]}")

                print(f"   Mis à jour: {row[3]}")

            conn.close()

        else:

            print("❌ ÉCHEC - La résolution a échoué")

    except Exception as e:

        print(f"❌ ERREUR: {e}")

        import traceback

        traceback.print_exc()

    print(f"\n{'='*50}")

    print("TEST FINAL TERMINÉ")


if __name__ == "__main__":

    test_final_resolution()
