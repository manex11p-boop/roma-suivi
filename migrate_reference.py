#!/usr/bin/env python3
"""Migration pour ajouter la colonne reference à la table envois"""

import sqlite3
from pathlib import Path


def add_reference_column():
    """Ajoute la colonne reference si elle n'existe pas"""
    db_path = "data.db"

    if not Path(db_path).exists():
        print(f"❌ Base de données {db_path} n'existe pas")
        return False

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Vérifier si la colonne existe déjà
        cursor.execute("PRAGMA table_info(envois)")
        columns = [row[1] for row in cursor.fetchall()]

        if "reference" in columns:
            print("✅ Colonne 'reference' déjà présente")
        else:
            # Ajouter la colonne
            cursor.execute("ALTER TABLE envois ADD COLUMN reference TEXT")
            conn.commit()
            print("✅ Colonne 'reference' ajoutée avec succès")

        # Vérifier le résultat
        cursor.execute("PRAGMA table_info(envois)")
        columns_after = [row[1] for row in cursor.fetchall()]
        print(f"✅ Colonnes actuelles: {columns_after}")

        conn.close()
        return True

    except Exception as e:
        print(f"❌ Erreur lors de la migration: {e}")
        return False


if __name__ == "__main__":
    print("Migration: ajout colonne reference")
    add_reference_column()
