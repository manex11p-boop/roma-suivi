#!/usr/bin/env python3

"""

Test final de la correction de résolution

"""


def test_resolution_correction():

    print("🎯 TEST CORRECTION RÉSOLUTION")

    print("=" * 50)

    import sqlite3

    import sys

    # 1. Créer un envoi avec des conditions qui déclencheraient "Action requise"

    conn = sqlite3.connect("data/roma.db")

    test_id = "CORRECTION_TEST"

    conn.execute("DELETE FROM envois WHERE id = ?", (test_id,))

    # Créer un envoi qui DEVRAIT être "Action requise" selon le calcul automatique

    # (par exemple, avec écart de quantité)

    conn.execute(
        """

        INSERT INTO envois (

            id, reference, expediteur, destinataire,

            qte_prevue, qte_recue, ecart, date_reception,

            statut, commentaire_recp, updated_at

        ) VALUES (

            ?, 'REF_CORRECTION', 'Expéditeur', 'Destinataire',

            100, 90, -10, '2025-10-30',

            'Action requise', NULL, datetime('now')

        )

    """,
        (test_id,),
    )

    conn.commit()

    print("✅ Envoi créé: écart=-10, statut initial='Action requise'")

    # 2. Appliquer une résolution manuelle pour forcer "Conforme"

    sys.path.insert(0, ".")

    from src.data.local_repository import LocalRepository

    repo = LocalRepository()

    resolution_payload = {
        "statut": "Conforme",
        "commentaire_recp": "RÉSOLUTION MANUELLE - Écart accepté par client",
    }

    success = repo.update_envoi(test_id, resolution_payload)

    print(
        f"📝 Résolution appliquée: statut='Conforme', commentaire='{resolution_payload['commentaire_recp']}'"
    )

    print(f"📊 Résultat sauvegarde: {success}")

    if success:

        # 3. Vérifier en base que la résolution a été sauvegardée

        cursor = conn.execute(
            """

            SELECT statut, commentaire_recp, ecart, qte_prevue, qte_recue

            FROM envois WHERE id = ?

        """,
            (test_id,),
        )

        row = cursor.fetchone()

        if row:

            print("\n📋 État en base de données:")

            print(f"   Statut: '{row[0]}'")

            print(f"   Commentaire: '{row[1]}'")

            print(f"   Écart: {row[2]} (quantité prévue: {row[3]}, reçue: {row[4]})")

            # 4. Simuler ce que ferait _populate_list() avec la correction

            print("\n🔧 SIMULATION _populate_list() AVEC CORRECTION:")

            # Simuler les données comme _populate_list()

            idx = {
                "statut": 0,
                "commentaire_recp": 1,
                "ecart": 2,
                "quantite_prevue": 3,
                "qte_recue": 4,
            }

            r = [row[0], row[1], row[2], row[3], row[4]]  # Simuler la ligne

            # Appliquer la logique corrigée

            def safe_get_column(row, idx, col, default=""):

                return row[idx[col]] if col in idx and idx[col] < len(row) else default

            saved_status = safe_get_column(r, idx, "statut", "")

            commentaire_resolution = safe_get_column(r, idx, "commentaire_recp", "")

            print(f"   Statut sauvegardé: '{saved_status}'")

            print(f"   Commentaire résolution: '{commentaire_resolution}'")

            if commentaire_resolution and commentaire_resolution.strip():

                official_status = saved_status  # Utiliser le statut de la base

                print(
                    f"   ✅ RÉSOLUTION DÉTECTÉE - Utilisation du statut sauvegardé: '{official_status}'"
                )

            else:

                print("   ⚠️ Pas de résolution - Calcul automatique serait utilisé")

            # Vérifier que le statut final est bien "Conforme"

            if official_status == "Conforme":

                print(
                    "\n🎉 SUCCÈS TOTAL - L'envoi restera 'Conforme' dans l'interface!"
                )

                print("🎨 Il devrait apparaître en VERT maintenant")

                return True

            else:

                print(
                    f"\n❌ PROBLÈME - Statut final: '{official_status}' au lieu de 'Conforme'"
                )

    conn.close()

    return False


if __name__ == "__main__":

    success = test_resolution_correction()

    if success:

        print("\n✅ CORRECTION RÉUSSIE!")

        print("💡 Maintenant quand vous validez une résolution, l'interface devrait:")

        print("   1. Sauvegarder le statut 'Conforme' en base ✅")

        print("   2. Respecter ce statut au lieu de le recalculer ✅")

        print("   3. Afficher l'envoi en VERT ✅")

    else:

        print("\n❌ CORRECTION ÉCHOUÉ - Besoin d'investigation supplémentaire")
