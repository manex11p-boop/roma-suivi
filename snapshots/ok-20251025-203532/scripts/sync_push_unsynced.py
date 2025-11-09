




#!/usr/bin/env python3





"""Script de push des enregistrements non synchronisà©s vers Supabase."""





import json
import pathlib
import sqlite3
import sys

from src.config import db_file
from src.supabase_client import SupabaseClient


ROOT = pathlib.Path(__file__).resolve().parents[1]





if str(ROOT) not in sys.path:





    sys.path.insert(0, str(ROOT))








SQLITE_PATH = db_file()





supa = None








def get_supa():





    global supa





    if supa is None:





        supa = SupabaseClient()





    return supa








def get_unsynced(c, limit=500):





    sql = """





      SELECT id, reference, type, description, expediteur, destinataire, statut, etat_reception,





             date_envoi, date_reception, poids, transporteur, mode, cout_transport, device_id





      FROM envois





      WHERE IFNULL(synced,0)=0





      LIMIT ?





    """





    cur = c.execute(sql, (limit,))





    cols = [d[0] for d in cur.description]





    return [dict(zip(cols, r)) for r in cur.fetchall()]








def mark_synced(c, ids):





    if not ids:





        return 0





    q = ",".join(["?"] * len(ids))





    cur = c.execute(f"UPDATE envois SET synced=1 WHERE id IN ({q})", ids)





    return cur.rowcount or 0








def main():





    out = {"status": "OK", "pushed": 0}





    s = get_supa()





    with sqlite3.connect(str(SQLITE_PATH)) as c:





        c.row_factory = sqlite3.Row





        rows = get_unsynced(c)





        ids = []





        for r in rows:





            payload = {


                "id": r.get("id"),


                "reference": r.get("reference"),


                "type": r.get("type"),


                "description": r.get("description"),


                "expediteur": r.get("expediteur"),


                "destinataire": r.get("destinataire"),


                "statut": r.get("statut"),


                "etat_reception": r.get("etat_reception"),


                "date_envoi": r.get("date_envoi"),


                "date_reception": r.get("date_reception"),


                "poids": r.get("poids"),


                "transporteur": r.get("transporteur"),


                "mode": r.get("mode"),


                "cout": r.get("cout_transport") or r.get("cout"),


                "device_id": r.get("device_id"),


            }





            # Upsert via client SDK ou requests





            if hasattr(s, "client") and s.client:





                s.client.table("envois").upsert(payload, on_conflict="id").execute()





            else:





                # Mode requests: POST avec header resolution=merge-duplicates





                import requests





                headers = {**s._headers, "Prefer": "resolution=merge-duplicates"}





                requests.post(


                    f"{s._rest_base}/envois",


                    json=payload,


                    headers=headers,


                    timeout=10.0,


                ).raise_for_status()





            ids.append(r["id"])





        if ids:





            out["pushed"] = len(ids)





            mark_synced(c, ids)





            c.commit()





    print(json.dumps(out, ensure_ascii=False, indent=2))








if __name__ == "__main__":





    main()


