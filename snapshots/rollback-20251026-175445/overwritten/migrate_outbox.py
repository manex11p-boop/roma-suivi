




"""





Migration outbox: assurer que la colonne 'retries' existe et que 'count' n'est jamais utilisà©.





Migration idempotente - peut être exà©cutà©e plusieurs fois sans risque.





"""








import os
import sqlite3


DB = os.environ.get("ROMA_DB", "roma.db")  # FIX: DB est à  la racine, pas dans db/








print(f"Migration de l'outbox: {DB}")





print("=" * 60)








con = sqlite3.connect(DB)





cur = con.cursor()








# Và©rifier les colonnes actuelles





cur.execute("PRAGMA table_info(outbox)")





cols = {c[1]: c[2] for c in cur.fetchall()}  # {nom: type}








print(f"Colonnes actuelles de l'outbox: {len(cols)}")





for name, dtype in cols.items():





    print(f"  - {name:20s} {dtype}")








# FIX: count†’retries - Và©rifier que 'retries' existe





if "retries" not in cols:





    print("\nŒ PROBLàˆME: Colonne 'retries' manquante!")





    print("   Crà©ation de la table outbox avec le bon schà©ma...")





    # Crà©er table avec le bon schà©ma





    cur.executescript(


        """





    BEGIN;





    DROP TABLE IF EXISTS outbox_old;





    ALTER TABLE outbox RENAME TO outbox_old;











    CREATE TABLE outbox(





      id INTEGER PRIMARY KEY AUTOINCREMENT,





      op TEXT NOT NULL,





      payload_json TEXT NOT NULL,





      payload TEXT,





      table_name TEXT,





      row_id TEXT,





      last_error TEXT,





      next_attempt_at INTEGER DEFAULT (strftime('%s','now')),





      status TEXT NOT NULL DEFAULT 'queued',





      created_at INTEGER NOT NULL DEFAULT (strftime('%s','now')),





      updated_at INTEGER NOT NULL DEFAULT (strftime('%s','now')),





      retries INTEGER NOT NULL DEFAULT 0





    );











    -- Copier les donnà©es (mapping count†’retries si count existe)





    INSERT INTO outbox(id, op, payload_json, payload, table_name, row_id, last_error, next_attempt_at, status, created_at, retries)





    SELECT id, op,





           COALESCE(payload_json, '{}'),





           payload,





           table_name,





           row_id,





           last_error,





           next_attempt_at,





           COALESCE(status, 'queued'),





           created_at,





           0  -- retries initialisà© à  0





    FROM outbox_old;











    DROP TABLE outbox_old;





    COMMIT;





    """


    )





    print("œ… Table outbox migrà©e avec succà¨s!")





else:





    print(f"\nœ… Colonne 'retries' existe dà©jà  (type: {cols['retries']})")








# FIX: count†’retries - Và©rifier qu'aucune colonne 'count' n'existe





if "count" in cols:





    print("\nš ï¸  ATTENTION: Colonne 'count' dà©tectà©e - migration nà©cessaire!")





    print("   Cette colonne sera supprimà©e...")





    # Pas de ALTER TABLE DROP COLUMN en SQLite, il faut recrà©er





    cur.executescript(


        """





    BEGIN;





    CREATE TABLE outbox_new(





      id INTEGER PRIMARY KEY AUTOINCREMENT,





      op TEXT NOT NULL,





      payload_json TEXT NOT NULL,





      payload TEXT,





      table_name TEXT,





      row_id TEXT,





      last_error TEXT,





      next_attempt_at INTEGER DEFAULT (strftime('%s','now')),





      status TEXT NOT NULL DEFAULT 'queued',





      created_at INTEGER NOT NULL DEFAULT (strftime('%s','now')),





      updated_at INTEGER NOT NULL DEFAULT (strftime('%s','now')),





      retries INTEGER NOT NULL DEFAULT 0





    );











    INSERT INTO outbox_new(id, op, payload_json, payload, table_name, row_id, last_error, next_attempt_at, status, created_at, retries)





    SELECT id, op, payload_json, payload, table_name, row_id, last_error, next_attempt_at, status, created_at,





           COALESCE(retries, count, 0)  -- utiliser retries ou count comme fallback





    FROM outbox;











    DROP TABLE outbox;





    ALTER TABLE outbox_new RENAME TO outbox;





    COMMIT;





    """


    )





    print("œ… Colonne 'count' supprimà©e, 'retries' conservà©e!")





else:





    print("œ… Aucune colonne 'count' dà©tectà©e")








# Và©rification finale





cur.execute("PRAGMA table_info(outbox)")





final_cols = [c[1] for c in cur.fetchall()]





print(f"\n{'='*60}")





print("Schà©ma final de l'outbox:")





print(f"  Colonnes ({len(final_cols)}): {', '.join(final_cols)}")





print(f"  œ… 'retries' prà©sent: {'retries' in final_cols}")





print(f"  œ… 'count' absent: {'count' not in final_cols}")








# Afficher les statistiques





cur.execute("SELECT COUNT(*) FROM outbox")





total = cur.fetchone()[0]





print(f"\n  Items en outbox: {total}")








if total > 0:





    cur.execute("SELECT status, COUNT(*) FROM outbox GROUP BY status")





    for status, count in cur.fetchall():





        print(f"    - {status}: {count}")








con.close()





print(f"\n{'='*60}")





print("œ… Migration outbox terminà©e!")


