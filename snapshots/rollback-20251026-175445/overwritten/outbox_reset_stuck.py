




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








con = sqlite3.connect(DB)





cur = con.cursor()





now = int(time.time())





cur.execute(


    "UPDATE outbox SET next_attempt_at=? WHERE status='queued' AND (next_attempt_at IS NULL OR next_attempt_at>?)",


    (now, now + 5),


)





print("Rows touched:", cur.rowcount)





con.commit()





con.close()


