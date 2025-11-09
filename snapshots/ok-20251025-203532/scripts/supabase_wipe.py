




#!/usr/bin/env python3





"""Script pour vider les tables Supabase (envois, archives).











ATTENTION: Ce script supprime TOUTES les donnà©es distantes.





Nà©cessite CONFIRM_SUPABASE_WIPE=yes pour s'exà©cuter.





"""





import json
import os
import pathlib
import sys

from src.supabase_client import SupabaseClient


ROOT = pathlib.Path(__file__).resolve().parents[1]





if str(ROOT) not in sys.path:





    sys.path.insert(0, str(ROOT))








def wipe_table(client, name: str) -> int:


    """Supprime toutes les lignes d'une table.











    Utilise delete().neq('id','') pour supprimer toutes les lignes.





    Note: RLS peut bloquer si policies strictes.





    """





    try:





        # Dà©tection du mode client





        if hasattr(client, "client") and client.client:





            res = client.client.table(name).delete().neq("id", "").execute()





            data = getattr(res, "data", None)





            return len(data or [])





        else:





            # Mode requests: DELETE avec filter





            import requests





            r = requests.delete(


                f"{client._rest_base}/{name}?id=neq.",


                headers=client._headers,


                timeout=30.0,


            )





            r.raise_for_status()





            # Supabase retourne les lignes supprimà©es





            return len(r.json() or [])





    except Exception:





        return -1








def main():





    out = {"status": "OK"}





    confirm = os.environ.get("CONFIRM_SUPABASE_WIPE", "no").lower()





    out["confirm"] = confirm





    if confirm not in ("yes", "y", "true", "1"):





        out["status"] = "ABORTED"





        out["hint"] = "Relancer avec CONFIRM_SUPABASE_WIPE=yes"





        print(json.dumps(out, ensure_ascii=False, indent=2))





        return





    try:





        supa = SupabaseClient()





    except Exception as e:





        out["status"] = "ERROR"





        out["error"] = f"Cannot initialize Supabase client: {e}"





        print(json.dumps(out, ensure_ascii=False, indent=2))





        return





    deleted_envois = wipe_table(supa, "envois")





    out["deleted_envois"] = deleted_envois





    # Optionnel: vider aussi la table 'archives' si elle existe





    try:





        deleted_archives = wipe_table(supa, "archives")





        out["deleted_archives"] = deleted_archives





    except Exception:





        out["deleted_archives"] = "not-exist-or-error"





    print(json.dumps(out, ensure_ascii=False, indent=2))








if __name__ == "__main__":





    main()


