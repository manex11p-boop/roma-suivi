




"""





DataStore SQLite pour ROMA suivi (local, sans Supabase)





Exécution: py -m src.data.datastore_sqlite





"""





from __future__ import annotations

import sqlite3
from dataclasses import asdict, dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Any

from src.config import DATE_FORMAT, db_file


def _connect(db_path: Path | None = None) -> sqlite3.Connection:





    path = db_path or db_file()





    conn = sqlite3.connect(path)





    conn.row_factory = sqlite3.Row





    conn.execute("PRAGMA foreign_keys=ON;")





    return conn








@dataclass


class Envoi:





    id: str





    type: str | None = None





    description: str | None = None





    expediteur: str | None = None





    destinataire: str | None = None





    adresse: str | None = None





    date_envoi: str | None = None





    statut: str = "Nouveau"





    quantite_prevue: float | None = None





    quantite_recue: float | None = None





    ecart: float | None = None





    receptionnaire: str | None = None





    date_reception: str | None = None





    commentaire_reception: str | None = None





    etat_reception: str | None = None





    date_prevue: str | None = None





    poids_kg: float | None = None





    transporteur: str | None = None





    mode: str | None = None





    cout_transport: float | None = None





    created_at: str | None = None





    updated_at: str | None = None








class DataStore:





    def __init__(self, db_path: Path | None = None) -> None:





        self.db_path = db_path or db_file()





        self.db_path.parent.mkdir(parents=True, exist_ok=True)





    def insert_envoi(self, e: Envoi) -> None:





        payload = asdict(e)





        if e.quantite_prevue is not None and e.quantite_recue is not None:





            payload["ecart"] = float(e.quantite_recue) - float(e.quantite_prevue)





        now = datetime.utcnow().isoformat(timespec="seconds")





        payload["created_at"] = payload.get("created_at") or now





        payload["updated_at"] = payload.get("updated_at") or now





        keys = ",".join(payload.keys())





        qmarks = ",".join(["?"] * len(payload))





        values = list(payload.values())





        with _connect(self.db_path) as con:





            con.execute(f"INSERT INTO envois({keys}) VALUES({qmarks})", values)





            con.commit()





    def update_envoi(self, id: str, changes: dict[str, Any]) -> int:





        if not changes:





            return 0





        changes = dict(changes)





        changes["updated_at"] = datetime.utcnow().isoformat(timespec="seconds")





        sets = ", ".join([f"{k}=?" for k in changes.keys()])





        values = list(changes.values()) + [id]





        with _connect(self.db_path) as con:





            cur = con.execute(f"UPDATE envois SET {sets} WHERE id=?", values)





            con.commit()





            return cur.rowcount





    def delete_envoi(self, id: str) -> int:





        with _connect(self.db_path) as con:





            cur = con.execute("DELETE FROM envois WHERE id=?", (id,))





            con.commit()





            return cur.rowcount





    def get_envois(


        self, q: str | None = None, statut: str | None = None, limit: int | None = None


    ) -> list[dict]:





        sql = ["SELECT * FROM envois"]





        where, args = [], []





        if q:





            like = f"%{q}%"





            where.append(


                "(id LIKE ? OR description LIKE ? OR expediteur LIKE ? OR destinataire LIKE ?)"


            )





            args += [like, like, like, like]





        if statut:





            where.append("statut = ?")





            args.append(statut)





        if where:





            sql.append("WHERE " + " AND ".join(where))





        sql.append("ORDER BY date_prevue ASC, created_at DESC")





        if limit:





            sql.append("LIMIT ?")





            args.append(int(limit))





        query = " ".join(sql)





        with _connect(self.db_path) as con:





            cur = con.execute(query, args)





            return [dict(r) for r in cur.fetchall()]





    def get_stats(self) -> dict:





        today = date.today().strftime(DATE_FORMAT)





        with _connect(self.db_path) as con:





            total = con.execute("SELECT COUNT(*) FROM envois").fetchone()[0]





            overdue = con.execute(


                "SELECT COUNT(*) FROM envois WHERE statut!='Conforme' AND date_prevue IS NOT NULL AND date(date_prevue) < date(?)",


                (today,),


            ).fetchone()[0]





        return {"total": total, "overdue": overdue}








if __name__ == "__main__":





    # petit test rapide





    from datetime import date





    ds = DataStore()





    now = datetime.utcnow().strftime("%Y%m%d%H%M%S")





    eid = f"TEST-{now}"





    ds.insert_envoi(


        Envoi(


            id=eid,


            description="Colis démo",


            expediteur="Magasin A",


            destinataire="Chantier B",


            statut="En attente",


            date_prevue=date.today().strftime(DATE_FORMAT),


            quantite_prevue=10,


            quantite_recue=8,


        )


    )





    print("[demo] insert ok", eid)





    print("[demo] stats:", ds.get_stats())





    ds.update_envoi(eid, {"statut": "Conforme", "quantite_recue": 10})





    one = ds.get_envois(q=eid, limit=1)





    print("[demo] after update:", one[0]["statut"] if one else None)





    ds.delete_envoi(eid)





    print("[demo] deleted:", eid)


