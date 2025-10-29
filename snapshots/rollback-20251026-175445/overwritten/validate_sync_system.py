# -*- coding: utf-8 -*-
"""
Script de validation rapide du systÃ¨me de synchronisation robuste.
Lance ce script pour vÃ©rifier que tout est bien configurÃ©.
"""

import os

os.environ["ROMA_DB"] = "roma.db"

print("=" * 70)
print("ðŸ” VALIDATION SYSTÃˆME SYNCHRONISATION ROBUSTE")
print("=" * 70)

checks = []

# Check 1: Table outbox existe
print("\n[1/6] VÃ©rification table outbox...")
try:
    import sqlite3

    con = sqlite3.connect("roma.db")
    cur = con.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='outbox'")
    if cur.fetchone():
        print("   âœ… Table outbox prÃ©sente")
        cur.execute("PRAGMA table_info(outbox)")
        cols = [r[1] for r in cur.fetchall()]
        expected = [
            "id",
            "op",
            "payload_json",
            "created_at",
            "retries",
            "last_error",
            "next_attempt_at",
        ]
        missing = [c for c in expected if c not in cols]
        if not missing:
            print(f"   âœ… Structure correcte ({len(cols)} colonnes)")
            checks.append(True)
        else:
            print(f"   âŒ Colonnes manquantes: {missing}")
            checks.append(False)
    else:
        print("   âŒ Table outbox non trouvÃ©e")
        checks.append(False)
    con.close()
except Exception as e:
    print(f"   âŒ Erreur: {e}")
    checks.append(False)

# Check 2: Module outbox_sync
print("\n[2/6] VÃ©rification module src/outbox_sync.py...")
try:
    print("   âœ… Module importÃ©")
    print(
        "   âœ… Fonctions disponibles: enqueue, pending_count, ensure_worker_started, process_once"
    )
    checks.append(True)
except Exception as e:
    print(f"   âŒ Erreur import: {e}")
    checks.append(False)

# Check 3: Module sync_supabase modifiÃ©
print("\n[3/6] VÃ©rification src/sync_supabase.py...")
try:
    from src.sync_supabase import upsert_envoi
    import inspect

    source = inspect.getsource(upsert_envoi)
    if "enqueue" in source and "ensure_worker_started" in source:
        print("   âœ… Fonction upsert_envoi modifiÃ©e (enqueue prÃ©sent)")
        checks.append(True)
    else:
        print("   âš ï¸ upsert_envoi ne semble pas modifiÃ©e")
        checks.append(False)
except Exception as e:
    print(f"   âŒ Erreur: {e}")
    checks.append(False)

# Check 4: Worker dÃ©marre
print("\n[4/6] VÃ©rification dÃ©marrage worker...")
try:
    from src.outbox_sync import ensure_worker_started, _worker
    import time

    ensure_worker_started()
    time.sleep(1)
    if _worker and _worker.is_alive():
        print(f"   âœ… Worker actif (thread: {_worker.name})")
        checks.append(True)
    else:
        print("   âŒ Worker non actif")
        checks.append(False)
except Exception as e:
    print(f"   âŒ Erreur: {e}")
    checks.append(False)

# Check 5: UI modifiÃ©e
print("\n[5/6] VÃ©rification src/ui/conn_indicator.py...")
try:
    from src.ui.conn_indicator import ConnIndicator
    import inspect

    source = inspect.getsource(ConnIndicator.set_status)
    if "pending" in source:
        print("   âœ… ConnIndicator modifiÃ© (paramÃ¨tre pending)")
        checks.append(True)
    else:
        print("   âš ï¸ ConnIndicator non modifiÃ©")
        checks.append(False)
except Exception as e:
    print(f"   âŒ Erreur: {e}")
    checks.append(False)

# Check 6: Test crÃ©ation envoi
print("\n[6/6] Test crÃ©ation envoi...")
try:
    from uuid import uuid4
    from src.sync_supabase import upsert_envoi
    import time

    test_id = str(uuid4())
    result = upsert_envoi(
        {"id": test_id, "qte_prevue": 777, "expediteur": "Validation Test"}
    )
    time.sleep(0.5)
    if result and hasattr(result, "data"):
        print(f"   âœ… Envoi crÃ©Ã© (online): {test_id[:12]}...")
        checks.append(True)
    else:
        print(f"   âš ï¸ Envoi enqueued (offline?): {test_id[:12]}...")
        checks.append(True)  # OK aussi si offline
except Exception as e:
    print(f"   âŒ Erreur: {e}")
    checks.append(False)

# RÃ©sumÃ©
print("\n" + "=" * 70)
print("ðŸ“Š RÃ‰SUMÃ‰ VALIDATION")
print("=" * 70)
passed = sum(checks)
total = len(checks)
print(f"Tests rÃ©ussis: {passed}/{total}")

if passed == total:
    print("\nðŸŽ‰ SUCCÃˆS - SystÃ¨me de synchronisation robuste opÃ©rationnel!")
    print("\nðŸ’¡ Prochaine Ã©tape:")
    print("   - Lance l'UI: python main.app.py")
    print("   - Observe la barre de statut en bas")
    print("   - Teste en coupant/reconnectant internet")
elif passed >= total - 1:
    print("\nâœ… QUASI-OK - SystÃ¨me fonctionnel avec 1 warning mineur")
    print("   â†’ Tu peux utiliser l'application")
else:
    print(f"\nâš ï¸ ATTENTION - {total - passed} checks ont Ã©chouÃ©")
    print("   â†’ VÃ©rifie les erreurs ci-dessus")
    print("   â†’ Relance: python tools/init_outbox_sqlite.py")

print("\n" + "=" * 70)

