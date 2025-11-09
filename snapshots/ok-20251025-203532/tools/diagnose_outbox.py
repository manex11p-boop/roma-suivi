




import os
import sqlite3


DB = os.environ.get("ROMA_DB", "roma.db")





con = sqlite3.connect(DB)





cur = con.cursor()








# Lister toutes les tables outbox





cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'outbox%'")





tables = [r[0] for r in cur.fetchall()]





print(f"Tables trouvà©es: {tables}")








# Pour chaque table, afficher sa structure





for table in tables:





    print(f"\n=== Structure de {table} ===")





    cur.execute(f"PRAGMA table_info({table})")





    cols = cur.fetchall()





    for col in cols:





        print(f"  {col[1]} ({col[2]})")





    # Compter les lignes





    cur.execute(f"SELECT COUNT(*) FROM {table}")





    count = cur.fetchone()[0]





    print(f"  †’ {count} lignes")








con.close()


