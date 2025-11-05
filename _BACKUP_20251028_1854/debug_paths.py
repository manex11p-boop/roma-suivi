#!/usr/bin/env python3

"""

Debug des chemins de base de données

"""


import sys

import os


sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


from src.data.local_repository import LocalRepository


def debug_db_path():
    """Debug chemin base de données"""

    print("Chemins testés pour roma.db:")

    for path in ["data/roma.db", "db/roma.db", "roma.db"]:

        exists = os.path.exists(path)

        print(f"  {path}: {'✅ EXISTS' if exists else '❌ NON'}")

    repo = LocalRepository()

    print(f"\nChemin utilisé par LocalRepository: {repo.db_path}")

    # Test avec chemin explicite

    print("\nTest avec chemin explicite...")

    repo_explicit = LocalRepository("roma.db")

    print(f"Chemin explicite: {repo_explicit.db_path}")

    envoi_data = {"ref": "PATH_TEST", "client": "Test Client"}

    try:

        envoi_id = repo_explicit.create_envoi(envoi_data)

        print(f"✅ Création réussie: {envoi_id}")

        # Vérification directe

        import sqlite3

        conn = sqlite3.connect("roma.db")

        cursor = conn.cursor()

        cursor.execute("SELECT id, ref FROM envois WHERE id = ?", (envoi_id,))

        result = cursor.fetchone()

        if result:

            print(f"✅ Trouvé en base: {result[0]} - {result[1]}")

        else:

            print("❌ Non trouvé en base")

        conn.close()

    except Exception as e:

        print(f"❌ Erreur: {e}")


if __name__ == "__main__":

    debug_db_path()
