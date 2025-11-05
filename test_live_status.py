#!/usr/bin/env python3

# -*- coding: utf-8 -*-

"""

Test en temps réel de la priorité administrative après correction commentaire_recp

"""


import sqlite3

import os


def test_app_live_status():
    """Test la fonction de calcul de statut avec les vraies données de l'app"""

    def safe_get_column(envoi_row, idx, column_key, default=""):
        """Version simplifiée de safe_get_column pour test"""

        if isinstance(envoi_row, (list, tuple)):

            # Mode index direct

            if isinstance(idx, dict) and column_key in idx:

                pos = idx[column_key]

                if 0 <= pos < len(envoi_row):

                    return envoi_row[pos]

            return default

        elif isinstance(envoi_row, dict):

            # Mode dict - chercher par alias

            aliases = {
                "commentaire_recp": [
                    "commentaire_recep",
                    "commentaire_recp",
                    "comment_receipt",
                ]
            }

            if column_key in aliases:

                for alias in aliases[column_key]:

                    if alias in envoi_row:

                        return envoi_row[alias]

            return envoi_row.get(column_key, default)

        return default

    def _calculate_official_status_test(envoi_row, idx):
        """Version test de la fonction de calcul de statut"""

        try:

            # 1. PRIORITÉ ABSOLUE : VALIDATION ADMINISTRATIVE

            commentaire_recp = safe_get_column(envoi_row, idx, "commentaire_recp", "")

            # DEBUG

            envoi_id = safe_get_column(envoi_row, idx, "id", "UNKNOWN")

            print(
                f"TEST DEBUG - Envoi ID {envoi_id} : Commentaire_recp = '{commentaire_recp}'"
            )

            print(
                f"TEST DEBUG - Type = {type(commentaire_recp)} | Len = {len(str(commentaire_recp))}"
            )

            if (
                commentaire_recp
                and str(commentaire_recp).strip()
                and str(commentaire_recp).strip() != "None"
            ):

                print(
                    f"TEST DEBUG - PRIORITÉ ADMIN ACTIVÉE pour {envoi_id}: '{commentaire_recp}'"
                )

                return "Conforme"

            else:

                print(f"TEST DEBUG - Pas de priorité admin pour {envoi_id}")

                return "Action requise"  # Simplifié pour le test

        except Exception as e:

            print(f"TEST DEBUG - Erreur: {e}")

            return "Erreur"

    print("🧪 Test de la fonction de calcul de statut avec les vraies données")

    # Connexion à la base

    db_path = "data/roma.db"

    if not os.path.exists(db_path):

        print(f"❌ Base introuvable: {db_path}")

        return

    try:

        conn = sqlite3.connect(db_path)

        conn.row_factory = sqlite3.Row

        # Récupérer les envois avec commentaire_recp

        cursor = conn.execute(
            """

            SELECT id, reference, commentaire_recp, qte_prevue, qte_recue

            FROM envois

            WHERE commentaire_recp IS NOT NULL AND commentaire_recp != ''

            LIMIT 3

        """
        )

        envois = cursor.fetchall()

        if not envois:

            print("❌ Aucun envoi avec commentaire_recp trouvé")

            return

        print(f"📊 Test sur {len(envois)} envois avec commentaire_recp")

        # Index mapping simulé (comme dans l'app)

        idx = {
            "id": 0,
            "reference": 2,
            "commentaire_recp": 15,  # Index supposé
        }

        for envoi in envois:

            print(f"\n--- Test envoi {envoi['id']} ---")

            # Convertir Row en dict pour le test

            envoi_dict = dict(envoi)

            # Tester avec dict (mode direct)

            status_dict = _calculate_official_status_test(envoi_dict, idx)

            print(f"Résultat mode dict: {status_dict}")

            # Tester avec liste (mode index)

            envoi_list = (
                [envoi["id"], "", envoi["reference"]]
                + [""] * 12
                + [envoi["commentaire_recp"]]
            )

            status_list = _calculate_official_status_test(envoi_list, idx)

            print(f"Résultat mode liste: {status_list}")

        conn.close()

    except Exception as e:

        print(f"❌ Erreur: {e}")


if __name__ == "__main__":

    test_app_live_status()
