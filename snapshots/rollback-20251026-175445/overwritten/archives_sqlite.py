




# src/db/archives_sqlite.py





import sqlite3
from typing import Any, Dict, Iterable

from src.config import ARCHIVE_DB_PATH


ARCHIVE_SCHEMA = """





CREATE TABLE IF NOT EXISTS archives (





  id TEXT PRIMARY KEY,





  reference TEXT,





  expediteur TEXT,





  destinataire TEXT,





  statut TEXT,





  etat_reception TEXT,





  date_envoi TEXT,





  date_reception TEXT,





  date_archivage TEXT,





  poids_kg REAL,





  transporteur TEXT,





  mode TEXT,





  cout_transport REAL,





  synced INTEGER DEFAULT 0





);





"""








def ensure_archive_db():





    # sà©curità©: crà©e la DB et le schà©ma si besoin





    with sqlite3.connect(ARCHIVE_DB_PATH) as c:





        c.executescript(ARCHIVE_SCHEMA)








def bulk_insert(rows: Iterable[Dict[str, Any]]):





    if not rows:





        return 0





    with sqlite3.connect(ARCHIVE_DB_PATH) as c:





        cols = [


            "id",


            "reference",


            "expediteur",


            "destinataire",


            "statut",


            "etat_reception",


            "date_envoi",


            "date_reception",


            "date_archivage",


            "poids_kg",


            "transporteur",


            "mode",


            "cout_transport",


            "synced",


        ]





        sql = f"INSERT OR IGNORE INTO archives ({','.join(cols)}) VALUES ({','.join(['?']*len(cols))})"





        data = []





        for r in rows:





            data.append([r.get(k) for k in cols])





        c.executemany(sql, data)





        return c.total_changes


