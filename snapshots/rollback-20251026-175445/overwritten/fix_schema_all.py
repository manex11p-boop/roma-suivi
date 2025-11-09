




import os
import sqlite3


def resolve_db_path() -> str:





    candidates = ("db/roma.db", "roma.db")





    for path in candidates:





        if os.path.exists(path) and os.path.getsize(path) > 0:





            return path





    parent = os.path.dirname(candidates[0])





    if parent:





        os.makedirs(parent, exist_ok=True)





    return candidates[0]








DB_PATH = resolve_db_path()








def connect():





    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)





    return sqlite3.connect(DB_PATH)








def pragma_cols(cur, table):





    cur.execute(f"PRAGMA table_info('{table}')")





    return {


        r[1]: (r[2], r[3], r[4], r[5]) for r in cur.fetchall()


    }  # name -> (type, notnull, dflt, pk)








def ensure_outbox(con):





    cur = con.cursor()





    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='outbox'")





    if not cur.fetchone():





        cur.executescript(


            """





        CREATE TABLE IF NOT EXISTS outbox (





            id INTEGER PRIMARY KEY AUTOINCREMENT,





            op TEXT NOT NULL,





            payload_json TEXT NOT NULL,





            payload TEXT,





            table_name TEXT,





            last_error TEXT,





            next_attempt_at INTEGER,





            status TEXT NOT NULL DEFAULT 'queued',





            created_at INTEGER NOT NULL DEFAULT (strftime('%s','now')),





            updated_at INTEGER NOT NULL DEFAULT (strftime('%s','now')),





            retries INTEGER NOT NULL DEFAULT 0





        );





        """


        )





        print("œ… outbox crà©à©e.")





    else:





        cols = pragma_cols(cur, "outbox")





        # Remplacement legacy: 'count' †’ 'retries'





        if "count" in cols and "retries" not in cols:





            cur.executescript(


                """





            BEGIN;





            CREATE TABLE outbox_new(





                id INTEGER PRIMARY KEY AUTOINCREMENT,





                op TEXT NOT NULL,





                payload_json TEXT NOT NULL,





                payload TEXT,





                table_name TEXT,





                last_error TEXT,





                next_attempt_at INTEGER,





                status TEXT NOT NULL DEFAULT 'queued',





                created_at INTEGER NOT NULL DEFAULT (strftime('%s','now')),





                updated_at INTEGER NOT NULL DEFAULT (strftime('%s','now')),





                retries INTEGER NOT NULL DEFAULT 0





            );





            INSERT INTO outbox_new(id, op, payload_json, payload, table_name, last_error, next_attempt_at, status, created_at, updated_at, retries)





            SELECT id, op, payload_json, payload, table_name, last_error, next_attempt_at, status, created_at, updated_at, 0 FROM outbox;





            DROP TABLE outbox;





            ALTER TABLE outbox_new RENAME TO outbox;





            COMMIT;





            """


            )





            print("œ… outbox migrà©e (count†’retries).")





        else:





            print("œ… outbox OK (schà©ma compatible).")








def ensure_envois_aliases(con):





    cur = con.cursor()





    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='envois'")





    if not cur.fetchone():





        raise SystemExit(


            "Œ Table 'envois' introuvable. Crà©e-la d€™abord (migrations du projet)."


        )





    cols = pragma_cols(cur, "envois")





    added = []





    # Alias demandà©s par l'app





    if "poids" not in cols:





        cur.execute("ALTER TABLE envois ADD COLUMN poids REAL;")





        added.append("poids REAL (alias de poids_kg)")





    if "cout" not in cols:





        cur.execute("ALTER TABLE envois ADD COLUMN cout REAL;")





        added.append("cout REAL (alias de cout_transport)")





    con.commit()





    if added:





        print("œ… envois: colonnes ajoutà©es †’ " + ", ".join(added))





    else:





        print("œ… envois: colonnes dà©jà  prà©sentes (poids, cout).")








def print_schema(con):





    cur = con.cursor()





    def dump(table):





        try:





            cur.execute(f"PRAGMA table_info('{table}')")





            rows = cur.fetchall()





            if not rows:





                print(f"€” {table}: (vide)")





                return





            print(f"\n== {table} ==")





            for r in rows:





                print(f"{r[0]:>2}  {r[1]:25} {r[2]}")





        except Exception as e:





            print(f"Erreur dump {table}: {e}")





    dump("envois")





    dump("outbox")








if __name__ == "__main__":





    con = connect()





    try:





        ensure_outbox(con)





        ensure_envois_aliases(con)





        print_schema(con)





    finally:





        con.close()





    print("\nœ… Fix schà©ma terminà©.")


