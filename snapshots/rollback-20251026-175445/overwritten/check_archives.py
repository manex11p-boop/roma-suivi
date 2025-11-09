




import json
import pathlib
import sqlite3
import sys
from datetime import datetime


ROOT = pathlib.Path(__file__).resolve().parents[1]





if str(ROOT) not in sys.path:





    sys.path.insert(0, str(ROOT))








def main():





    from src.config import ARCHIVE_DB_PATH





    out = {"status": "OK", "timestamp": datetime.now().isoformat(timespec="seconds")}





    try:





        with sqlite3.connect(ARCHIVE_DB_PATH) as c:





            cur = c.cursor()





            # và©rifie si la table existe





            cur.execute(


                "SELECT name FROM sqlite_master WHERE type='table' AND name='archives'"


            )





            exists = cur.fetchone() is not None





            out["table_exists"] = exists





            if exists:





                cur.execute("SELECT COUNT(*) FROM archives")





                out["count"] = int(cur.fetchone()[0] or 0)





            else:





                out["count"] = 0





    except Exception as e:





        out["status"] = "ERROR"





        out["error"] = str(e)





    print(json.dumps(out, ensure_ascii=False, indent=2))








if __name__ == "__main__":





    main()


