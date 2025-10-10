# -*- coding: utf-8 -*-
"""Fichier de configuration minimal pour l'application.

Ce module fournit des utilitaires de base (résolution de chemins, quelques
variables d'environnement) et vise à rester compatible avec l'ancien code.
Il est volontairement conservateur : on définit les symboles nécessaires
pour éviter des erreurs de compilation dans l'arbre.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Union

try:
    from dotenv import load_dotenv, find_dotenv
except Exception:
    load_dotenv = None
    find_dotenv = None


# Racine du projet (par défaut : dossier parent du fichier)
ROOT_DIR: Path = Path(__file__).resolve().parent


def _env_bool(name: str, default: bool = False) -> bool:
    v = os.getenv(name)
    if v is None:
        return default
    return str(v).strip().lower() in ("1", "true", "yes", "on")


def _resolve_to_root(p: Union[str, os.PathLike]) -> Path:
    p = Path(p)
    if not p.is_absolute():
        p = ROOT_DIR / p
    return p.resolve()


# Chargement éventuel du .env si python-dotenv est présent
if load_dotenv and find_dotenv:
    try:
        load_dotenv(find_dotenv(), override=True)
    except Exception:
        # Ne pas échouer si dotnev n'est pas configuré
        pass


# ---------------------------------------------------------------------------
# Variables principales (valeurs par défaut raisonnables)
# ---------------------------------------------------------------------------
ROMA_DATASTORE: str = os.getenv("ROMA_DATASTORE", "sqlite").strip().lower()
DB_PATH: Path = _resolve_to_root(os.getenv("DB_PATH", "roma.db"))

LOG_DIR: Path = _resolve_to_root(os.getenv("LOG_DIR", ROOT_DIR / "logs"))
EXPORT_DIR: Path = _resolve_to_root(
    os.getenv("EXPORT_DIR", ROOT_DIR / "dist" / "exports")
)

APP_DEBUG: bool = _env_bool("APP_DEBUG", False)

DATE_FORMAT: str = os.getenv("DATE_FORMAT", "%Y-%m-%d")
ALLOWED_STATUSES: tuple[str, ...] = (
    "Nouveau",
    "En attente",
    "Action requise",
    "Conforme",
)


# Création des dossiers si nécessaire
for _d in (LOG_DIR, EXPORT_DIR):
    try:
        _d.mkdir(parents=True, exist_ok=True)
    except Exception:
        pass


def project_root() -> Path:
    """Retourne la racine du projet."""
    return ROOT_DIR


def db_file() -> Path:
    """Retourne le chemin vers le fichier sqlite utilisé localement."""
    return DB_PATH


if __name__ == "__main__":
    print("[config] ROOT_DIR =", ROOT_DIR)
    print("[config] ROMA_DATASTORE=", ROMA_DATASTORE)
    print("[config] DB_PATH =", DB_PATH)
    print("[config] LOG_DIR =", LOG_DIR, "exists=", LOG_DIR.exists())
    print("[config] EXPORT_DIR =", EXPORT_DIR, "exists=", EXPORT_DIR.exists())
    print("[config] APP_DEBUG =", APP_DEBUG)
    print("[config] DATE_FORMAT =", DATE_FORMAT)
    print("[config] STATUSES =", ALLOWED_STATUSES)
