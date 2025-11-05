#!/usr/bin/env python3
"""
Script de correction finale - Ajout commentaire_recp dans toutes les bases
"""

import sqlite3
import os


def fix_all_databases():
    """Corrige toutes les bases de données SQLite trouvées"""

    databases = ["datastore.sqlite", "data.db", "data/roma.db"]

    for db_file in databases:
        if not os.path.exists(db_file):
            print(f"⏭️  {db_file} n'existe pas")
            continue

        print(f"\n🔧 Correction de {db_file}...")

        try:
            conn = sqlite3.connect(db_file)
            cursor = conn.cursor()

            # Vérifier si table envois existe
            cursor.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='envois'"
            )
            if not cursor.fetchone():
                print(f"  ⏭️  Pas de table 'envois' dans {db_file}")
                conn.close()
                continue

            # Vérifier colonnes actuelles
            cursor.execute("PRAGMA table_info(envois)")
            columns = cursor.fetchall()
            column_names = [col[1] for col in columns]

            print(f"  📋 {len(columns)} colonnes trouvées")

            # Vérifier si commentaire_recp existe
            if "commentaire_recp" in column_names:
                print("  ✅ Colonne commentaire_recp existe déjà")
            else:
                print("  🔧 Ajout de commentaire_recp...")
                cursor.execute(
                    "ALTER TABLE envois ADD COLUMN commentaire_recp TEXT NULL"
                )
                conn.commit()
                print("  ✅ Colonne commentaire_recp ajoutée !")

            conn.close()

        except Exception as e:
            print(f"  ❌ Erreur: {e}")


if __name__ == "__main__":
    print("🛠️ CORRECTION FINALE - Colonne commentaire_recp")
    print("=" * 60)

    fix_all_databases()

    print(f"\n{'='*60}")
    print("✅ CORRECTION TERMINÉE")
    print("\nLa colonne commentaire_recp est maintenant disponible !")
    print("Le mode résolution administrative devrait fonctionner.")
