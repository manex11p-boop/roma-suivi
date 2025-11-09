#!/usr/bin/env python3
"""
fix_null_dates.py - Script idempotent pour ajouter deleted_at et logger les références NULL

Fonctionnalités:
- Ajoute la colonne deleted_at si absente (SQLite: TEXT NULL)
- Log les IDs des enregistrements avec reference NULL/vide dans logs/data_warnings.log
- Idempotent: peut être exécuté plusieurs fois sans effet de bord

Usage:
    python scripts/fix_null_dates.py
    ou
    python -m scripts.fix_null_dates
"""

from __future__ import annotations

import sqlite3
import sys
from datetime import datetime
from pathlib import Path


# Configuration des chemins
PROJECT_ROOT = Path(__file__).parent.parent
DATABASE_PATH = PROJECT_ROOT / "roma.db"
LOGS_DIR = PROJECT_ROOT / "logs"
DATA_WARNINGS_LOG = LOGS_DIR / "data_warnings.log"


def ensure_logs_directory():
    """Crée le répertoire logs s'il n'existe pas"""
    LOGS_DIR.mkdir(exist_ok=True)


def log_warning(message: str):
    """Log un avertissement dans le fichier data_warnings.log avec timestamp"""
    ensure_logs_directory()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(DATA_WARNINGS_LOG, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] {message}\n")


def check_database_exists() -> bool:
    """Vérifie que la base de données existe"""
    if not DATABASE_PATH.exists():
        print(f"❌ Base de données non trouvée: {DATABASE_PATH}")
        return False
    return True


def check_column_exists(cursor: sqlite3.Cursor, table: str, column: str) -> bool:
    """Vérifie si une colonne existe dans une table"""
    cursor.execute(f"PRAGMA table_info({table})")
    columns = [row[1] for row in cursor.fetchall()]
    return column in columns


def add_deleted_at_column(cursor: sqlite3.Cursor) -> bool:
    """Ajoute la colonne deleted_at si elle n'existe pas. Retourne True si ajoutée."""
    if check_column_exists(cursor, "envois", "deleted_at"):
        print("✅ Colonne deleted_at existe déjà")
        return False

    print("➕ Ajout de la colonne deleted_at...")
    try:
        cursor.execute("ALTER TABLE envois ADD COLUMN deleted_at TEXT NULL")
        print("✅ Colonne deleted_at ajoutée avec succès")
        log_warning("SCHEMA: Colonne deleted_at ajoutée à la table envois")
        return True
    except sqlite3.Error as e:
        print(f"❌ Erreur lors de l'ajout de deleted_at: {e}")
        log_warning(f"ERROR: Impossible d'ajouter deleted_at - {e}")
        raise


def check_null_references(cursor: sqlite3.Cursor) -> list[str]:
    """Trouve tous les enregistrements avec reference NULL ou vide"""

    # Vérifier d'abord si la colonne reference existe
    if not check_column_exists(cursor, "envois", "reference"):
        print("⚠️  Colonne reference n'existe pas, ignorer les vérifications de référence")
        log_warning("WARNING: Colonne reference absente de la table envois")
        return []

    try:
        # Rechercher les références NULL ou vides
        cursor.execute(
            """
            SELECT id, reference, description, statut
            FROM envois
            WHERE reference IS NULL OR reference = '' OR TRIM(reference) = ''
        """
        )

        null_refs = cursor.fetchall()

        if not null_refs:
            print("✅ Aucun enregistrement avec référence NULL/vide trouvé")
            return []

        print(f"⚠️  {len(null_refs)} enregistrement(s) avec référence NULL/vide trouvé(s)")

        # Logger chaque enregistrement
        log_warning(
            f"DATA_CHECK: Début vérification - {len(null_refs)} références NULL/vides détectées"
        )

        for record in null_refs:
            envoi_id, reference, description, statut = record
            ref_display = reference if reference else "(NULL/vide)"
            desc_short = (
                (description[:30] + "...")
                if description and len(description) > 30
                else (description or "(pas de description)")
            )

            warning_msg = f"NULL_REFERENCE: ID={envoi_id}, ref={ref_display}, desc={desc_short}, statut={statut}"
            log_warning(warning_msg)
            print(f"  📝 {envoi_id}: ref={ref_display} - {desc_short}")

        log_warning(f"DATA_CHECK: Fin vérification - {len(null_refs)} références problématiques")

        return [record[0] for record in null_refs]  # Retourner les IDs

    except sqlite3.Error as e:
        error_msg = f"ERROR: Erreur lors de la vérification des références - {e}"
        print(f"❌ {error_msg}")
        log_warning(error_msg)
        raise


def get_database_stats(cursor: sqlite3.Cursor) -> dict:
    """Collecte des statistiques sur la base de données"""
    stats = {}

    try:
        # Nombre total d'envois
        cursor.execute("SELECT COUNT(*) FROM envois")
        stats["total_envois"] = cursor.fetchone()[0]

        # Nombre d'envois avec deleted_at NULL (actifs)
        if check_column_exists(cursor, "envois", "deleted_at"):
            cursor.execute("SELECT COUNT(*) FROM envois WHERE deleted_at IS NULL")
            stats["envois_actifs"] = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM envois WHERE deleted_at IS NOT NULL")
            stats["envois_supprimes"] = cursor.fetchone()[0]
        else:
            stats["envois_actifs"] = stats["total_envois"]
            stats["envois_supprimes"] = 0

        # Nombre d'envois avec référence NULL/vide (si colonne existe)
        if check_column_exists(cursor, "envois", "reference"):
            cursor.execute(
                """
                SELECT COUNT(*) FROM envois
                WHERE reference IS NULL OR reference = '' OR TRIM(reference) = ''
            """
            )
            stats["references_problematiques"] = cursor.fetchone()[0]
        else:
            stats["references_problematiques"] = "N/A (colonne absente)"

    except sqlite3.Error as e:
        print(f"⚠️  Erreur lors du calcul des statistiques: {e}")
        stats["error"] = str(e)

    return stats


def main():
    """Point d'entrée principal du script"""

    print("🔧 Fix Null Dates - Script idempotent")
    print(f"📁 Base de données: {DATABASE_PATH}")
    print(f"📋 Logs: {DATA_WARNINGS_LOG}")
    print()

    # Vérification préliminaire
    if not check_database_exists():
        sys.exit(1)

    ensure_logs_directory()
    log_warning("SCRIPT_START: fix_null_dates.py démarré")

    try:
        # Connexion à la base de données
        with sqlite3.connect(DATABASE_PATH) as conn:
            cursor = conn.cursor()

            print("📊 Statistiques initiales:")
            initial_stats = get_database_stats(cursor)
            for key, value in initial_stats.items():
                print(f"   {key}: {value}")
            print()

            # 1. Ajouter la colonne deleted_at si nécessaire
            deleted_at_added = add_deleted_at_column(cursor)

            # 2. Vérifier les références NULL/vides
            null_ref_ids = check_null_references(cursor)

            # Commit des changements (ajout colonne seulement)
            if deleted_at_added:
                conn.commit()
                print("✅ Modifications de schéma commitées")

            print()
            print("📊 Statistiques finales:")
            final_stats = get_database_stats(cursor)
            for key, value in final_stats.items():
                print(f"   {key}: {value}")

            # Résumé
            print()
            print("📝 Résumé:")
            if deleted_at_added:
                print("  ✅ Colonne deleted_at ajoutée")
            else:
                print("  ℹ️  Colonne deleted_at déjà présente")

            if null_ref_ids:
                print(f"  ⚠️  {len(null_ref_ids)} références problématiques loggées")
                print(f"  📋 Détails dans: {DATA_WARNINGS_LOG}")
            else:
                print("  ✅ Aucune référence problématique trouvée")

            log_warning("SCRIPT_END: fix_null_dates.py terminé avec succès")
            print("\n✅ Script terminé avec succès")

    except sqlite3.Error as e:
        error_msg = f"FATAL_ERROR: Erreur SQLite - {e}"
        log_warning(error_msg)
        print(f"❌ {error_msg}")
        sys.exit(1)

    except Exception as e:
        error_msg = f"FATAL_ERROR: Erreur inattendue - {e}"
        log_warning(error_msg)
        print(f"❌ {error_msg}")
        sys.exit(1)


if __name__ == "__main__":
    main()
