# -*- coding: utf-8 -*-
"""
config.py — Configuration locale pour ROMA suivi (sans Supabase)
- Charge .env si présent (python-dotenv)
- Définit les chemins (SQLite, logs, exports)
- Crée automatiquement les dossiers nécessaires
"""
from __future__ import annotations
import os
from pathlib import Path

try:
    from dotenv import load_dotenv, find_dotenv  # pip install python-dotenv
except Exception:
    load_dotenv = None
    find_dotenv = None

# Dossiers racine
SRC_DIR: Path = Path(__file__).resolve().parent
ROOT_DIR: Path = SRC_DIR.parent

# Charger .env si disponible
if load_dotenv and find_dotenv:
    load_dotenv(find_dotenv(), override=True)


def _env_bool(name: str, default: bool = False) -> bool:
    v = os.getenv(name)
    if v is None:
        return default
    return str(v).strip().lower() in ("1", "true", "yes", "on")


def _resolve_to_root(p: str | os.PathLike[str]) -> Path:
    p = Path(p)
    if not p.is_absolute():
        p = ROOT_DIR / p
    return p.resolve()


# Variables principales (local)
ROMA_DATASTORE: str = os.getenv("ROMA_DATASTORE", "sqlite").strip().lower()
DB_PATH: Path = _resolve_to_root(os.getenv("DB_PATH", "roma.db"))
LOG_DIR: Path = _resolve_to_root(os.getenv("LOG_DIR", ROOT_DIR / "logs"))
EXPORT_DIR: Path = _resolve_to_root(
    os.getenv("EXPORT_DIR", ROOT_DIR / "dist" / "exports")
)
APP_DEBUG: bool = _env_bool("APP_DEBUG", False)

# Paramètres métiers utiles
DATE_FORMAT: str = os.getenv("DATE_FORMAT", "%Y-%m-%d")
ALLOWED_STATUSES = ("Nouveau", "En attente", "Action requise", "Conforme")

# Créer dossiers si absents
for _d in (LOG_DIR, EXPORT_DIR):
    _d.mkdir(parents=True, exist_ok=True)


# Petits helpers
def project_root() -> Path:
    return ROOT_DIR


def db_file() -> Path:
    return DB_PATH


if __name__ == "__main__":
    print("[config] ROOT_DIR     =", ROOT_DIR)
    print("[config] ROMA_DATASTORE=", ROMA_DATASTORE)
    print("[config] DB_PATH      =", DB_PATH)
    print("[config] LOG_DIR      =", LOG_DIR, "exists=", LOG_DIR.exists())
    print("[config] EXPORT_DIR   =", EXPORT_DIR, "exists=", EXPORT_DIR.exists())
    print("[config] APP_DEBUG    =", APP_DEBUG)
    print("[config] DATE_FORMAT  =", DATE_FORMAT)
    print("[config] STATUSES     =", ALLOWED_STATUSES)
