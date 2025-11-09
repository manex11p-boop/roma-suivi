




import json
import os
import sqlite3
import time


def _resolve_db():





    candidates = ("db/roma.db", "roma.db")





    for path in candidates:





        if os.path.exists(path) and os.path.getsize(path) > 0:





            return path





    parent = os.path.dirname(candidates[0])





    if parent:





        os.makedirs(parent, exist_ok=True)





    return candidates[0]








DB = _resolve_db()








def rows(query, args=()):





    con = sqlite3.connect(DB)





    con.row_factory = sqlite3.Row





    cur = con.cursor()





    cur.execute(query, args)





    data = [dict(r) for r in cur.fetchall()]





    con.close()





    return data








def main():





    items = rows(


        """





      SELECT id, op, table_name, status, retries, next_attempt_at, created_at, updated_at, last_error, payload_json





      FROM outbox ORDER BY id ASC





    """


    )





    print(f"Total outbox: {len(items)}")





    now = int(time.time())





    for r in items:





        wait = (r["next_attempt_at"] - now) if r.get("next_attempt_at") else 0





        print(


            f"[{r['id']}] {r['status']} retries={r['retries']} wait={wait}s table={r['table_name']}"


        )





        if r.get("last_error"):





            print("  last_error:", r["last_error"])





        try:





            pj = json.loads(r.get("payload_json") or "{}")





            print("  keys:", list(pj.keys()))





        except Exception:





            pass








if __name__ == "__main__":





    main()


