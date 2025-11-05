#!/usr/bin/env python3

"""Test final de la priorité administrative absolue"""


import sys

import os


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


from src.config import config

from src.data.datastore_sqlite import SQLiteAdapter

from main_app import MainWindow


def test_priorite_administrative():
    """Test que la validation administrative a bien priorité absolue"""

    print("🧪 Test priorité administrative absolue")

    # Initialiser la base de données

    adapter = SQLiteAdapter(config.get("db_path", "data/roma.db"))

    # Créer une instance de MainWindow pour accéder aux méthodes

    app_window = MainWindow()

    app_window._data_layer = adapter

    # Récupérer tous les envois

    rows, headers = adapter.get_all_envois()

    idx = app_window._idx(headers)

    print(f"📊 Headers trouvés: {headers}")

    print(f"🗂️ Mapping idx: {idx}")

    print(f"📦 {len(rows)} envois trouvés")

    # Test avec les envois existants

    for i, row in enumerate(rows[:5]):  # Test sur les 5 premiers

        try:

            commentaire_recep = (
                row[idx.get("commentaire_recep", -1)]
                if idx.get("commentaire_recep", -1) >= 0
                and idx.get("commentaire_recep", -1) < len(row)
                else ""
            )

            statut_calcule = app_window._calculate_official_status(row, idx)

            print(f"\n📦 Envoi {i+1}:")

            print(f"  🏷️ ID: {row[0]}")

            print(f"  📝 Commentaire résolution: '{commentaire_recep}'")

            print(f"  🎯 Statut calculé: '{statut_calcule}'")

            # Si il y a un commentaire de résolution, le statut DOIT être "Conforme"

            if (
                commentaire_recep
                and str(commentaire_recep).strip()
                and str(commentaire_recep) != "None"
            ):

                if statut_calcule == "Conforme":

                    print("  ✅ Priorité administrative respectée")

                else:

                    print(
                        f"  ❌ ERREUR: Priorité administrative NON respectée! Attendu 'Conforme', reçu '{statut_calcule}'"
                    )

            else:

                print("  ℹ️  Pas de résolution admin - calcul automatique appliqué")

        except Exception as e:

            print(f"  ❌ Erreur sur envoi {i+1}: {e}")


if __name__ == "__main__":

    test_priorite_administrative()
