#!/usr/bin/env python3

"""Test final de la priorité administrative absolue - avec main_app"""


import sys

import os


# Ajouter le répertoire racine au chemin

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_priorite_administrative():
    """Test que la validation administrative a bien priorité absolue"""

    print("🧪 Test priorité administrative absolue")

    try:

        # Importer directement main_app

        from main_app import MainWindow

        # Créer une instance de MainWindow

        app_window = MainWindow()

        # Créer une ligne de test avec un commentaire de résolution

        test_row = [
            1,  # id
            "REF001",  # référence
            "type",  # type
            "test",  # description
            "exp",  # expéditeur
            "dest",  # destinataire
            "addr",  # adresse
            "2024-01-01",  # date_envoi
            "En attente",  # statut
            10,  # qté_prévue
            8,  # qté_reçue
            -2,  # écart
            5.5,  # poids
            None,  # date_recep
            "recep",  # réceptionnaire
            "Résolution manuelle par admin",  # commentaire_recp (IMPORTANT!)
            None,  # etat_reception
            100,  # cout
            "transp",  # transporteur
            "mode",  # mode
        ]

        # Headers correspondants (français comme dans SQLiteAdapter)

        test_headers = [
            "ID",
            "Référence",
            "Type",
            "Description",
            "Expéditeur",
            "Destinataire",
            "Adresse",
            "Date d'envoi",
            "Statut",
            "Qté prévue",
            "Qté reçue",
            "Écart",
            "Poids (kg)",
            "Date de réception",
            "Réceptionnaire",
            "Commentaire réception",  # Index 15
            "État réception",
            "Coût transport",
            "Transporteur",
            "Mode",
        ]

        # Créer l'index de mapping

        idx = app_window._idx(test_headers)

        print(f"📊 Headers de test: {test_headers}")

        print(f"🗂️ Mapping idx: {idx}")

        # Vérifier la clé commentaire_recep

        if "commentaire_recep" in idx:

            col_index = idx["commentaire_recep"]

            print(f"✅ Colonne commentaire_recep trouvée à l'index: {col_index}")

            # Vérifier la valeur

            if col_index < len(test_row):

                commentaire_value = test_row[col_index]

                print(f"📝 Valeur du commentaire: '{commentaire_value}'")

            else:

                print(
                    f"❌ Index {col_index} hors limite de la ligne de test (taille: {len(test_row)})"
                )

                return

        else:

            print("❌ Colonne commentaire_recep NOT trouvée dans l'index!")

            print(f"   Clés disponibles: {list(idx.keys())}")

            return

        # TEST 1: Avec commentaire de résolution (doit retourner "Conforme")

        print("\n🧪 TEST 1: Envoi avec commentaire de résolution administrative")

        statut_avec_commentaire = app_window._calculate_official_status(test_row, idx)

        print(f"  🎯 Statut calculé: '{statut_avec_commentaire}'")

        if statut_avec_commentaire == "Conforme":

            print("  ✅ SUCCÈS: Priorité administrative respectée!")

        else:

            print(f"  ❌ ÉCHEC: Attendu 'Conforme', reçu '{statut_avec_commentaire}'")

        # TEST 2: Sans commentaire de résolution (calcul automatique)

        print("\n🧪 TEST 2: Envoi sans commentaire de résolution administrative")

        test_row_sans_commentaire = test_row.copy()

        test_row_sans_commentaire[idx["commentaire_recep"]] = ""  # Vider le commentaire

        statut_sans_commentaire = app_window._calculate_official_status(
            test_row_sans_commentaire, idx
        )

        print(f"  🎯 Statut calculé: '{statut_sans_commentaire}'")

        print(
            "  ℹ️  Calcul automatique appliqué (écart de -2, donc probablement 'Non conforme')"
        )

        # TEST 3: Avec commentaire vide ou None

        print("\n🧪 TEST 3: Envoi avec commentaire vide")

        for test_val in [None, "", "None", "  ", "\t\n"]:

            test_row_vide = test_row.copy()

            test_row_vide[idx["commentaire_recep"]] = test_val

            statut_vide = app_window._calculate_official_status(test_row_vide, idx)

            print(f"  📝 Commentaire '{repr(test_val)}' → Statut: '{statut_vide}'")

        print("\n📊 Résumé du test:")

        print(
            f"  ✅ Test de priorité administrative: {'RÉUSSI' if statut_avec_commentaire == 'Conforme' else 'ÉCHOUÉ'}"
        )

    except Exception as e:

        print(f"❌ Erreur générale: {e}")

        import traceback

        traceback.print_exc()


if __name__ == "__main__":

    test_priorite_administrative()
