#!/usr/bin/env python3
"""
Vérification du schéma exact de la base de données
"""
import sqlite3


def check_database_schema():
    print("📋 SCHÉMA EXACT DE LA BASE DE DONNÉES")
    print("=" * 50)

    try:
        conn = sqlite3.connect("datastore.sqlite")

        # Récupérer les informations de la table envois
        cursor = conn.execute("PRAGMA table_info(envois)")
        columns = cursor.fetchall()

        print("\n🏗️ COLONNES DE LA TABLE 'envois':")
        print("-" * 50)
        for row in columns:
            col_id, name, col_type, not_null, default, pk = row
            null_str = "NOT NULL" if not_null else "NULL"
            pk_str = "PK" if pk else ""
            default_str = f"DEFAULT {default}" if default else ""
            print(
                f"{col_id:2d}. {name:20s} {col_type:10s} {null_str:8s} {default_str:15s} {pk_str}"
            )

        # Vérifier si les colonnes problématiques existent
        column_names = [row[1] for row in columns]

        problematic_columns = [
            "date_resolution",
            "resolu_par",
            "commentaire_resolution",
            "commentaire_recep",
            "commentaire_recp",
            "commentaire_reception",
        ]

        print("\n🔍 VÉRIFICATION DES COLONNES PROBLÉMATIQUES:")
        print("-" * 50)
        for col in problematic_columns:
            if col in column_names:
                print(f"✅ {col:25s} - EXISTE")
            else:
                print(f"❌ {col:25s} - MANQUANTE")

        # Suggérer les colonnes alternatives
        print("\n💡 ALTERNATIVES POSSIBLES:")
        print("-" * 50)
        resolution_alternatives = [
            col
            for col in column_names
            if "resolution" in col.lower() or "resol" in col.lower()
        ]
        commentaire_alternatives = [
            col for col in column_names if "comment" in col.lower()
        ]
        date_alternatives = [col for col in column_names if "date" in col.lower()]

        print(
            "Résolution:",
            resolution_alternatives if resolution_alternatives else "Aucune",
        )
        print(
            "Commentaire:",
            commentaire_alternatives if commentaire_alternatives else "Aucune",
        )
        print("Date:", date_alternatives if date_alternatives else "Aucune")

        conn.close()

    except Exception as e:
        print(f"❌ Erreur: {e}")


if __name__ == "__main__":
    check_database_schema()
