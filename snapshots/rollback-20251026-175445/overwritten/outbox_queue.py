




import json
import sqlite3
import time


DB = "db/roma.db"








def enqueue_envoi(payload: dict):





    con = sqlite3.connect(DB)





    cur = con.cursor()





    now = int(time.time())





    cur.execute(


        """





        INSERT INTO outbox (op, payload_json, table_name, status, created_at, updated_at, retries)





        VALUES (?, ?, ?, 'queued', ?, ?, 0)





    """,


        ("insert", json.dumps(payload, ensure_ascii=False), "envois", now, now),


    )





    con.commit()





    con.close()


