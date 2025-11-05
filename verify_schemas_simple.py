#!/usr/bin/env python3

import sqlite3

import os


def verify_database_schemas():

    databases = ["datastore.sqlite", "roma.db", "data.db", "suivi.db"]

    for db_name in databases:

        if os.path.exists(db_name):

            print(f"\n=== {db_name} ===")

            try:

                conn = sqlite3.connect(db_name)

                cursor = conn.execute("PRAGMA table_info(envois)")

                columns = cursor.fetchall()

                print(f"Total colonnes: {len(columns)}")

                has_commentaire_recp = False

                for row in columns:

                    col_id, col_name, col_type, not_null, default_val, pk = row

                    if col_name == "commentaire_recp":

                        has_commentaire_recp = True

                        print(f"  ✅ {col_id:2}: {col_name} {col_type}")

                    elif "commentaire" in col_name.lower():

                        print(f"  📝 {col_id:2}: {col_name} {col_type}")

                if not has_commentaire_recp:

                    print("  ❌ COLONNE commentaire_recp MANQUANTE!")

                conn.close()

            except Exception as e:

                print(f"  ❌ Erreur: {e}")

        else:

            print(f"\n=== {db_name} ===")

            print("  ❌ Fichier inexistant")


if __name__ == "__main__":

    verify_database_schemas()
