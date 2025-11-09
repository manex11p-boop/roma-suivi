




# src/tools/auto_archiver.py





import datetime
import sqlite3
from typing import Any, Dict

from src.config import ARCHIVE_DB_PATH, db_file
from src.db.archives_sqlite import bulk_insert, ensure_archive_db


DAYS = 3  # rà¨gle d'archivage








def _now_utc_iso():





    return datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")








def run_auto_archive(dry_run: bool = False) -> Dict[str, Any]:


    """





    Dà©place (copie†’suppression) les envois Clà´turà©+Conforme à¢gà©s de >=3j de la DB active vers archives.db.





    Opà©ration atomique : dà©bute par une transaction, insà¨re dans archives, puis supprime les mêmes IDs de la table active.





    """





    ensure_archive_db()





    main_db = str(db_file())





    out = {


        "status": "OK",


        "moved": 0,


        "candidates": 0,


        "archive_db": ARCHIVE_DB_PATH,


        "main_db": main_db,


    }





    # Dà©termine la table active





    def _find_active_table(conn: sqlite3.Connection) -> str:





        cur = conn.execute(


            "SELECT name FROM sqlite_master WHERE type='table' AND name='envois'"


        )





        if cur.fetchone():





            return "envois"





        # fallback : cherche une table avec colonne 'statut'





        for (name,) in conn.execute(


            "SELECT name FROM sqlite_master WHERE type='table'"


        ):





            cols = {r[1] for r in conn.execute(f"PRAGMA table_info({name})")}





            if "statut" in cols:





                return name





        raise RuntimeError("Table active introuvable (attendu: 'envois').")





    with sqlite3.connect(main_db) as c:





        c.row_factory = sqlite3.Row





        active_table = _find_active_table(c)





        out["active_table"] = active_table





        # Sà©lectionne les candidats





        sql_sel = f"""





        SELECT





          id, reference, expediteur, destinataire, statut, etat_reception,





          date_envoi, date_reception, poids_kg, transporteur, mode, cout_transport,





          COALESCE(date_reception, date_envoi, created_at) AS pivot_date





        FROM {active_table}





        WHERE LOWER(COALESCE(statut,''))='clà´turà©'





          AND LOWER(COALESCE(etat_reception,''))='conforme'





          AND (julianday('now') - julianday(COALESCE(date_reception, date_envoi, created_at))) >= ?





        """





        cand = list(c.execute(sql_sel, (DAYS,)).fetchall())





        out["candidates"] = len(cand)





        if not cand or dry_run:





            return out





        # Prà©pare lignes pour archives





        now = _now_utc_iso()





        to_archive = []





        ids = []





        for r in cand:





            d = dict(r)





            d["date_archivage"] = now





            d["synced"] = 0  # valeur par dà©faut





            to_archive.append(d)





            ids.append(d["id"])





        # Transaction atomique : copie puis suppression





        c.execute("BEGIN")





        try:





            moved = bulk_insert(to_archive)  # INSERT OR IGNORE cà´tà© archives.db





            if moved > 0 and ids:





                qmarks = ",".join("?" * len(ids))





                c.execute(f"DELETE FROM {active_table} WHERE id IN ({qmarks})", ids)





            c.execute("COMMIT")





            out["moved"] = int(moved)





        except Exception as e:





            c.execute("ROLLBACK")





            out["status"] = "ERROR"





            out["error"] = str(e)





        return out


