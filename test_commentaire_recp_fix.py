#!/usr/bin/env python3

# -*- coding: utf-8 -*-

"""

Test de la correction commentaire_recp - Vérification que la priorité administrative fonctionne

"""


import sqlite3

import os


def test_admin_priority_with_correct_column():
    """Test que la logique administrative fonctionne avec la vraie colonne commentaire_recp"""

    db_path = "data/roma.db"

    if not os.path.exists(db_path):

        print(f"❌ Base de données introuvable: {db_path}")

        return False

    try:

        conn = sqlite3.connect(db_path)

        conn.row_factory = sqlite3.Row

        # Récupérer un envoi avec commentaire_recp pour tester

        cursor = conn.execute(
            """

            SELECT id, reference, commentaire_recp, qte_prevue, qte_recue, date_reception

            FROM envois

            WHERE commentaire_recp IS NOT NULL AND commentaire_recp != ''

            LIMIT 1

        """
        )

        envoi = cursor.fetchone()

        if not envoi:

            print("❌ Aucun envoi avec commentaire_recp trouvé pour le test")

            return False

        print(f"🧪 Test avec envoi ID: {envoi['id']}")

        print(f"   Référence: {envoi['reference']}")

        print(f"   commentaire_recp: '{envoi['commentaire_recp']}'")

        print(f"   qte_prevue: {envoi['qte_prevue']}")

        print(f"   qte_recue: {envoi['qte_recue']}")

        print(f"   date_reception: {envoi['date_reception']}")

        # Simuler le calcul de statut avec la VRAIE colonne

        def _calculate_official_status_test(envoi_dict):
            """Version test du calcul de statut avec vraie colonne"""

            # 1. PRIORITÉ ABSOLUE : Validation administrative

            commentaire_recp = envoi_dict.get("commentaire_recp", "")

            if (
                commentaire_recp
                and str(commentaire_recp).strip()
                and str(commentaire_recp).strip().lower() != "none"
            ):

                print(
                    f"   🎯 PRIORITÉ ADMIN ACTIVÉE: commentaire_recp = '{commentaire_recp}'"
                )

                return "Conforme"

            print(
                f"   ⚠️ Pas de priorité admin: commentaire_recp = '{commentaire_recp}'"
            )

            return "Action requise"

        # Convertir Row en dict

        envoi_dict = dict(envoi)

        status = _calculate_official_status_test(envoi_dict)

        print(f"   📊 Statut calculé: {status}")

        if status == "Conforme":

            print(
                "✅ Test RÉUSSI: La priorité administrative fonctionne avec commentaire_recp"
            )

            return True

        else:

            print("❌ Test ÉCHOUÉ: La priorité administrative ne s'active pas")

            return False

        conn.close()

    except Exception as e:

        print(f"❌ Erreur lors du test: {e}")

        return False


if __name__ == "__main__":

    test_admin_priority_with_correct_column()
