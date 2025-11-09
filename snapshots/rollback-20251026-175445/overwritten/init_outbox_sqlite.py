




# tools/init_outbox_sqlite.py





import os
import sqlite3


DB = os.environ.get("ROMA_DB", "roma.db")





con = sqlite3.connect(DB)





cur = con.cursor()








cur.execute(


    """





CREATE TABLE IF NOT EXISTS outbox (





  id INTEGER PRIMARY KEY AUTOINCREMENT,





  op TEXT NOT NULL,





  payload_json TEXT,





  created_at TEXT DEFAULT CURRENT_TIMESTAMP,





  retries INTEGER DEFAULT 0,





  last_error TEXT,





  next_attempt_at REAL DEFAULT (strftime('%s','now'))





);





"""


)








cur.execute("PRAGMA table_info(outbox)")





cols = [r[1] for r in cur.fetchall()]





for col, ddl in (


    ("payload", "ALTER TABLE outbox ADD COLUMN payload TEXT"),


    ("table_name", "ALTER TABLE outbox ADD COLUMN table_name TEXT"),


    ("row_id", "ALTER TABLE outbox ADD COLUMN row_id TEXT"),


    ("status", "ALTER TABLE outbox ADD COLUMN status TEXT DEFAULT 'queued'"),


):





    if col not in cols:





        cur.execute(ddl)








con.commit()





con.close()





print("OK - outbox initialisà©e/upgrade :", DB)


