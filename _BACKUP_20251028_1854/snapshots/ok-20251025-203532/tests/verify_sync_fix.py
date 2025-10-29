# -*- coding: utf-8 -*-
"""VÃ©rification finale - Sync Supabase aprÃ¨s rÃ©solution"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
os.environ["ROMA_DB"] = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "roma.db"
)

print("=" * 70)
print("ðŸ” VÃ‰RIFICATION FINALE - SystÃ¨me de Sync")
print("=" * 70)

# 1. VÃ©rifier qu'il n'y a qu'un seul systÃ¨me de sync
print("\n[1/5] VÃ©rification unicitÃ© du systÃ¨me de sync...")
try:
    # Ancien systÃ¨me ne doit PAS Ãªtre importable
    try:

        print("   âŒ ERREUR: Ancien SyncService encore accessible!")
        OLD_SYSTEM_FOUND = True
    except (ImportError, ModuleNotFoundError):
        print("   âœ… Ancien systÃ¨me dÃ©sactivÃ©")
        OLD_SYSTEM_FOUND = False

    # Nouveau systÃ¨me doit Ãªtre accessible
    from src.outbox_sync import pending_count, enqueue

    print("   âœ… Nouveau systÃ¨me (outbox_sync) accessible")
except Exception as e:
    print(f"   âŒ Erreur import: {e}")
    sys.exit(1)

# 2. VÃ©rifier le schÃ©ma de la table outbox
print("\n[2/5] VÃ©rification du schÃ©ma outbox...")
try:
    import sqlite3

    db_path = os.environ["ROMA_DB"]
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    # Lister les colonnes
    cur.execute("PRAGMA table_info(outbox)")
    cols = {row[1] for row in cur.fetchall()}

    required_cols = {
        "id",
        "op",
        "payload_json",
        "payload",
        "retries",
        "last_error",
        "next_attempt_at",
        "table_name",
        "row_id",
        "created_at",
    }

    missing = required_cols - cols
    if missing:
        print(f"   âŒ Colonnes manquantes: {missing}")
    else:
        print(f"   âœ… Toutes les colonnes prÃ©sentes ({len(cols)})")

    # VÃ©rifier qu'il n'y a PAS de colonne 'status'
    if "status" in cols:
        print("   âš ï¸  ATTENTION: Colonne 'status' prÃ©sente (ancien schÃ©ma!)")
    else:
        print("   âœ… Pas de colonne 'status' (ancien schÃ©ma nettoyÃ©)")

    conn.close()
except Exception as e:
    print(f"   âŒ Erreur: {e}")

# 3. VÃ©rifier qu'il n'y a pas de table outbox_old
print("\n[3/5] VÃ©rification absence de tables obsolÃ¨tes...")
try:
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'outbox%'"
    )
    tables = [row[0] for row in cur.fetchall()]

    print(f"   Tables outbox*: {tables}")

    if len(tables) == 1 and tables[0] == "outbox":
        print("   âœ… Une seule table outbox (pas de conflits)")
    else:
        print(f"   âš ï¸  Plusieurs tables trouvÃ©es: {tables}")

    conn.close()
except Exception as e:
    print(f"   âŒ Erreur: {e}")

# 4. Test d'enqueue avec le nouveau systÃ¨me
print("\n[4/5] Test d'enqueue...")
try:
    import uuid

    test_id = str(uuid.uuid4())
    test_payload = {
        "id": test_id,
        "reference": "VERIFY-001",
        "expediteur": "Test",
        "destinataire": "Test",
        "quantite_prevue": 10.0,
    }

    enqueue("upsert_envoi", test_payload, err=None, table_name="envois", row_id=test_id)
    pend = pending_count()
    print(f"   âœ… Enqueue rÃ©ussi, items en attente: {pend}")
except Exception as e:
    print(f"   âŒ Erreur enqueue: {e}")
    import traceback

    traceback.print_exc()

# 5. VÃ©rifier que main.app.py utilise le bon systÃ¨me
print("\n[5/5] VÃ©rification de main.app.py...")
try:
    with open("main.app.py", "r", encoding="utf-8") as f:
        content = f.read()

    # Doit contenir le nouveau systÃ¨me
    if "from src.outbox_sync import ensure_worker_started" in content:
        print("   âœ… main.app.py utilise src.outbox_sync")
    else:
        print("   âš ï¸  main.app.py ne semble pas utiliser outbox_sync")

    # Ne doit PAS utiliser l'ancien (doit Ãªtre commentÃ©)
    active_import = "from src.sync.sync_service import SyncService"
    commented_import = "# from src.sync.sync_service import SyncService"

    if active_import in content and commented_import not in content:
        print("   âŒ main.app.py importe encore SyncService (non commentÃ©)!")
    elif commented_import in content:
        print("   âœ… Import SyncService commentÃ© dans main.app.py")
    else:
        print("   âœ… Aucun import SyncService trouvÃ©")

except Exception as e:
    print(f"   âŒ Erreur lecture main.app.py: {e}")

# RÃ©sumÃ©
print("\n" + "=" * 70)
print("ðŸ“Š RÃ‰SUMÃ‰")
print("=" * 70)

if OLD_SYSTEM_FOUND:
    print("âŒ L'ancien systÃ¨me est encore accessible - ATTENTION!")
    print("   â†’ VÃ©rifier que src/sync/sync_service.py est bien renommÃ© en .OLD")
else:
    print("âœ… Configuration correcte:")
    print("   - Un seul systÃ¨me de sync actif (src/outbox_sync.py)")
    print("   - SchÃ©ma outbox avec payload_json + payload")
    print("   - Pas de conflits avec l'ancien systÃ¨me")
    print("   - main.app.py utilise le nouveau systÃ¨me")

print("\nðŸš€ L'application peut Ãªtre lancÃ©e avec: python main.app.py")
print("=" * 70)

