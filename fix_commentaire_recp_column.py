#!/usr/bin/env python3
"""
Script de diagnostic de la base de données SQLite
Agent Code Mentor - Analyse du schéma et ajout de colonne commentaire_recp
"""

import sqlite3
import os


def diagnose_database():
    """Diagnostic complet de la base de données"""

    db_files = ["data.db", "data/envois.db", "data/roma.db"]

    for db_file in db_files:
        print(f"\n=== DIAGNOSTIC : {db_file} ===")

        if not os.path.exists(db_file):
            print(f"❌ Fichier {db_file} n'existe pas")
            continue

        try:
            conn = sqlite3.connect(db_file)
            cursor = conn.cursor()

            # Lister les tables
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = cursor.fetchall()
            print(f"📋 Tables: {[t[0] for t in tables]}")

            # Si table envois existe, analyser sa structure
            if any("envois" in str(t) for t in tables):
                cursor.execute("PRAGMA table_info(envois)")
                columns = cursor.fetchall()
                print(f"\n🔍 COLONNES TABLE ENVOIS ({len(columns)} colonnes):")
                for col in columns:
                    print(f"  • {col[1]} ({col[2]}) - NULL:{bool(col[3])}")

                # Vérifier si commentaire_recp existe
                column_names = [col[1] for col in columns]
                if "commentaire_recp" in column_names:
                    print("✅ Colonne commentaire_recp EXISTE")
                else:
                    print("❌ Colonne commentaire_recp MANQUANTE")

                # Chercher colonnes similaires
                comment_cols = [
                    name for name in column_names if "comment" in name.lower()
                ]
                if comment_cols:
                    print(f"📝 Colonnes commentaire existantes: {comment_cols}")

            conn.close()

        except Exception as e:
            print(f"❌ Erreur avec {db_file}: {e}")


def add_missing_column():
    """Ajouter la colonne commentaire_recp si manquante"""

    # Déterminer quelle base de données utiliser
    db_file = "data.db"
    if not os.path.exists(db_file):
        print("❌ data.db n'existe pas, vérification des alternatives...")
        return False

    try:
        conn = sqlite3.connect(db_file)
        cursor = conn.cursor()

        # Vérifier si la table envois existe
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='envois'"
        )
        table_exists = cursor.fetchone()

        if not table_exists:
            print("❌ Table 'envois' n'existe pas dans data.db")
            conn.close()
            return False

        # Vérifier si la colonne existe déjà
        cursor.execute("PRAGMA table_info(envois)")
        columns = cursor.fetchall()
        column_names = [col[1] for col in columns]

        if "commentaire_recp" in column_names:
            print("✅ Colonne commentaire_recp existe déjà !")
            conn.close()
            return True

        # Ajouter la colonne manquante
        print("🔧 Ajout de la colonne commentaire_recp...")
        cursor.execute("ALTER TABLE envois ADD COLUMN commentaire_recp TEXT NULL")
        conn.commit()

        # Vérifier que l'ajout a réussi
        cursor.execute("PRAGMA table_info(envois)")
        new_columns = cursor.fetchall()
        new_column_names = [col[1] for col in new_columns]

        if "commentaire_recp" in new_column_names:
            print("✅ Colonne commentaire_recp ajoutée avec succès !")
            conn.close()
            return True
        else:
            print("❌ Échec de l'ajout de la colonne")
            conn.close()
            return False

    except Exception as e:
        print(f"❌ Erreur lors de l'ajout de colonne: {e}")
        return False


if __name__ == "__main__":
    print("🛠️ AGENT CODE MENTOR - Diagnostic Base de Données")
    print("=" * 60)

    # Phase 1: Diagnostic
    diagnose_database()

    # Phase 2: Correction
    print(f"\n{'='*60}")
    print("🔧 PHASE DE CORRECTION")
    success = add_missing_column()

    if success:
        print(
            "\n✅ SUCCÈS: Colonne commentaire_recp prête pour la résolution administrative !"
        )
    else:
        print("\n❌ ÉCHEC: Intervention manuelle requise")

    print("\n🔄 Diagnostic final:")
    diagnose_database()
