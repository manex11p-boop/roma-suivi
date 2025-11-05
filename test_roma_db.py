#!/usr/bin/env python3

"""

Test final avec roma.db

"""

import sqlite3

import sys


def test_roma_db():

    print("🔍 TEST AVEC ROMA.DB")

    print("=" * 40)

    # 1. Vérifier la structure de roma.db

    try:

        conn = sqlite3.connect("roma.db")

        # Lister les tables

        cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")

        tables = [row[0] for row in cursor.fetchall()]

        print(f"📋 Tables disponibles: {tables}")

        if "envois" not in tables:

            print("❌ Pas de table 'envois' dans roma.db!")

            conn.close()

            return

        # Vérifier les colonnes

        cursor = conn.execute("PRAGMA table_info(envois)")

        columns = [row[1] for row in cursor.fetchall()]

        print(f"📋 Colonnes envois: {columns}")

        # Créer un envoi test proprement

        conn.execute("DELETE FROM envois WHERE id = 'ROMA_TEST'")

        # Insérer avec les colonnes disponibles

        if "updated_at" in columns:

            conn.execute(
                """

                INSERT INTO envois (id, reference, statut, updated_at)

                VALUES ('ROMA_TEST', 'REF_ROMA', 'En cours', datetime('now'))

            """
            )

        else:

            conn.execute(
                """

                INSERT INTO envois (id, reference, statut)

                VALUES ('ROMA_TEST', 'REF_ROMA', 'En cours')

            """
            )

        conn.commit()

        # Vérifier qu'il existe

        cursor = conn.execute("SELECT id, statut FROM envois WHERE id = 'ROMA_TEST'")

        row = cursor.fetchone()

        if row:

            print(f"✅ Envoi créé: ID={row[0]}, Statut={row[1]}")

        else:

            print("❌ Échec création envoi")

            conn.close()

            return

        conn.close()

        # 2. Tester avec LocalRepository

        print("\n🏭 TEST LOCAL REPOSITORY:")

        sys.path.insert(0, ".")

        from src.data.local_repository import LocalRepository

        repo = LocalRepository()

        print(f"   📁 DB path: {repo.db_path}")

        # Vérifier si le fichier existe

        import os

        if os.path.exists(repo.db_path):

            print("   ✅ Fichier DB existe")

        else:

            print("   ❌ Fichier DB n'existe pas!")

            return

        # Essayer la mise à jour

        updates = {"statut": "Test OK"}

        if "commentaire_recp" in columns:

            updates["commentaire_recp"] = "Test LocalRepository"

        result = repo.update_envoi("ROMA_TEST", updates)

        print(f"   📊 Résultat update: {result}")

        if result:

            # Vérifier la mise à jour

            conn = sqlite3.connect("roma.db")

            cursor = conn.execute("SELECT statut FROM envois WHERE id = 'ROMA_TEST'")

            row = cursor.fetchone()

            if row:

                print(f"   ✅ Statut mis à jour: {row[0]}")

            conn.close()

    except Exception as e:

        print(f"❌ ERREUR: {e}")

        import traceback

        traceback.print_exc()


if __name__ == "__main__":

    test_roma_db()
