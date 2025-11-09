#!/usr/bin/env python3
"""
scripts/migrate_reception_fields.py

Migration idempotente pour ajouter les champs de réception manquants.
Supporte SQLite et PostgreSQL avec détection automatique du backend.

Usage:
    python scripts/migrate_reception_fields.py

Codes de retour:
    0: Succès - colonnes ajoutées ou déjà présentes
    1: Échec - erreur de migration
"""

import sqlite3
import sys
from pathlib import Path


# Ajouter le répertoire parent pour les imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from scripts.db_utils import (
    ensure_log_dir,
    get_backend,
    get_postgres_connection_string,
    get_sqlite_db_path,
    log_migration_action,
    table_has_column,
)


def migrate_sqlite_reception_fields() -> bool:
    """
    Ajoute les colonnes de réception à la table envois pour SQLite.

    Returns:
        True si succès, False sinon
    """
    db_path = get_sqlite_db_path()

    try:
        # Connexion à SQLite
        conn = sqlite3.connect(str(db_path))
        log_migration_action("Connexion SQLite établie", f"DB: {db_path}")

        # Définition des colonnes à ajouter
        columns_to_add = [
            ("quantite_recue", "REAL DEFAULT 0"),
            ("etat_reception", "TEXT DEFAULT 'Incomplet'"),
            ("commentaire_reception", "TEXT DEFAULT ''"),
        ]

        # Vérifier et ajouter chaque colonne
        columns_added = 0
        columns_existed = 0

        for column_name, column_def in columns_to_add:
            if table_has_column(conn, "envois", column_name):
                log_migration_action(f"Colonne {column_name} existe déjà", "Ignorée")
                columns_existed += 1
            else:
                try:
                    # Ajouter la colonne
                    sql = f"ALTER TABLE envois ADD COLUMN {column_name} {column_def}"
                    conn.execute(sql)
                    conn.commit()

                    log_migration_action(f"Colonne {column_name} ajoutée", f"Type: {column_def}")
                    columns_added += 1

                except sqlite3.Error as e:
                    log_migration_action(f"Erreur ajout {column_name}", f"SQLite Error: {e}")
                    conn.close()
                    return False

        # Vérification finale - compter les colonnes présentes
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(envois)")
        all_columns = cursor.fetchall()
        total_columns = len(all_columns)

        conn.close()

        # Résumé de migration
        log_migration_action(
            "Migration SQLite terminée",
            f"Ajoutées: {columns_added}, Existantes: {columns_existed}, Total: {total_columns} colonnes",
        )

        return True

    except Exception as e:
        log_migration_action("Erreur migration SQLite", f"Exception: {e}")
        return False


def migrate_postgres_reception_fields() -> bool:
    """
    Ajoute les colonnes de réception à la table envois pour PostgreSQL.

    Returns:
        True si succès, False sinon
    """
    conn_str = get_postgres_connection_string()

    if not conn_str:
        log_migration_action("Erreur PostgreSQL", "Chaîne de connexion non configurée")
        return False

    try:
        # Import psycopg2 seulement si nécessaire
        try:
            import psycopg2
        except ImportError:
            log_migration_action(
                "Erreur PostgreSQL", "psycopg2 non installé - pip install psycopg2-binary"
            )
            return False

        # Connexion PostgreSQL
        conn = psycopg2.connect(conn_str)
        conn.autocommit = True
        cursor = conn.cursor()

        log_migration_action("Connexion PostgreSQL établie", "Supabase/PostgreSQL")

        # Définition des colonnes à ajouter avec ADD COLUMN IF NOT EXISTS
        columns_to_add = [
            ("quantite_recue", "FLOAT DEFAULT 0"),
            ("etat_reception", "VARCHAR(50) DEFAULT 'Incomplet'"),
            ("commentaire_reception", "TEXT DEFAULT ''"),
        ]

        columns_added = 0

        for column_name, column_def in columns_to_add:
            try:
                # Utiliser ADD COLUMN IF NOT EXISTS (PostgreSQL 9.6+)
                sql = f"ALTER TABLE envois ADD COLUMN IF NOT EXISTS {column_name} {column_def}"
                cursor.execute(sql)

                # Vérifier si la colonne a été ajoutée ou existait déjà
                cursor.execute(
                    """
                    SELECT column_name
                    FROM information_schema.columns
                    WHERE table_name = 'envois' AND column_name = %s
                """,
                    (column_name,),
                )

                if cursor.fetchone():
                    # Impossible de savoir si elle existait déjà avec IF NOT EXISTS
                    # Considérer comme ajoutée pour simplifier
                    log_migration_action(f"Colonne {column_name} assurée", f"Type: {column_def}")
                    columns_added += 1
                else:
                    log_migration_action(
                        f"Erreur vérification {column_name}", "Colonne non trouvée après ajout"
                    )

            except Exception as e:
                log_migration_action(f"Erreur ajout {column_name}", f"PostgreSQL Error: {e}")
                conn.close()
                return False

        # Compter les colonnes totales
        cursor.execute(
            """
            SELECT COUNT(*)
            FROM information_schema.columns
            WHERE table_name = 'envois'
        """
        )
        total_columns = cursor.fetchone()[0]

        conn.close()

        # Résumé de migration
        log_migration_action(
            "Migration PostgreSQL terminée",
            f"Colonnes traitées: {columns_added}, Total: {total_columns} colonnes",
        )

        return True

    except Exception as e:
        log_migration_action("Erreur migration PostgreSQL", f"Exception: {e}")
        return False


def main() -> int:
    """
    Point d'entrée principal de la migration.

    Returns:
        Code de retour: 0 succès, 1 échec
    """
    print("🚀 Migration des champs de réception")
    print("=" * 50)

    # Assurer que le dossier logs existe
    log_dir = ensure_log_dir()
    print(f"📁 Logs: {log_dir}")

    # Détecter le backend
    backend = get_backend()
    log_migration_action(f"Backend détecté: {backend}")

    # Exécuter la migration appropriée
    success = False

    if backend == "sqlite":
        print("📊 Migration SQLite...")
        success = migrate_sqlite_reception_fields()
    elif backend == "postgres":
        print("🐘 Migration PostgreSQL...")
        success = migrate_postgres_reception_fields()
    else:
        log_migration_action(f"Backend non supporté: {backend}")
        return 1

    # Résultat final
    if success:
        print("\n✅ Migration réussie !")
        log_migration_action("Migration terminée avec succès")
        return 0
    else:
        print("\n❌ Migration échouée !")
        log_migration_action("Migration terminée avec erreur")
        return 1


if __name__ == "__main__":
    # Exécuter la migration et retourner le code approprié
    exit_code = main()
    sys.exit(exit_code)
