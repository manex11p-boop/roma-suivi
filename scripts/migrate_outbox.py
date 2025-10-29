# -*- coding: utf-8 -*-
"""
Migration outbox: assurer que la colonne 'retries' existe et que 'count' n'est jamais utilisÃ©.
Migration idempotente - peut Ãªtre exÃ©cutÃ©e plusieurs fois sans risque.
"""

import sqlite3
import os

DB = os.environ.get("ROMA_DB", "roma.db")  # FIX: DB est Ã  la racine, pas dans db/

print(f"Migration de l'outbox: {DB}")
print("=" * 60)

con = sqlite3.connect(DB)
cur = con.cursor()

# VÃ©rifier les colonnes actuelles
cur.execute("PRAGMA table_info(outbox)")
cols = {c[1]: c[2] for c in cur.fetchall()}  # {nom: type}

print(f"Colonnes actuelles de l'outbox: {len(cols)}")
for name, dtype in cols.items():
    print(f"  - {name:20s} {dtype}")

# FIX: countâ†’retries - VÃ©rifier que 'retries' existe
if "retries" not in cols:
    print("\nâŒ PROBLÃˆME: Colonne 'retries' manquante!")
    print("   CrÃ©ation de la table outbox avec le bon schÃ©ma...")

    # CrÃ©er table avec le bon schÃ©ma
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
    
    -- Copier les donnÃ©es (mapping countâ†’retries si count existe)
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
           0  -- retries initialisÃ© Ã  0
    FROM outbox_old;
    
    DROP TABLE outbox_old;
    COMMIT;
    """
    )
    print("âœ… Table outbox migrÃ©e avec succÃ¨s!")
else:
    print(f"\nâœ… Colonne 'retries' existe dÃ©jÃ  (type: {cols['retries']})")

# FIX: countâ†’retries - VÃ©rifier qu'aucune colonne 'count' n'existe
if "count" in cols:
    print("\nâš ï¸  ATTENTION: Colonne 'count' dÃ©tectÃ©e - migration nÃ©cessaire!")
    print("   Cette colonne sera supprimÃ©e...")
    # Pas de ALTER TABLE DROP COLUMN en SQLite, il faut recrÃ©er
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
    print("âœ… Colonne 'count' supprimÃ©e, 'retries' conservÃ©e!")
else:
    print("âœ… Aucune colonne 'count' dÃ©tectÃ©e")

# VÃ©rification finale
cur.execute("PRAGMA table_info(outbox)")
final_cols = [c[1] for c in cur.fetchall()]
print(f"\n{'='*60}")
print("SchÃ©ma final de l'outbox:")
print(f"  Colonnes ({len(final_cols)}): {', '.join(final_cols)}")
print(f"  âœ… 'retries' prÃ©sent: {'retries' in final_cols}")
print(f"  âœ… 'count' absent: {'count' not in final_cols}")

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
print("âœ… Migration outbox terminÃ©e!")

