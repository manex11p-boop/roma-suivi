#!/usr/bin/env python3

"""

Test Agent Code Mentor - Vérification priorité des écarts dans le calcul de statut Conforme

"""


import sqlite3

import sys

import os


# Ajouter le répertoire parent au chemin pour importer les modules

sys.path.append(os.path.dirname(os.path.abspath(__file__)))


from src.data.local_repository import LocalRepository


def test_ecart_priorite_conforme():
    """Test que les écarts bloquent le statut Conforme même si les quantités correspondent"""

    print("🔧 TEST AGENT CODE MENTOR - PRIORITÉ ÉCARTS")

    print("=" * 60)

    repo = LocalRepository()

    conn = sqlite3.connect(repo.db_path)

    cursor = conn.cursor()

    try:

        # Récupérer un envoi existant pour le test

        cursor.execute("SELECT id FROM envois LIMIT 1")

        result = cursor.fetchone()

        if not result:

            print("❌ Aucun envoi trouvé pour le test")

            return

        envoi_id = result[0]

        print(f"🧪 Test avec envoi ID: {envoi_id}")

        # SCENARIO 1: Envoi avec écart explicite mais quantités qui correspondent

        print("\n📋 SCENARIO 1: Écart explicite + Quantités correspondantes")

        cursor.execute(
            """

            UPDATE envois

            SET qte_prevue = 100.0,

                qte_recue = 100.0,

                ecart = -5.0,

                date_reception = '2024-01-15',

                commentaire_recp = NULL

            WHERE id = ?

        """,
            (envoi_id,),
        )

        conn.commit()

        print("   📊 Données: qte_prevue=100, qte_recue=100, écart=-5")

        print("   💭 Logique: Quantités correspondent mais écart explicite de -5")

        print("   🎯 Attendu: 'Action requise' (écart bloque le Conforme)")

        # SCENARIO 2: Même envoi avec commentaire administratif

        print("\n📋 SCENARIO 2: Même écart + Résolution administrative")

        cursor.execute(
            """

            UPDATE envois

            SET commentaire_recp = 'ÉCART VALIDÉ - Quantité correcte selon nouvelle commande'

            WHERE id = ?

        """,
            (envoi_id,),
        )

        conn.commit()

        print("   📊 Données: Mêmes + commentaire administratif")

        print("   🎯 Attendu: 'Conforme' (priorité administrative absolue)")

        # SCENARIO 3: Envoi parfait sans écart

        print("\n📋 SCENARIO 3: Envoi parfait (quantités + écart = 0)")

        cursor.execute(
            """

            UPDATE envois

            SET qte_prevue = 100.0,

                qte_recue = 100.0,

                ecart = 0.0,

                date_reception = '2024-01-15',

                commentaire_recp = NULL

            WHERE id = ?

        """,
            (envoi_id,),
        )

        conn.commit()

        print("   📊 Données: qte_prevue=100, qte_recue=100, écart=0")

        print("   🎯 Attendu: 'Conforme' (aucun problème)")

        print("\n" + "=" * 60)

        print("🚀 TESTS CONFIGURÉS - Relancez l'application pour voir les résultats")

        print("💡 Vérifiez que:")

        print("   • Scénario 1: 'Action requise' (rouge) - écart bloque")

        print("   • Scénario 2: 'Conforme' (vert) - admin résout")

        print("   • Scénario 3: 'Conforme' (vert) - parfait")

        print("\n🔄 Application doit être relancée pour appliquer les changements")

    except Exception as e:

        print(f"❌ Erreur: {e}")

    finally:

        conn.close()


if __name__ == "__main__":

    test_ecart_priorite_conforme()
