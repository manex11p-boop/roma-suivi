"""Configuration du logging rotatif local et distant."""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional

from .datastore.base import DataStoreBase


def configure_logging(base_dir: Path, remote_store: Optional[DataStoreBase] = None) -> logging.Logger:
    """Configure un logger rotatif et retourne l'instance."""

    logs_dir = base_dir / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    log_file = logs_dir / "roma.log"

    logger = logging.getLogger("roma")
    logger.setLevel(logging.INFO)

    if not any(isinstance(h, RotatingFileHandler) for h in logger.handlers):
        handler = RotatingFileHandler(log_file, maxBytes=1_000_000, backupCount=5, encoding="utf-8")
        formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    logger.info("Logger initialisé")

    if remote_store:
        try:
            remote_store.log_audit("systeme", "-", "startup", "system", {"message": "Client démarré"})
        except Exception:  # pragma: no cover - toléré sans réseau
            logger.warning("Audit Supabase indisponible")

    return logger
