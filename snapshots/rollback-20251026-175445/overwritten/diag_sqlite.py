




"""Diagnostic du schà©ma SQLite local"""








import sqlite3
import sys


db = sys.argv[1] if len(sys.argv) > 1 else "db/roma.db"





con = sqlite3.connect(db)





cur = con.cursor()








print("=" * 60)





print("== envois (SQLite) ==")





print("=" * 60)





for c in cur.execute("PRAGMA table_info('envois')"):





    print(c)  # (cid, name, type, notnull, dflt_value, pk)








print("\n" + "=" * 60)





print("== outbox (SQLite) ==")





print("=" * 60)





for c in cur.execute("PRAGMA table_info('outbox')"):





    print(c)  # (cid, name, type, notnull, dflt_value, pk)








con.close()





print("\nœ… Diagnostic SQLite terminà©")


