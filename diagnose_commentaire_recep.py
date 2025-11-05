#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Diagnostic de la colonne commentaire_recep dans la base de données
"""

import sqlite3
import os


def diagnose_commentaire_recep():
    db_path = "data/roma.db"

    if not os.path.exists(db_path):
        print(f"❌ Base de données introuvable: {db_path}")
        return

    print(f"🔍 Diagnostic de la colonne commentaire_recep dans {db_path}")

    try:
        conn = sqlite3.connect(db_path)

        # 1. Vérifier la structure de la table
        print("\n1. Structure de la table envois:")
        cursor = conn.execute("PRAGMA table_info(envois)")
        columns = cursor.fetchall()

        commentaire_recep_found = False
        commentaire_recp_found = False
        for col_info in columns:
            col_name = col_info[1]
            col_type = col_info[2]
            print(f"   - {col_name} ({col_type})")
            if col_name == "commentaire_recep":
                commentaire_recep_found = True
            if col_name == "commentaire_recp":
                commentaire_recp_found = True

        print("\n🔍 Analyse des colonnes commentaire:")
        print(
            f"   - commentaire_recep: {'✅ Trouvée' if commentaire_recep_found else '❌ Absente'}"
        )
        print(
            f"   - commentaire_recp: {'✅ Trouvée' if commentaire_recp_found else '❌ Absente'}"
        )

        if not commentaire_recep_found and not commentaire_recp_found:
            print("❌ Aucune colonne commentaire_rec* trouvée!")
            return

        # 2. Compter les envois avec commentaires non vides (les deux colonnes)
        print("\n2. Analyse des données commentaire:")
        cursor = conn.execute("SELECT COUNT(*) FROM envois")
        total_envois = cursor.fetchone()[0]
        print(f"   Total envois: {total_envois}")

        if commentaire_recep_found:
            cursor = conn.execute(
                "SELECT COUNT(*) FROM envois WHERE commentaire_recep IS NOT NULL AND commentaire_recep != ''"
            )
            avec_commentaire_recep = cursor.fetchone()[0]
            print(f"   Avec commentaire_recep: {avec_commentaire_recep}")

        if commentaire_recp_found:
            cursor = conn.execute(
                "SELECT COUNT(*) FROM envois WHERE commentaire_recp IS NOT NULL AND commentaire_recp != ''"
            )
            avec_commentaire_recp = cursor.fetchone()[0]
            print(f"   Avec commentaire_recp: {avec_commentaire_recp}")

        # 3. Exemples de données
        if commentaire_recp_found and avec_commentaire_recp > 0:
            print("\n3. Exemples d'envois avec commentaire_recp:")
            cursor = conn.execute(
                "SELECT id, reference, commentaire_recp FROM envois WHERE commentaire_recp IS NOT NULL AND commentaire_recp != '' LIMIT 5"
            )
            for row in cursor.fetchall():
                print(f"   - ID: {row[0]}, Ref: {row[1]}, Commentaire: '{row[2]}'")
        else:
            print("\n3. Aucun envoi avec commentaire_recp trouvé")

        # 4. Vérifier quelques envois avec statut 'Conforme' pour voir s'ils ont des commentaires
        print("\n4. Envois avec statut 'Conforme' et leurs commentaires:")
        cursor = conn.execute(
            "SELECT id, reference, statut, commentaire_recp FROM envois WHERE statut = 'Conforme' LIMIT 5"
        )
        conformes = cursor.fetchall()

        if conformes:
            for row in conformes:
                print(
                    f"   - ID: {row[0]}, Ref: {row[1]}, Statut: {row[2]}, Commentaire_recp: '{row[3] or 'VIDE'}'"
                )
        else:
            print("   Aucun envoi avec statut 'Conforme' trouvé")

        conn.close()

    except Exception as e:
        print(f"❌ Erreur lors du diagnostic: {e}")


if __name__ == "__main__":
    diagnose_commentaire_recep()
