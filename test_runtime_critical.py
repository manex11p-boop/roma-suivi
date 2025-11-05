#!/usr/bin/env python3

"""

Test critique pour identifier le problème exact avec commentaire_recp

"""

import sqlite3

import sys


def test_runtime_database():

    print("🔍 TEST CRITIQUE: Vérification de la base de données au runtime")

    print("=" * 60)

    # Test 1: Connexion directe à datastore.sqlite

    print("\n1. Test de connexion directe:")

    try:

        conn = sqlite3.connect("datastore.sqlite")

        cursor = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='envois'"
        )

        tables = cursor.fetchall()

        print(f"   Table 'envois' trouvée: {len(tables) > 0}")

        if len(tables) > 0:

            cursor = conn.execute("PRAGMA table_info(envois)")

            columns = {row[1]: row[2] for row in cursor.fetchall()}

            print(f"   Colonnes totales: {len(columns)}")

            print(f"   commentaire_recp présente: {'commentaire_recp' in columns}")

            if "commentaire_recp" in columns:

                print(f"   Type de commentaire_recp: {columns['commentaire_recp']}")

        conn.close()

    except Exception as e:

        print(f"   ❌ Erreur: {e}")

    # Test 2: Via datastore_sqlite.py

    print("\n2. Test via module datastore_sqlite:")

    try:

        sys.path.insert(0, ".")

        from datastore_sqlite import get_db_connection

        conn = get_db_connection()

        cursor = conn.execute("PRAGMA table_info(envois)")

        columns = {row[1]: row[2] for row in cursor.fetchall()}

        print(f"   Colonnes via get_db_connection(): {len(columns)}")

        print(f"   commentaire_recp présente: {'commentaire_recp' in columns}")

        # Test d'insertion de test

        try:

            cursor = conn.execute(
                """

                INSERT INTO envois (

                    id, ref, destinataire, expediteur, commentaire_recp

                ) VALUES (

                    'TEST_RECP', 'REF_TEST', 'Test Dest', 'Test Exp', 'Test Comment'

                )

            """
            )

            conn.commit()

            print("   ✅ INSERT avec commentaire_recp: SUCCÈS")

            # Nettoyage

            conn.execute("DELETE FROM envois WHERE id='TEST_RECP'")

            conn.commit()

        except Exception as e:

            print(f"   ❌ INSERT avec commentaire_recp: {e}")

        conn.close()

    except Exception as e:

        print(f"   ❌ Erreur module: {e}")

    # Test 3: Simulation du payload de résolution

    print("\n3. Test du payload de résolution:")

    try:

        conn = sqlite3.connect("datastore.sqlite")

        # Simulation du UPDATE utilisé dans l'application

        test_update = """

            UPDATE envois

            SET commentaire_recp = ?

            WHERE id = 'INEXISTANT_TEST'

        """

        cursor = conn.execute(test_update, ["Test commentaire résolution"])

        print("   ✅ UPDATE commentaire_recp: SUCCÈS (syntaxe SQL valide)")

        conn.close()

    except Exception as e:

        print(f"   ❌ UPDATE commentaire_recp: {e}")


if __name__ == "__main__":

    test_runtime_database()
