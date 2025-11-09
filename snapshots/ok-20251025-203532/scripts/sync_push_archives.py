




#!/usr/bin/env python3





"""Script pour pousser les archives locales vers Supabase public.archives.











Lit toutes les lignes de la table locale 'archives' et les pousse via upsert.











PREREQUIS: Table public.archives doit exister sur Supabase.





Pour la crà©er, exà©cuter dans SQL Editor:











CREATE TABLE IF NOT EXISTS public.archives (





  id uuid PRIMARY KEY,





  reference text,





  expediteur text,





  destinataire text,





  statut text,





  etat_reception text,





  date_reception timestamptz,





  date_envoi timestamptz,





  date_archivage timestamptz,





  poids numeric,





  transporteur text,





  mode text,





  cout numeric,





  synced integer





);





"""





import json
import pathlib
import sqlite3
import sys

from src.config import ARCHIVE_DB_PATH
from src.supabase_client import SupabaseClient


ROOT = pathlib.Path(__file__).resolve().parents[1]





if str(ROOT) not in sys.path:





    sys.path.insert(0, str(ROOT))








# On suppose une table locale 'archives' avec ces colonnes





ARCH_SQL = """





SELECT id, reference, expediteur, destinataire, statut, etat_reception,





       date_reception, date_envoi, date_archivage, poids, transporteur, mode,





       cout_transport AS cout, synced





FROM archives





"""








def ensure_remote_table():


    """Và©rifie que la table remote existe.











    Note: Cette fonction est un placeholder. L'utilisateur doit crà©er





    la table manuellement via SQL Editor si elle n'existe pas.





    """





    pass








def main():





    ensure_remote_table()





    out = {"status": "OK", "pushed": 0}





    try:





        supa = SupabaseClient()





    except Exception as e:





        out["status"] = "ERROR"





        out["error"] = f"Cannot initialize Supabase client: {e}"





        print(json.dumps(out, ensure_ascii=False, indent=2))





        return





    try:





        with sqlite3.connect(str(ARCHIVE_DB_PATH)) as c:





            c.row_factory = sqlite3.Row





            rows = [dict(r) for r in c.execute(ARCH_SQL).fetchall()]





    except Exception as e:





        out["status"] = "ERROR"





        out["error"] = f"Cannot read local archives: {e}"





        print(json.dumps(out, ensure_ascii=False, indent=2))





        return





    for r in rows:





        payload = dict(r)





        # Upsert via client SDK ou requests





        if hasattr(supa, "client") and supa.client:





            supa.client.table("archives").upsert(payload, on_conflict="id").execute()





        else:





            # Mode requests: POST avec header resolution=merge-duplicates





            import requests





            headers = {**supa._headers, "Prefer": "resolution=merge-duplicates"}





            requests.post(


                f"{supa._rest_base}/archives",


                json=payload,


                headers=headers,


                timeout=10.0,


            ).raise_for_status()





        out["pushed"] += 1





    print(json.dumps(out, ensure_ascii=False, indent=2))








if __name__ == "__main__":





    main()


