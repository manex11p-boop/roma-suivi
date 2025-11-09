import os
import sqlite3
import tempfile
from pathlib import Path

from src.data.local_repository import LocalRepository


DDL = """
CREATE TABLE envois (
    id TEXT PRIMARY KEY,
    statut TEXT,
    type_envoi TEXT,
    reference TEXT,
    ref TEXT,
    reference_no TEXT,
    description TEXT,
    expediteur TEXT,
    destinataire TEXT,
    adresse TEXT,
    date_envoi TEXT,
    quantite_prevue REAL,
    qte_recue REAL,
    ecart REAL,
    receptionnaire TEXT,
    date_reception TEXT,
    commentaire_recep TEXT,
    etat_recep TEXT,
    date_prevue TEXT,
    poids_kg REAL,
    transporteur TEXT,
    mode_transport TEXT,
    cout_transport REAL,
    updated_at REAL
);
"""


def make_db():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    conn = sqlite3.connect(path)
    conn.executescript(DDL)
    conn.commit()
    conn.close()
    return path


def test_create_with_minimal_payload_does_not_crash():
    db_path = make_db()
    try:
        repo = LocalRepository(db_path)
        # Minimal payload (even empty) should work thanks to defaults in create_envoi
        envoi_id = repo.create_envoi({})
        assert envoi_id and isinstance(envoi_id, str)

        # Listing should return at least one row and be a list of dicts
        rows = repo.get_all_envois()
        assert isinstance(rows, list)
        assert len(rows) >= 1
        assert isinstance(rows[0], dict)
        assert "reference" in rows[0]
    finally:
        try:
            Path(db_path).unlink(missing_ok=True)
        except Exception:
            pass
