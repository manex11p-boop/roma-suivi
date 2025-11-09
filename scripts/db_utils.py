#!/usr/bin/env python3
"""
scripts/db_utils.py

Utilitaires pour détection backend et gestion de base de données
Utilisé par les scripts de migration et maintenance
"""

import os
import sqlite3
from pathlib import Path
from typing import Literal, Union


def get_backend() -> Literal["sqlite", "postgres"]:
    """
    Détecte le backend de base de données via les variables d'environnement.

    Returns:
        "postgres" si POSTGRES_URL ou SUPABASE_URL définie
        "sqlite" par défaut
    """
    # Vérifier PostgreSQL/Supabase
    postgres_url = os.getenv("POSTGRES_URL", "").strip()
    supabase_url = os.getenv("SUPABASE_URL", "").strip()

    if postgres_url or supabase_url:
        return "postgres"

    # SQLite par défaut
    return "sqlite"


def ensure_log_dir() -> Path:
    """
    Assure que le dossier logs/ existe et retourne son chemin.

    Returns:
        Path vers le dossier logs/
    """
    # Remonter au dossier racine du projet
    project_root = Path(__file__).parent.parent
    log_dir = project_root / "logs"

    # Créer si n'existe pas
    log_dir.mkdir(parents=True, exist_ok=True)

    return log_dir


def table_has_column(conn: sqlite3.Connection, table: str, column: str) -> bool:
    """
    Vérifie si une table SQLite contient une colonne spécifique.

    Args:
        conn: Connection SQLite active
        table: Nom de la table
        column: Nom de la colonne à vérifier

    Returns:
        True si la colonne existe, False sinon
    """
    try:
        cursor = conn.cursor()
        cursor.execute(f"PRAGMA table_info({table})")
        columns = cursor.fetchall()

        # PRAGMA table_info retourne (cid, name, type, notnull, dflt_value, pk)
        column_names = [col[1] for col in columns]
        return column.lower() in [name.lower() for name in column_names]

    except sqlite3.Error:
        return False


def get_sqlite_db_path() -> Path:
    """
    Retourne le chemin vers le fichier SQLite depuis la config.

    Returns:
        Path vers le fichier de base SQLite
    """
    # Vérifier variables d'environnement d'abord
    db_path_env = os.getenv("DB_PATH", "").strip()
    if db_path_env:
        path = Path(db_path_env)
        if path.is_absolute():
            return path
        else:
            # Chemin relatif depuis la racine projet
            return Path(__file__).parent.parent / db_path_env

    # Priorité : datastore.sqlite (utilisé par l'application)
    project_root = Path(__file__).parent.parent
    main_db = project_root / "datastore.sqlite"
    if main_db.exists():
        return main_db

    # Fallback : chercher des fichiers SQLite courants
    sqlite_candidates = [
        "datastore.sqlite",  # Priorité absolue
        "roma.db",
        "suivi.db",
        "envois.db",
        "data.db",
        "app.db",
    ]

    for candidate in sqlite_candidates:
        db_file = project_root / candidate
        if db_file.exists():
            return db_file

    # Dernier recours : datastore.sqlite (sera créé si nécessaire)
    return project_root / "datastore.sqlite"


def get_postgres_connection_string() -> Union[str, None]:
    """
    Retourne la chaîne de connexion PostgreSQL/Supabase.

    Returns:
        Chaîne de connexion ou None si non configuré
    """
    # Essayer POSTGRES_URL d'abord
    postgres_url = os.getenv("POSTGRES_URL", "").strip()
    if postgres_url:
        return postgres_url

    # Essayer de construire depuis Supabase
    supabase_url = os.getenv("SUPABASE_URL", "").strip()
    supabase_key = os.getenv("SUPABASE_SERVICE_ROLE", "").strip()

    if supabase_url and supabase_key:
        # Extraire l'ID du projet depuis l'URL Supabase
        # Format: https://abcdefg.supabase.co
        try:
            project_id = supabase_url.split("//")[1].split(".")[0]
            # Construire URL PostgreSQL directe (port 5432 par défaut)
            return f"postgresql://postgres:{supabase_key}@db.{project_id}.supabase.co:5432/postgres"
        except (IndexError, AttributeError):
            pass

    return None


def log_migration_action(action: str, details: str = "") -> None:
    """
    Journalise une action de migration avec horodatage ISO.

    Args:
        action: Description de l'action
        details: Détails supplémentaires optionnels
    """
    from datetime import datetime

    log_dir = ensure_log_dir()
    log_file = log_dir / "migrations.log"

    timestamp = datetime.now().isoformat()
    log_line = f"[{timestamp}] {action}"
    if details:
        log_line += f" - {details}"
    log_line += "\n"

    # Écrire dans le fichier de log
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(log_line)

    # Aussi afficher sur stdout
    print(f"📝 {log_line.strip()}")


if __name__ == "__main__":
    # Test des utilitaires
    print("🔍 Test des utilitaires de base de données")
    print("=" * 50)

    backend = get_backend()
    print(f"Backend détecté: {backend}")

    log_dir = ensure_log_dir()
    print(f"Dossier logs: {log_dir}")

    if backend == "sqlite":
        db_path = get_sqlite_db_path()
        print(f"Fichier SQLite: {db_path}")
        print(f"Existe: {db_path.exists()}")
    else:
        conn_str = get_postgres_connection_string()
        print(f"Connexion PostgreSQL: {'✅ Configurée' if conn_str else '❌ Non configurée'}")

    # Test du logging
    log_migration_action("Test des utilitaires", "Vérification du bon fonctionnement")
