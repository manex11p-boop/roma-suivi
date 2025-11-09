




import os
import sys
import time
from pathlib import Path


# ensure project root is on sys.path to resolve `src` imports when running directly





sys.path.insert(0, os.path.abspath(os.getcwd()))








from src.db.sqlite_db import get_conn, migrate
from src.store.sqlite_store import create_envoi, get_envois
from src.sync.sync_service import SyncService


print("[smoke] migrate()...")





migrate()








print("[smoke] create_envoi()...")





new_id = create_envoi(


    {"ref": "SMOKE-TEST", "client": "UnitTest", "statut": "En attente"}


)





print("[smoke] created id:", new_id)








print("[smoke] get_envois() -> count")





rows = get_envois()





print("[smoke] envois count:", len(rows))





if rows:





    print("[smoke] sample row keys:", list(rows[0].keys()))








print("[smoke] outbox pending count")





conn = get_conn()





c = conn.cursor()





pending = c.execute("select count(*) from outbox where status='pending'").fetchone()[0]





conn.close()





print("[smoke] outbox pending:", pending)








print("[smoke] starting SyncService for a short cycle...")





sync = SyncService()





sync.start()





# let one short tick happen (service sleeps based on config; just ensure it starts)





time.sleep(1.5)





sync.stop()





print("[smoke] SyncService stop requested.")








log_path = Path("logs/sync.log")





print("[smoke] logs exists:", log_path.exists())





if log_path.exists():





    try:





        tail = log_path.read_text(encoding="utf-8", errors="ignore").splitlines()[-5:]





        print("[smoke] last log lines:\n" + "\n".join(tail))





    except Exception as e:





        print("[smoke] could not read log tail:", e)








print("[smoke] DONE")


