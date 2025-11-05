#!/usr/bin/env python3

"""Test du processus complet : modification -> sauvegarde -> affichage"""


import sqlite3

import sys

import os


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_complete_workflow():
    """Test du workflow complet de modification d'envoi"""

    print("🔍 Test du workflow complet")

    try:

        # Chemin vers la base de données

        db_path = os.path.join("data", "roma.db")

        if not os.path.exists(db_path):

            print(f"❌ Base de données non trouvée: {db_path}")

            return

        print(f"📁 Base de données: {db_path}")

        # Connexion à la base

        conn = sqlite3.connect(db_path)

        cursor = conn.cursor()

        # 1. Récupérer tous les envois actuels

        print("\n📊 1. État actuel des envois:")

        cursor.execute(
            "SELECT id, reference, statut, commentaire_recp FROM envois LIMIT 5"
        )

        envois = cursor.fetchall()

        for envoi in envois:

            print(
                f"   ID: {envoi[0]}, Ref: {envoi[1]}, Statut: {envoi[2]}, Commentaire: '{envoi[3] or 'VIDE'}'"
            )

        if not envois:

            print("   ❌ Aucun envoi trouvé dans la base")

            conn.close()

            return

        # 2. Prendre le premier envoi pour test

        test_envoi_id = envois[0][0]

        print(f"\n🧪 2. Test avec l'envoi ID: {test_envoi_id}")

        # 3. Vérifier la structure de la table

        print("\n📋 3. Structure de la table 'envois':")

        cursor.execute("PRAGMA table_info(envois)")

        columns = cursor.fetchall()

        commentaire_col_exists = False

        for col in columns:

            print(f"   Colonne: {col[1]} (type: {col[2]})")

            if col[1] == "commentaire_recp":

                commentaire_col_exists = True

        if not commentaire_col_exists:

            print("   ❌ PROBLÈME: Colonne 'commentaire_recp' non trouvée!")

            print("   💡 Colonnes disponibles pour commentaire:")

            for col in columns:

                if "comment" in col[1].lower():

                    print(f"      - {col[1]}")

        else:

            print("   ✅ Colonne 'commentaire_recp' trouvée")

        # 4. Test de modification du commentaire

        print("\n✏️ 4. Test de modification du commentaire:")

        test_comment = "Test résolution admin - conforme malgré écart"

        try:

            cursor.execute(
                "UPDATE envois SET commentaire_recp = ? WHERE id = ?",
                (test_comment, test_envoi_id),
            )

            conn.commit()

            print(f"   ✅ Commentaire mis à jour pour l'envoi ID {test_envoi_id}")

        except sqlite3.Error as e:

            print(f"   ❌ Erreur de mise à jour: {e}")

            conn.close()

            return

        # 5. Vérifier la sauvegarde

        print("\n🔍 5. Vérification de la sauvegarde:")

        cursor.execute(
            "SELECT commentaire_recp FROM envois WHERE id = ?", (test_envoi_id,)
        )

        result = cursor.fetchone()

        if result:

            saved_comment = result[0]

            print(f"   📝 Commentaire sauvegardé: '{saved_comment}'")

            if saved_comment == test_comment:

                print("   ✅ Sauvegarde réussie")

            else:

                print(
                    f"   ❌ Sauvegarde incorrecte: attendu '{test_comment}', trouvé '{saved_comment}'"
                )

        else:

            print("   ❌ Envoi non trouvé après mise à jour")

        # 6. Test de lecture complète (simulation de _populate_list)

        print("\n📖 6. Simulation lecture complète (comme _populate_list):")

        # Requête similaire à celle de SQLiteAdapter

        cursor.execute(
            """

            SELECT

                id, reference, type, description, expediteur, destinataire, adresse,

                date_envoi, statut, qte_prevue, qte_recue, ecart, poids,

                date_reception, receptionnaire, commentaire_recp, etat_reception,

                cout_transport, transporteur, mode

            FROM envois

            WHERE id = ?

        """,
            (test_envoi_id,),
        )

        row = cursor.fetchone()

        if row:

            print(f"   📊 Ligne lue: {list(row)}")

            print(
                f"   📝 Commentaire à l'index 15: '{row[15] if len(row) > 15 else 'INDEX_MANQUANT'}'"
            )

            # Simulation du calcul de statut

            from main_app import safe_get_column, to_float

            # Headers comme dans l'app

            headers = [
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
                "Commentaire réception",
                "État réception",
                "Coût transport",
                "Transporteur",
                "Mode",
            ]

            # Création de l'index

            H = {h.lower(): i for i, h in enumerate(headers)}

            idx = {
                "id": H.get("id", 0),
                "statut": H.get("statut", 8),
                "ecart": H.get("écart", 11),
                "qprev": H.get("qté prévue", 9),
                "qrec": H.get("qté reçue", 10),
                "etat_reception": H.get("état réception", 16),
                "commentaire_recep": H.get("commentaire réception", 15),
            }

            print(f"   🗂️ Index commentaire_recep: {idx['commentaire_recep']}")

            # Test de calcul de statut

            commentaire_recp = safe_get_column(row, idx, "commentaire_recep", "")

            ecart = to_float(safe_get_column(row, idx, "ecart", 0), 0)

            print(f"   📝 Commentaire lu par safe_get_column: '{commentaire_recp}'")

            print(f"   🔢 Écart: {ecart}")

            if (
                commentaire_recp
                and str(commentaire_recp).strip()
                and str(commentaire_recp) != "None"
            ):

                calculated_status = "Conforme"

                print("   ✅ PRIORITÉ ADMIN: Statut calculé = 'Conforme'")

            elif ecart != 0:

                calculated_status = "Action requise"

                print("   ❌ ÉCART DÉTECTÉ: Statut calculé = 'Action requise'")

            else:

                calculated_status = "Conforme"

                print("   ✅ NORMAL: Statut calculé = 'Conforme'")

            print(f"   🎯 STATUT FINAL CALCULÉ: '{calculated_status}'")

        else:

            print("   ❌ Impossible de lire l'envoi modifié")

        conn.close()

        print("\n📊 RÉSUMÉ DU TEST:")

        print(
            f"  - Sauvegarde du commentaire: {'✅ OK' if saved_comment == test_comment else '❌ ÉCHEC'}"
        )

        print(
            f"  - Lecture du commentaire: {'✅ OK' if commentaire_recp == test_comment else '❌ ÉCHEC'}"
        )

        print(
            f"  - Calcul de statut: {'✅ OK' if calculated_status == 'Conforme' else '❌ ÉCHEC'}"
        )

    except Exception as e:

        print(f"❌ Erreur générale: {e}")

        import traceback

        traceback.print_exc()


if __name__ == "__main__":

    test_complete_workflow()
