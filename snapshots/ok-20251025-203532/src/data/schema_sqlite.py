




"""





schema_sqlite.py — Schéma SQLite local pour ROMA suivi





Exécution: py -m src.data.schema_sqlite





"""





from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path

# lire DB_PATH depuis la config centrale
from src.config import db_file


SCHEMA_VERSION = 1








SQL_CREATE_TABLES = [


    (


        "envois",


        """





        CREATE TABLE IF NOT EXISTS envois (





            id                TEXT PRIMARY KEY,





            type              TEXT,





            description       TEXT,





            expediteur        TEXT,





            destinataire      TEXT,





            adresse           TEXT,





            date_envoi        TEXT,





            statut            TEXT NOT NULL DEFAULT 'Nouveau',





            quantite_prevue   REAL,





            quantite_recue    REAL,





            ecart             REAL,





            receptionnaire    TEXT,





            date_reception    TEXT,





            commentaire_reception TEXT,





            etat_reception    TEXT,





            date_prevue       TEXT,





            poids_kg          REAL,





            transporteur      TEXT,





            mode              TEXT,





            cout_transport    REAL,





            created_at        TEXT DEFAULT (datetime('now')),





            updated_at        TEXT





        );





    """,


    ),


    (


        "utilisateurs",


        """





        CREATE TABLE IF NOT EXISTS utilisateurs (





            id            TEXT PRIMARY KEY,





            nom           TEXT NOT NULL,





            role          TEXT,





            email         TEXT,





            telephone     TEXT,





            actif         INTEGER NOT NULL DEFAULT 1,





            created_at    TEXT DEFAULT (datetime('now')),





            updated_at    TEXT





        );





    """,


    ),


    (


        "meta",


        """





        CREATE TABLE IF NOT EXISTS meta (





            key   TEXT PRIMARY KEY,





            value TEXT





        );





    """,


    ),


]








SQL_INDEXES = [


    (


        "idx_envois_statut",


        "CREATE INDEX IF NOT EXISTS idx_envois_statut ON envois(statut)",


    ),


    (


        "idx_envois_date_prevue",


        "CREATE INDEX IF NOT EXISTS idx_envois_date_prevue ON envois(date_prevue)",


    ),


    (


        "idx_envois_dest",


        "CREATE INDEX IF NOT EXISTS idx_envois_dest ON envois(destinataire)",


    ),


    (


        "idx_envois_date_envoi",


        "CREATE INDEX IF NOT EXISTS idx_envois_date_envoi ON envois(date_envoi)",


    ),


]








def apply_schema(path: Path | None = None) -> Path:





    db_path = path or db_file()





    db_path.parent.mkdir(parents=True, exist_ok=True)





    with sqlite3.connect(db_path) as conn:





        cur = conn.cursor()





        cur.execute("PRAGMA journal_mode=WAL;")





        cur.execute("PRAGMA foreign_keys=ON;")





        for _, sql in SQL_CREATE_TABLES:





            cur.execute(sql)





        for _, sql in SQL_INDEXES:





            cur.execute(sql)





        cur.execute(


            "INSERT OR REPLACE INTO meta(key,value) VALUES(?,?)",


            ("schema_version", str(SCHEMA_VERSION)),


        )





        cur.execute(


            "INSERT OR REPLACE INTO meta(key,value) VALUES(?,?)",


            ("updated_at", datetime.utcnow().isoformat(timespec="seconds")),


        )





        conn.commit()





    return db_path








if __name__ == "__main__":





    p = apply_schema()





    print("[schema] Schéma appliqué sur:", p)


