#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
logging_config.py

Configuration centralisée du système de logging pour ROMA Suivi
- Rotation des logs
- Niveaux multiples 
- Formatage structuré
- Support des tracebacks
"""

import logging
import logging.handlers
from pathlib import Path
from datetime import datetime
from typing import Optional
import sys
import os


def setup_app_logging(log_dir: Optional[Path] = None, log_level: int = logging.INFO) -> logging.Logger:
    """
    Configure le système de logging pour l'application ROMA Suivi.
    
    Args:
        log_dir: Dossier pour les logs (défaut: logs/ à la racine projet)
        log_level: Niveau de log (défaut: INFO)
        
    Returns:
        Logger configuré prêt à l'usage
    """
    # Résoudre le dossier de logs
    if log_dir is None:
        project_root = Path(__file__).parent
        log_dir = project_root / "logs"
    
    log_dir.mkdir(parents=True, exist_ok=True)
    
    # Configuration du logger principal
    logger = logging.getLogger('roma_suivi')
    logger.setLevel(log_level)
    
    # Éviter la duplication des handlers
    if logger.handlers:
        return logger
    
    # Format des logs avec contexte enrichi
    formatter = logging.Formatter(
        fmt='[%(asctime)s] %(levelname)-8s %(name)s:%(lineno)d - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Handler fichier principal avec rotation (5 x 1MB)
    app_log_path = log_dir / "app.log"
    file_handler = logging.handlers.RotatingFileHandler(
        app_log_path,
        maxBytes=1024*1024,  # 1MB
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    # Handler fichier erreurs uniquement
    error_log_path = log_dir / "errors.log" 
    error_handler = logging.handlers.RotatingFileHandler(
        error_log_path,
        maxBytes=1024*1024,  # 1MB
        backupCount=3,
        encoding='utf-8'
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(formatter)
    logger.addHandler(error_handler)
    
    # Handler console en développement
    if os.getenv('APP_DEBUG', '0') == '1':
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.DEBUG)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
    
    # Log d'initialisation
    logger.info("=== ROMA Suivi - Logging initialisé ===")
    logger.info(f"Niveau de log: {logging.getLevelName(log_level)}")
    logger.info(f"Dossier logs: {log_dir}")
    logger.info(f"Fichier principal: {app_log_path}")
    logger.info(f"Fichier erreurs: {error_log_path}")
    
    return logger


def log_user_action(logger: logging.Logger, action: str, user: str = "unknown", 
                   envoi_id: Optional[str] = None, details: Optional[str] = None) -> None:
    """
    Log une action utilisateur avec contexte enrichi.
    
    Args:
        logger: Logger configuré
        action: Type d'action (ex: "mark_received", "create_envoi")
        user: Nom utilisateur
        envoi_id: ID envoi concerné (optionnel)
        details: Détails supplémentaires (optionnel)
    """
    context_parts = [f"USER:{user}", f"ACTION:{action}"]
    
    if envoi_id:
        context_parts.append(f"ENVOI_ID:{envoi_id}")
        
    if details:
        context_parts.append(f"DETAILS:{details}")
        
    context = " | ".join(context_parts)
    logger.info(f"[USER_ACTION] {context}")


def log_database_operation(logger: logging.Logger, operation: str, table: str,
                          record_id: Optional[str] = None, success: bool = True,
                          error: Optional[str] = None) -> None:
    """
    Log une opération de base de données.
    
    Args:
        logger: Logger configuré
        operation: Type d'opération (SELECT, UPDATE, INSERT, DELETE)
        table: Table concernée
        record_id: ID enregistrement (optionnel)
        success: Succès de l'opération
        error: Message d'erreur si échec
    """
    status = "SUCCESS" if success else "FAILED"
    context_parts = [f"DB_{operation}", f"TABLE:{table}", f"STATUS:{status}"]
    
    if record_id:
        context_parts.append(f"ID:{record_id}")
        
    context = " | ".join(context_parts)
    
    if success:
        logger.info(f"[DATABASE] {context}")
    else:
        logger.error(f"[DATABASE] {context} | ERROR:{error}")


def log_exception_with_context(logger: logging.Logger, exc: Exception, 
                              action: str = "unknown", context: Optional[dict] = None) -> None:
    """
    Log une exception avec contexte détaillé et traceback.
    
    Args:
        logger: Logger configuré
        exc: Exception capturée
        action: Action en cours lors de l'exception
        context: Contexte supplémentaire (dict)
    """
    import traceback
    
    context_str = ""
    if context:
        context_parts = [f"{k}:{v}" for k, v in context.items()]
        context_str = f" | CONTEXT: {' | '.join(context_parts)}"
    
    logger.error(f"[EXCEPTION] ACTION:{action} | TYPE:{type(exc).__name__} | MSG:{str(exc)}{context_str}")
    logger.error(f"[TRACEBACK]\n{traceback.format_exc()}")


# Logger global pour l'application
app_logger = None

def get_app_logger() -> logging.Logger:
    """Retourne le logger de l'application (singleton)"""
    global app_logger
    if app_logger is None:
        app_logger = setup_app_logging()
    return app_logger


if __name__ == "__main__":
    # Test du système de logging
    logger = setup_app_logging()
    
    logger.info("Test du système de logging")
    logger.warning("Message d'avertissement")
    logger.error("Message d'erreur")
    
    # Test logging actions utilisateur
    log_user_action(logger, "mark_received", "test_user", "ENVOI-001", "Quantité: 10")
    
    # Test logging base de données
    log_database_operation(logger, "UPDATE", "envois", "ENVOI-001", True)
    log_database_operation(logger, "SELECT", "envois", success=False, error="Connexion timeout")
    
    # Test logging exception
    try:
        raise ValueError("Test exception")
    except Exception as e:
        log_exception_with_context(logger, e, "test_action", {"user": "test", "id": "123"})
    
    print("✅ Tests de logging terminés - Vérifiez le dossier logs/")