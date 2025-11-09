




from __future__ import annotations


"""Stockage local SQLite pour ROMA Suivi."""








import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Iterable

from base import DataStoreBase

from ..models.shipment import Shipment
from ..models.user import User


SCHEMA = """





CREATE TABLE IF NOT EXISTS envois (





    id TEXT PRIMARY KEY,





    type TEXT,





    description TEXT,





    expediteur TEXT,





    destinataire TEXT,





    adresse TEXT,





    date_envoi TEXT,





    date_prevue TEXT,





    statut TEXT,





    quantite_prevue REAL,





    quantite_recue REAL,





    ecart REAL,





    delai_calcule INTEGER,





    receptionnaire TEXT,





    date_reception TEXT,





    commentaire_reception TEXT,





    etat_reception TEXT,





    poids_kg REAL,





    transporteur TEXT,





    mode TEXT,





    cout_transport REAL,





    created_at TEXT,





    updated_at TEXT





);











CREATE TABLE IF NOT EXISTS utilisateurs (





    id TEXT PRIMARY KEY,





    nom TEXT,





    email TEXT UNIQUE,





    role TEXT,





    actif INTEGER,





    created_at TEXT,





    updated_at TEXT





);











CREATE TABLE IF NOT EXISTS audit_log (





    id TEXT PRIMARY KEY,





    objet TEXT,





    objet_id TEXT,





    action TEXT,





    par_user TEXT,





    details TEXT,





    created_at TEXT





);











CREATE TABLE IF NOT EXISTS mutations_queue (





    id INTEGER PRIMARY KEY AUTOINCREMENT,





    payload TEXT NOT NULL,





    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP





);





"""








class SQLiteDataStore(DataStoreBase):


    """Implà©mentation SQLite avec file de mutations."""





    def __init__(self, db_path: Path):





        self.db_path = db_path





        self._conn: sqlite3.Connection | None = None





    def connect(self) -> None:





        self.db_path.parent.mkdir(parents=True, exist_ok=True)





        self._conn = sqlite3.connect(str(self.db_path))





        self._conn.row_factory = sqlite3.Row





        for statement in SCHEMA.strip().split(";\n\n"):





            if statement.strip():





                self._conn.execute(statement)





        self._conn.commit()





    @contextmanager


    def _cursor(self):





        if self._conn is None:





            raise RuntimeError("Base SQLite non initialisà©e")





        cur = self._conn.cursor()





        try:





            yield cur





            self._conn.commit()





        finally:





            cur.close()





    def list_shipments(


        self, filters: dict[str, str] | None = None


    ) -> list[Shipment]:





        query = "SELECT * FROM envois"





        params: list = []





        if filters:





            clauses = []





            for key, value in filters.items():





                clauses.append(f"{key} LIKE ?")





                params.append(f"%{value}%")





            if clauses:





                query += " WHERE " + " AND ".join(clauses)





        query += " ORDER BY date_prevue ASC"





        with self._cursor() as cur:





            rows = cur.execute(query, params).fetchall()





        return [Shipment.from_dict(dict(row)) for row in rows]





    def get_shipment(self, shipment_id: str) -> Shipment | None:





        with self._cursor() as cur:





            row = cur.execute(


                "SELECT * FROM envois WHERE id = ?", (shipment_id,)


            ).fetchone()





        return Shipment.from_dict(dict(row)) if row else None





    def upsert_shipment(self, shipment: Shipment) -> Shipment:





        data = shipment.to_dict()





        columns = ", ".join(data.keys())





        placeholders = ":" + ", :".join(data.keys())





        with self._cursor() as cur:





            cur.execute(


                f"INSERT INTO envois ({columns}) VALUES ({placeholders})\n"


                "ON CONFLICT(id) DO UPDATE SET "


                + ", ".join(f"{k}=excluded.{k}" for k in data.keys() if k != "id"),


                data,


            )





        return shipment





    def delete_shipment(self, shipment_id: str) -> None:





        with self._cursor() as cur:





            cur.execute("DELETE FROM envois WHERE id = ?", (shipment_id,))





    def list_users(self) -> list[User]:





        with self._cursor() as cur:





            rows = cur.execute("SELECT * FROM utilisateurs WHERE actif = 1").fetchall()





        return [User(**dict(row)) for row in rows]





    def log_audit(


        self, objet: str, objet_id: str, action: str, par_user: str, details: dict


    ) -> None:





        payload = {


            "id": f"audit-{datetime.utcnow().isoformat()}",


            "objet": objet,


            "objet_id": objet_id,


            "action": action,


            "par_user": par_user,


            "details": json.dumps(details, ensure_ascii=False),


            "created_at": datetime.utcnow().isoformat(),


        }





        with self._cursor() as cur:





            cur.execute(


                "INSERT INTO audit_log (id, objet, objet_id, action, par_user, details, created_at)"


                " VALUES (:id, :objet, :objet_id, :action, :par_user, :details, :created_at)",


                payload,


            )





    def queue_mutation(self, mutation: dict) -> None:





        with self._cursor() as cur:





            cur.execute(


                "INSERT INTO mutations_queue (payload) VALUES (?)",


                (json.dumps(mutation),),


            )





    def fetch_mutations(self) -> list[dict]:





        with self._cursor() as cur:





            rows = cur.execute(


                "SELECT id, payload FROM mutations_queue ORDER BY id ASC"


            ).fetchall()





            cur.execute("DELETE FROM mutations_queue")





        return [json.loads(row["payload"]) for row in rows]





    def sync_changes(self, payloads: Iterable[dict]) -> None:





        for payload in payloads:





            mutation_type = payload.get("action")





            data = payload.get("data", {})





            if mutation_type == "delete":





                self.delete_shipment(data.get("id"))





            else:





                self.upsert_shipment(Shipment.from_dict(data))


