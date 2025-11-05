#!/usr/bin/env python3

"""

Test résolution simple avec SQLiteAdapter

"""


def test_resolution_simple():

    print("🎯 TEST RÉSOLUTION SIMPLE")

    print("=" * 40)

    import sqlite3

    import sys

    # 1. Créer un envoi test

    conn = sqlite3.connect("data/roma.db")

    test_id = "SIMPLE_TEST"

    conn.execute("DELETE FROM envois WHERE id = ?", (test_id,))

    conn.execute(
        """

        INSERT INTO envois (

            id, reference, statut, updated_at

        ) VALUES (?, 'REF_SIMPLE', 'Action requise', datetime('now'))

    """,
        (test_id,),
    )

    conn.commit()

    print(f"✅ Envoi créé: ID={test_id}, Statut='Action requise'")

    # Vérifier l'état initial

    cursor = conn.execute("SELECT statut FROM envois WHERE id = ?", (test_id,))

    row = cursor.fetchone()

    print(f"📋 État initial: Statut='{row[0] if row else 'Non trouvé'}'")

    conn.close()

    # 2. Test avec LocalRepository directement

    print("\n🔧 TEST AVEC LocalRepository:")

    sys.path.insert(0, ".")

    from src.data.local_repository import LocalRepository

    repo = LocalRepository()

    # Payload de résolution

    payload = {"statut": "Conforme", "commentaire_recp": "Test simple"}

    success = repo.update_envoi(test_id, payload)

    print(f"   📊 LocalRepository résultat: {success}")

    if success:

        # Vérifier la mise à jour

        conn = sqlite3.connect("data/roma.db")

        cursor = conn.execute(
            "SELECT statut, commentaire_recp FROM envois WHERE id = ?", (test_id,)
        )

        row = cursor.fetchone()

        if row:

            print(f"   ✅ Nouveau statut: '{row[0]}'")

            print(f"   ✅ Commentaire: '{row[1]}'")

            if row[0] == "Conforme":

                print("\n🎉 PARFAIT - L'envoi est maintenant 'Conforme' !")

                return True

            else:

                print(f"\n⚠️ Problème - Statut attendu 'Conforme', reçu '{row[0]}'")

        conn.close()

    return False


if __name__ == "__main__":

    success = test_resolution_simple()

    if success:

        print("\n✅ TEST RÉUSSI - La résolution fonctionne parfaitement")

        print(
            "🔍 Si l'interface ne se met pas à jour, c'est un problème de rafraîchissement"
        )

    else:

        print("\n❌ TEST ÉCHOUÉ - Il y a encore un problème avec la résolution")
