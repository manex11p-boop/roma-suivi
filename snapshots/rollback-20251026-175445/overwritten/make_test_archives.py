




import datetime
import json
import pathlib
import sqlite3
import sys

from src.config import ARCHIVE_DB_PATH, db_file
from src.db.archives_sqlite import ensure_archive_db
from src.tools.auto_archiver import run_auto_archive


ROOT = pathlib.Path(__file__).resolve().parents[1]





if str(ROOT) not in sys.path:





    sys.path.insert(0, str(ROOT))








# --- utilitaires ---








def days_ago_iso(n: int) -> str:





    return (datetime.datetime.utcnow() - datetime.timedelta(days=n)).strftime(


        "%Y-%m-%d %H:%M:%S"


    )








def find_active_table(conn: sqlite3.Connection) -> str:





    # Essaie 'envois' d'abord





    cur = conn.execute(


        "SELECT name FROM sqlite_master WHERE type='table' AND name='envois'"


    )





    if cur.fetchone():





        return "envois"





    # Sinon, tente de trouver une table qui contient un champ 'statut'





    for (name,) in conn.execute("SELECT name FROM sqlite_master WHERE type='table'"):





        cols = {row[1] for row in conn.execute(f"PRAGMA table_info({name})")}





        if {"statut"} <= cols:





            return name





    raise SystemExit("Œ Table active introuvable (attendu: 'envois').")








def existing_columns(conn: sqlite3.Connection, table: str) -> set:





    return {row[1] for row in conn.execute(f"PRAGMA table_info({table})")}








def upsert_row(conn: sqlite3.Connection, table: str, row: dict, pk_field: str = "id"):





    cols = existing_columns(conn, table)





    data = {k: v for k, v in row.items() if k in cols}





    if pk_field in cols:





        # Supprime si existe dà©jà  (idempotent)





        conn.execute(f"DELETE FROM {table} WHERE {pk_field} = ?", (data[pk_field],))





    keys = ", ".join(data.keys())





    qms = ", ".join(["?"] * len(data))





    conn.execute(f"INSERT INTO {table} ({keys}) VALUES ({qms})", tuple(data.values()))








def main():





    out = {"status": "OK"}





    # Prà©pare 3 envois de test : Clà´turà© + Conforme + dates > 3 jours





    tests = []





    base_ids = ["ARCHTEST-001", "ARCHTEST-002", "ARCHTEST-003"]





    for i, base in enumerate(base_ids, start=1):





        tests.append(


            {


                "id": base,


                "reference": f"ARCH-DEMO-{i}",


                "expediteur": "admin",


                "destinataire": f"dest{i}",


                "statut": "Clà´turà©",


                "etat_reception": "Conforme",


                # Dates: 5, 6 et 7 jours en arrià¨re pour forcer l'archivage


                "date_envoi": days_ago_iso(6 + (i % 2)),


                "date_reception": days_ago_iso(5 + i),


                "poids_kg": 10.0 * i,


                "transporteur": f"trans{i}",


                "mode": "Route",


                "cout_transport": 50.0 * i,


                "synced": 0,


                # si ta table a created_at, on donne aussi une valeur ancienne :


                "created_at": days_ago_iso(7 + i),


            }


        )





    db_path = str(db_file())





    with sqlite3.connect(db_path) as c:





        c.row_factory = sqlite3.Row





        table = find_active_table(c)





        out["active_table"] = table





        # Injection idempotente des 3 envois





        for row in tests:





            upsert_row(c, table, row, pk_field="id")





        c.commit()





    # Lance l'auto-archivage (dà©place vers db/archives.db)





    ensure_archive_db()





    moved = run_auto_archive(dry_run=False)





    out["auto_archive"] = moved





    # Compte les lignes d'archives





    with sqlite3.connect(ARCHIVE_DB_PATH) as ca:





        ca.execute("CREATE TABLE IF NOT EXISTS archives (id TEXT PRIMARY KEY)")





        count = ca.execute("SELECT COUNT(*) FROM archives").fetchone()[0]





    out["archives_count"] = int(count)





    print(json.dumps(out, ensure_ascii=False, indent=2))








if __name__ == "__main__":





    main()


