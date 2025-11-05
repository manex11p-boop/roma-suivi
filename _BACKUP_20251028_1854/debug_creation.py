#!/usr/bin/env python3

"""

Debug détaillé de la création d'envoi

"""


import sys

import os


sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


from src.data.local_repository import LocalRepository


def debug_creation():
    """Debug création d'envoi"""

    repo = LocalRepository()

    envoi_data = {
        "ref": "DEBUG_TEST",
        "client": "Debug Client",
        "type": "Debug",
        "description": "Debug test creation",
    }

    print("Données à créer:")

    for k, v in envoi_data.items():

        print(f"  {k}: {v}")

    try:

        print("\nCréation...")

        envoi_id = repo.create_envoi(envoi_data)

        print(f"✅ ID créé: {envoi_id}")

        print("\nVérification en base...")

        import sqlite3

        conn = sqlite3.connect("roma.db")

        cursor = conn.cursor()

        cursor.execute(
            "SELECT id, ref, reference, client, statut FROM envois WHERE id = ?",
            (envoi_id,),
        )

        result = cursor.fetchone()

        if result:

            print(
                f"✅ Trouvé en base: ID={result[0]}, Ref={result[1]}, Reference={result[2]}, Client={result[3]}, Statut={result[4]}"
            )

        else:

            print("❌ NON trouvé en base après création")

        conn.close()

        print("\nTest get_all_envois()...")

        envois = repo.get_all_envois()

        for envoi in envois[:3]:

            if envoi["id"] == envoi_id:

                print(f"✅ Trouvé via get_all_envois: {envoi['id']}")

                break

        else:

            print("❌ NON trouvé via get_all_envois")

    except Exception as e:

        print(f"❌ ERREUR: {e}")

        import traceback

        traceback.print_exc()


if __name__ == "__main__":

    debug_creation()
