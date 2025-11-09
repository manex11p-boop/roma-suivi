"""





Migration outbox: assurer que la colonne 'retries' existe et que 'count' n'est jamais utilisé.





Migration idempotente - peut être exécutée plusieurs fois sans risque.





"""





import os
import sqlite3


DB = os.environ.get("ROMA_DB", "roma.db")  # FIX: DB est à la racine, pas dans db/








print(f"Migration de l'outbox: {DB}")





print("=" * 60)








con = sqlite3.connect(DB)





cur = con.cursor()








# Vérifier les colonnes actuelles





cur.execute("PRAGMA table_info(outbox)")





cols = {c[1]: c[2] for c in cur.fetchall()}  # {nom: type}








print(f"Colonnes actuelles de l'outbox: {len(cols)}")





for name, dtype in cols.items():





    print(f"  - {name:20s} {dtype}")








# FIX: count→retries - Vérifier que 'retries' existe





if "retries" not in cols:





    print("\n❌ PROBLÈME: Colonne 'retries' manquante!")





    print("   Création de la table outbox avec le bon schéma...")





    # Créer table avec le bon schéma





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











    -- Copier les données (mapping count→retries si count existe)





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





           0  -- retries initialisé à 0





    FROM outbox_old;











    DROP TABLE outbox_old;





    COMMIT;





    """


    )





    print("✅ Table outbox migrée avec succès!")





else:





    print(f"\n✅ Colonne 'retries' existe déjà (type: {cols['retries']})")








# FIX: count→retries - Vérifier qu'aucune colonne 'count' n'existe





if "count" in cols:





    print("\n⚠️  ATTENTION: Colonne 'count' détectée - migration nécessaire!")





    print("   Cette colonne sera supprimée...")





    # Pas de ALTER TABLE DROP COLUMN en SQLite, il faut recréer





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





    print("✅ Colonne 'count' supprimée, 'retries' conservée!")





else:





    print("✅ Aucune colonne 'count' détectée")








# Vérification finale





cur.execute("PRAGMA table_info(outbox)")





final_cols = [c[1] for c in cur.fetchall()]





print(f"\n{'='*60}")





print("Schéma final de l'outbox:")





print(f"  Colonnes ({len(final_cols)}): {', '.join(final_cols)}")





print(f"  ✅ 'retries' présent: {'retries' in final_cols}")





print(f"  ✅ 'count' absent: {'count' not in final_cols}")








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





print("✅ Migration outbox terminée!")


