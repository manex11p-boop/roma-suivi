




#!/usr/bin/env python3





"""Script pour pousser TOUTES les donnà©es locales (table active) vers Supabase.











Lit toutes les lignes de la table locale 'envois' et les pousse via upsert.





"""





import json
import pathlib
import sqlite3
import sys

from src.config import db_file
from src.supabase_client import SupabaseClient


ROOT = pathlib.Path(__file__).resolve().parents[1]





sys.path.insert(0, str(ROOT))








SQLITE_PATH = db_file()








PULL_SQL = """





SELECT id, reference, type, description, expediteur, destinataire, statut, etat_reception,





       date_envoi, date_reception, poids, transporteur, mode,





       COALESCE(cout_transport, cout) AS cout, device_id





FROM envois





"""








def rows_local():


    """Rà©cupà¨re toutes les lignes de la table locale envois."""





    with sqlite3.connect(str(SQLITE_PATH)) as c:





        c.row_factory = sqlite3.Row





        return [dict(r) for r in c.execute(PULL_SQL).fetchall()]








def main():





    out = {"status": "OK", "pushed": 0}





    try:





        supa = SupabaseClient()





    except Exception as e:





        out["status"] = "ERROR"





        out["error"] = f"Cannot initialize Supabase client: {e}"





        print(json.dumps(out, ensure_ascii=False, indent=2))





        return





    rows = rows_local()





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


            "cout": r.get("cout"),


            "device_id": r.get("device_id"),


        }





        # Upsert via client SDK ou requests





        if hasattr(supa, "client") and supa.client:





            supa.client.table("envois").upsert(payload, on_conflict="id").execute()





        else:





            # Mode requests: POST avec header resolution=merge-duplicates





            import requests





            headers = {**supa._headers, "Prefer": "resolution=merge-duplicates"}





            requests.post(


                f"{supa._rest_base}/envois", json=payload, headers=headers, timeout=10.0


            ).raise_for_status()





        out["pushed"] += 1





    print(json.dumps(out, ensure_ascii=False, indent=2))








if __name__ == "__main__":





    main()


