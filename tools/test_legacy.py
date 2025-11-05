#!/usr/bin/env python3

"""

Test rapide du repository legacy

"""


import sys

import os


sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


from repository_local import mark_envoi_received

from src.data.local_repository import LocalRepository


def test_legacy_repo():
    """Test du repository legacy"""

    try:

        # Utiliser LocalRepository pour obtenir les envois

        repo = LocalRepository()

        envois = repo.get_all_envois()

        print(f"[LEGACY] envois via LocalRepository: {len(envois)}")

        if envois:

            # Test de marquage via legacy (utilise reference, pas id)

            import sqlite3

            conn = sqlite3.connect("data/roma.db")

            reference = envois[0]["reference"]

            try:

                result = mark_envoi_received(conn, reference, 20)

                print(f"[LEGACY] mark_envoi_received: ✅ OK, résultat: {result}")

            except Exception as e:

                print(f"[LEGACY] mark_envoi_received: ❌ {e}")

            finally:

                conn.close()

            print("✅ Test legacy terminé")

        return True

    except Exception as e:

        print(f"❌ Erreur legacy: {e}")

        return False


if __name__ == "__main__":

    test_legacy_repo()
