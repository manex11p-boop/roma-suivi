"""
Test pour vérifier que quantite_prevue circule correctement du create au list.
"""

import sqlite3
import tempfile
import os
import pytest
from src.data.local_repository import LocalRepository


def test_quantite_prevue_create_and_list():
    """
    Vérifie que quantite_prevue est correctement insérée et récupérée.

    Scénario:
    1. Créer une base SQLite temporaire avec la colonne qte_prevue
    2. Créer un envoi avec quantite_prevue=55
    3. Lister les envois
    4. Vérifier que l'envoi contient quantite_prevue=55
    """
    # Créer une base temporaire
    with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".db") as f:
        db_path = f.name

    try:
        # Créer la table avec la colonne qte_prevue (nom réel dans la DB)
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE envois (
                id TEXT PRIMARY KEY,
                type TEXT,
                reference TEXT,
                ref TEXT,
                statut TEXT,
                qte_prevue REAL DEFAULT 0,
                type_envoi TEXT,
                description TEXT,
                expediteur TEXT,
                destinataire TEXT,
                adresse TEXT,
                date_envoi TEXT,
                qte_recue REAL DEFAULT 0,
                ecart REAL DEFAULT 0,
                receptionnaire TEXT,
                date_reception TEXT,
                commentaire_recep TEXT,
                etat_recep TEXT,
                date_prevue TEXT,
                poids_kg REAL DEFAULT 0,
                transporteur TEXT,
                mode_transport TEXT,
                cout_transport REAL DEFAULT 0,
                created_at TEXT,
                updated_at REAL,
                synced INTEGER DEFAULT 0,
                deleted_at REAL,
                device_id TEXT,
                quantite_recue REAL DEFAULT 0,
                etat_reception TEXT,
                commentaire_reception TEXT
            )
        """
        )
        conn.commit()
        conn.close()

        # Créer le repository
        repo = LocalRepository(db_path=db_path)

        # Créer un envoi avec quantite_prevue=55
        envoi_id = repo.create_envoi(
            {
                "reference": "UT-QTP-001",
                "quantite_prevue": 55.0,
                "expediteur": "Test Sender",
                "destinataire": "Test Receiver",
                "statut": "En attente",
            }
        )

        # Vérifier que l'ID a été généré
        assert envoi_id is not None
        assert envoi_id.startswith("env_")

        # Lister les envois
        envois = repo.get_all_envois()

        # Vérifier qu'il y a au moins un envoi
        assert len(envois) == 1

        # Vérifier que l'envoi contient quantite_prevue=55
        envoi = envois[0]
        assert envoi["reference"] == "UT-QTP-001"

        # La requête liste utilise l'alias "quantite_prevue"
        assert "quantite_prevue" in envoi, f"Keys: {list(envoi.keys())}"
        assert envoi["quantite_prevue"] == 55.0, f"Got: {envoi['quantite_prevue']}"

    finally:
        # Nettoyer la base temporaire
        if os.path.exists(db_path):
            os.remove(db_path)


def test_quantite_prevue_column_detection():
    """
    Vérifie que le repository détecte correctement la colonne qte_prevue.
    """
    # Créer une base temporaire
    with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".db") as f:
        db_path = f.name

    try:
        # Créer la table avec qte_prevue
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE envois (
                id TEXT PRIMARY KEY,
                qte_prevue REAL DEFAULT 0,
                updated_at REAL
            )
        """
        )
        conn.commit()
        conn.close()

        # Créer le repository
        repo = LocalRepository(db_path=db_path)

        # Vérifier que la colonne a été détectée
        assert hasattr(repo, "_qte_prevue_col")
        assert repo._qte_prevue_col == "qte_prevue"

    finally:
        # Nettoyer
        if os.path.exists(db_path):
            os.remove(db_path)


def test_quantite_prevue_missing_column_warning(caplog):
    """
    Vérifie qu'un WARNING est émis si aucune colonne n'existe.
    """
    import logging

    # Créer une base temporaire SANS colonne qte_prevue
    with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".db") as f:
        db_path = f.name

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE envois (
                id TEXT PRIMARY KEY,
                updated_at REAL
            )
        """
        )
        conn.commit()
        conn.close()

        # Créer le repository avec capture des logs
        with caplog.at_level(logging.WARNING):
            repo = LocalRepository(db_path=db_path)

        # Vérifier que _qte_prevue_col est None
        assert repo._qte_prevue_col is None

        # Vérifier qu'un warning a été émis
        assert any("quantité prévue" in record.message.lower() for record in caplog.records)

    finally:
        # Nettoyer
        if os.path.exists(db_path):
            os.remove(db_path)
