#!/usr/bin/env python3

"""Test final de la priorité administrative absolue - simple"""


import sys

import os


# Ajouter le répertoire racine au chemin

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_priorite_administrative():
    """Test que la validation administrative a bien priorité absolue"""

    print("🧪 Test priorité administrative absolue")

    try:

        # Importer directement les modules nécessaires

        from src.data.datastore_sqlite import SQLiteAdapter

        from main_app import MainWindow

        # Chemin vers la base de données

        db_path = os.path.join("data", "roma.db")

        # Vérifier que la base existe

        if not os.path.exists(db_path):

            print(f"❌ Base de données non trouvée: {db_path}")

            return

        print(f"📁 Base de données: {db_path}")

        # Initialiser la base de données

        adapter = SQLiteAdapter(db_path)

        # Créer une instance de MainWindow pour accéder aux méthodes

        app_window = MainWindow()

        app_window._data_layer = adapter

        # Récupérer tous les envois

        rows, headers = adapter.get_all_envois()

        idx = app_window._idx(headers)

        print(f"📊 Headers trouvés: {headers}")

        print(f"🗂️ Mapping idx: {idx}")

        print(f"📦 {len(rows)} envois trouvés")

        # Chercher la colonne commentaire_recep

        if "commentaire_recep" in idx:

            col_index = idx["commentaire_recep"]

            print(f"✅ Colonne commentaire_recep trouvée à l'index: {col_index}")

        else:

            print("❌ Colonne commentaire_recep NOT trouvée dans l'index!")

            print(f"   Clés disponibles: {list(idx.keys())}")

            return

        # Test avec les envois existants

        envois_testes = 0

        envois_avec_commentaire = 0

        for i, row in enumerate(rows[:10]):  # Test sur les 10 premiers

            try:

                # Récupérer le commentaire de résolution

                if col_index < len(row):

                    commentaire_recep = row[col_index] if row[col_index] else ""

                else:

                    commentaire_recep = ""

                statut_calcule = app_window._calculate_official_status(row, idx)

                envois_testes += 1

                if (
                    commentaire_recep
                    and str(commentaire_recep).strip()
                    and str(commentaire_recep) != "None"
                ):

                    envois_avec_commentaire += 1

                    print(f"\n📦 Envoi {i+1} (ID: {row[0]}):")

                    print(f"  📝 Commentaire résolution: '{commentaire_recep}'")

                    print(f"  🎯 Statut calculé: '{statut_calcule}'")

                    # Si il y a un commentaire de résolution, le statut DOIT être "Conforme"

                    if statut_calcule == "Conforme":

                        print("  ✅ Priorité administrative respectée")

                    else:

                        print(
                            f"  ❌ ERREUR: Priorité administrative NON respectée! Attendu 'Conforme', reçu '{statut_calcule}'"
                        )

            except Exception as e:

                print(f"  ❌ Erreur sur envoi {i+1}: {e}")

        print("\n📊 Résumé:")

        print(f"   📦 Envois testés: {envois_testes}")

        print(f"   📝 Envois avec commentaire admin: {envois_avec_commentaire}")

    except Exception as e:

        print(f"❌ Erreur générale: {e}")

        import traceback

        traceback.print_exc()


if __name__ == "__main__":

    test_priorite_administrative()
