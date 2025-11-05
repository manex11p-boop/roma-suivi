#!/usr/bin/env python3

"""

Test exact du scénario de résolution pour reproduire l'erreur

"""

import sqlite3

import sys


def test_exact_resolution_scenario():

    print("🎯 TEST EXACT DU SCÉNARIO DE RÉSOLUTION")

    print("=" * 60)

    # 1. Créer un envoi test s'il n'existe pas

    print("\n1. PRÉPARATION - Création d'un envoi test:")

    try:

        conn = sqlite3.connect("datastore.sqlite")

        # Vérifier s'il y a des envois

        cursor = conn.execute("SELECT COUNT(*) FROM envois")

        count = cursor.fetchone()[0]

        print(f"   📊 Envois existants: {count}")

        if count == 0:

            # Créer un envoi test

            cursor = conn.execute(
                """

                INSERT INTO envois (

                    reference, type_envoi, description, expediteur, destinataire,

                    adresse, date_envoi, statut, updated_at

                ) VALUES (

                    'TEST_RESOLUTION', 'Colis', 'Test pour résolution',

                    'Expéditeur Test', 'Destinataire Test',

                    'Adresse Test', '2025-10-30', 'En cours', datetime('now')

                )

            """
            )

            conn.commit()

            print("   ✅ Envoi test créé")

        # Récupérer l'ID du premier envoi (ou en créer un avec ID valide)

        cursor = conn.execute(
            "SELECT id, reference FROM envois WHERE id IS NOT NULL LIMIT 1"
        )

        row = cursor.fetchone()

        if row and row[0] is not None:

            test_envoi_id = row[0]

            print(f"   📋 ID d'envoi test: {test_envoi_id} (Ref: {row[1]})")

        else:

            # Créer un envoi avec un ID valide

            cursor = conn.execute(
                """

                INSERT INTO envois (

                    id, reference, type_envoi, description, expediteur, destinataire,

                    adresse, date_envoi, statut, updated_at

                ) VALUES (

                    'TEST_ID_001', 'TEST_RESOLUTION', 'Colis', 'Test pour résolution avec ID valide',

                    'Expéditeur Test', 'Destinataire Test',

                    'Adresse Test', '2025-10-30', 'En cours', datetime('now')

                )

            """
            )

            conn.commit()

            test_envoi_id = "TEST_ID_001"

            print(f"   📋 Envoi créé avec ID valide: {test_envoi_id}")

        conn.close()

    except Exception as e:

        print(f"   ❌ Erreur préparation: {e}")

        return

    # 2. Simuler exactement le workflow de résolution

    print("\n2. SIMULATION DU WORKFLOW DE RÉSOLUTION:")

    try:

        sys.path.insert(0, ".")

        from src.data.local_repository import LocalRepository

        # Créer le repository comme dans l'application

        repo = LocalRepository()

        print("   ✅ LocalRepository créé")

        # Créer le payload exact de résolution (avec colonnes existantes)

        resolution_payload = {
            "statut": "Conforme",
            "commentaire_recp": "TEST RÉSOLUTION - Commentaire administratif",
            "date_reception": "2025-10-30 15:30:00",
            "updated_at": "2025-10-30 15:30:00",
        }

        print("   📦 Payload de résolution:")

        for key, value in resolution_payload.items():

            print(f"      {key}: '{value}'")

        # Exécuter la mise à jour EXACTEMENT comme l'application

        print(f"\n   🔄 Exécution de update_envoi({test_envoi_id}, payload)...")

        result = repo.update_envoi(str(test_envoi_id), resolution_payload)

        if result:

            print("   ✅ SUCCÈS - Résolution sauvegardée sans erreur!")

            # Vérifier le résultat

            conn = sqlite3.connect("datastore.sqlite")

            cursor = conn.execute(
                """

                SELECT statut, commentaire_recp, date_reception, updated_at

                FROM envois WHERE id = ?

            """,
                (test_envoi_id,),
            )

            row = cursor.fetchone()

            if row:

                print("   📄 Vérification des données sauvegardées:")

                print(f"      statut: '{row[0]}'")

                print(f"      commentaire_recp: '{row[1]}'")

                print(f"      date_reception: '{row[2]}'")

                print(f"      updated_at: '{row[3]}'")

            else:

                print("   ⚠️ Données non trouvées après sauvegarde")

            conn.close()

        else:

            print("   ❌ ÉCHEC - La résolution n'a pas été sauvegardée")

    except Exception as e:

        print(f"   ❌ ERREUR lors de la résolution: {e}")

        # Analyser l'erreur en détail

        import traceback

        print("\n   🔍 TRACE COMPLÈTE DE L'ERREUR:")

        traceback.print_exc()

        if "no such column" in str(e):

            print("\n   🎯 ERREUR 'no such column' DÉTECTÉE!")

            # Extraire le nom de colonne exact

            error_msg = str(e)

            if ":" in error_msg:

                column_name = error_msg.split(":")[-1].strip()

                print(f"   📍 Colonne problématique: '{column_name}'")

                # Vérifier si cette colonne existe réellement

                try:

                    conn = sqlite3.connect("datastore.sqlite")

                    cursor = conn.execute("PRAGMA table_info(envois)")

                    columns = [row[1] for row in cursor.fetchall()]

                    if column_name in columns:

                        print(f"   ✅ La colonne '{column_name}' EXISTE dans la base!")

                        print("   🤔 Le problème vient d'ailleurs...")

                    else:

                        print(
                            f"   ❌ La colonne '{column_name}' N'EXISTE PAS dans la base!"
                        )

                        print(f"   📋 Colonnes disponibles: {columns}")

                    conn.close()

                except Exception as e2:

                    print(f"   ❌ Erreur vérification colonne: {e2}")

    print(f"\n{'='*60}")

    print("TEST TERMINÉ")


if __name__ == "__main__":

    test_exact_resolution_scenario()
