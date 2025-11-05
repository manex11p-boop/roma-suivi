#!/usr/bin/env python3

"""

Migration automatique des colonnes SQLite pour normaliser le schéma

"""

import sqlite3

import os

import sys


DB = os.environ.get("ROMA_SQLITE", "roma.db")


REMAP = {
    "qte_prev": "quantite_prevue",
    "qte_prevu": "quantite_prevue",
    "qte_prevue": "quantite_prevue",
    "qte_recep": "quantite_receptionnee",
    "qte_recue": "quantite_receptionnee",
    "qte_receptionnee": "quantite_receptionnee",
    "poids": "poids_kg",
    "cout": "cout_transport",
}


def column_exists(cur, table, col):

    cur.execute(f"PRAGMA table_info({table});")

    return any(row[1] == col for row in cur.fetchall())


def rename_if_exists(cur, table, old, new):

    if column_exists(cur, table, old):

        # SQLite moderne: RENAME COLUMN

        try:

            cur.execute(f'ALTER TABLE {table} RENAME COLUMN "{old}" TO "{new}";')

            print(f"✅ Renommé {old} → {new}")

            return True

        except Exception as e:

            print(f"⚠️ Échec renommage {old} → {new}: {e}")

            return False

    return False


def add_column_if_missing(cur, table, col, col_type="REAL"):

    if not column_exists(cur, table, col):

        try:

            cur.execute(f'ALTER TABLE {table} ADD COLUMN "{col}" {col_type};')

            print(f"✅ Ajouté colonne {col}")

            return True

        except Exception as e:

            print(f"⚠️ Échec ajout {col}: {e}")

            return False

    return False


def main():

    if not os.path.exists(DB):

        print(f"❌ Base {DB} introuvable")

        return False

    print(f"🔧 Migration colonnes SQLite: {DB}")

    con = sqlite3.connect(DB)

    cur = con.cursor()

    # S'assure que la table existe

    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='envois';")

    if not cur.fetchone():

        print("❌ Table 'envois' introuvable")

        con.close()

        return False

    changes_made = False

    # Renommages nécessaires

    for old, new in REMAP.items():

        if (
            old != new
            and column_exists(cur, "envois", old)
            and not column_exists(cur, "envois", new)
        ):

            if rename_if_exists(cur, "envois", old, new):

                changes_made = True

    # S'assurer que les colonnes canoniques existent

    required_columns = [
        ("quantite_prevue", "REAL"),
        ("quantite_receptionnee", "REAL"),
        ("ecart", "REAL"),
        ("poids_kg", "REAL"),
        ("cout_transport", "REAL"),
    ]

    for col, col_type in required_columns:

        if add_column_if_missing(cur, "envois", col, col_type):

            changes_made = True

    if changes_made:

        con.commit()

        print("💾 Modifications sauvegardées")

    else:

        print("✅ Schéma déjà à jour")

    # Affichage final du schéma

    cur.execute("PRAGMA table_info(envois);")

    cols = cur.fetchall()

    print(f"\n📋 Schéma final ({len(cols)} colonnes):")

    for col in cols:

        if col[1] in [
            "quantite_prevue",
            "quantite_receptionnee",
            "ecart",
            "poids_kg",
            "cout_transport",
        ]:

            print(f"  ✅ {col[1]}: {col[2]}")

    con.close()

    return True


if __name__ == "__main__":

    success = main()

    sys.exit(0 if success else 1)
