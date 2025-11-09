




import json
import pathlib
import sqlite3
import sys

from src.config import ARCHIVE_DB_PATH, db_file


ROOT = pathlib.Path(__file__).resolve().parents[1]





if str(ROOT) not in sys.path:





    sys.path.insert(0, str(ROOT))








def find_active_table(c):





    cur = c.execute(


        "SELECT name FROM sqlite_master WHERE type='table' AND name='envois'"


    )





    if cur.fetchone():





        return "envois"





    for (name,) in c.execute("SELECT name FROM sqlite_master WHERE type='table'"):





        cols = {r[1] for r in c.execute(f"PRAGMA table_info({name})")}





        if "statut" in cols:





            return name





    raise SystemExit("Table active introuvable.")








def main():





    out = {"status": "OK", "deleted": 0}





    main_db = str(db_file())





    with sqlite3.connect(main_db) as c, sqlite3.connect(ARCHIVE_DB_PATH) as ca:





        active = find_active_table(c)





        ids = [row[0] for row in ca.execute("SELECT id FROM archives")]





        if not ids:





            print(json.dumps(out))





            return





        q = ",".join("?" * len(ids))





        cur = c.execute(f"DELETE FROM {active} WHERE id IN ({q})", ids)





        out["deleted"] = cur.rowcount if cur.rowcount is not None else 0





    print(json.dumps(out))








if __name__ == "__main__":





    main()


