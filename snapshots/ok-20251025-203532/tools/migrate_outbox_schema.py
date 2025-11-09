




# tools/migrate_outbox_schema.py





import os
import sqlite3


DB = os.environ.get("ROMA_DB", "roma.db")





con = sqlite3.connect(DB)





cur = con.cursor()








def has_col(table, col):





    cur.execute(f"PRAGMA table_info({table})")





    return any(r[1] == col for r in cur.fetchall())








cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='outbox';")





if not cur.fetchone():





    print("[migrate] Table 'outbox' absente †’ rien à  faire.")





else:





    changed = False





    for col, ddl in (


        ("payload_json", None),  # colonne dà©jà  prà©vue


        ("payload", "ALTER TABLE outbox ADD COLUMN payload TEXT"),


        ("table_name", "ALTER TABLE outbox ADD COLUMN table_name TEXT"),


        ("row_id", "ALTER TABLE outbox ADD COLUMN row_id TEXT"),


        ("status", "ALTER TABLE outbox ADD COLUMN status TEXT DEFAULT 'queued'"),


    ):





        if col and ddl and not has_col("outbox", col):





            cur.execute(ddl)





            print(f"[migrate] + {col}")





            changed = True





    if not changed:





        print("[migrate] Schà©ma dà©jà  à  jour.")





con.commit()





con.close()





print("[migrate] OK.")


