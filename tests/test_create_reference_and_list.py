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


def test_create_reference_then_list_contains_reference():
    db_path = make_db()
    try:
        repo = LocalRepository(db_path)
        envoi_id = repo.create_envoi({"reference": "T-REF-001"})
        assert envoi_id

        rows = repo.get_all_envois()
        assert isinstance(rows, list)
        # Au moins 1 ligne et la clé canonique 'reference' présente
        assert any(r.get("reference") == "T-REF-001" for r in rows)
    finally:
        try:
            Path(db_path).unlink(missing_ok=True)
        except Exception:
            pass
