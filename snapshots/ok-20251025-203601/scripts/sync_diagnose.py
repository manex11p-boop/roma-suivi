




#!/usr/bin/env python3





"""Script de diagnostic de synchronisation Supabase."""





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








OUT = {"status": "OK"}








def get_supa():





    global supa





    if supa is None:





        supa = SupabaseClient()





    return supa








def supabase_has_reference() -> bool:





    try:





        c = get_supa()





        # Essai avec .client si disponible, sinon rest_select





        if hasattr(c, "client") and c.client:





            c.client.table("envois").select("id, reference").limit(1).execute()





        else:





            c.rest_select("envois", select="id,reference", limit=1)





        return True





    except Exception as e:





        OUT["supa_reference_error"] = str(e)





        return False








def count_supabase() -> int:





    try:





        c = get_supa()





        if hasattr(c, "client") and c.client:





            r = c.client.table("envois").select("id", count="exact").limit(1).execute()





            return int(getattr(r, "count", 0) or 0)





        else:





            # Mode requests: on doit faire une requête GET avec header Prefer





            import requests





            r = requests.get(


                f"{c._rest_base}/envois",


                params={"select": "id", "limit": "1"},


                headers={**c._headers, "Prefer": "count=exact"},


                timeout=5.0,


            )





            r.raise_for_status()





            content_range = r.headers.get("Content-Range", "")





            if "/" in content_range:





                return int(content_range.split("/")[-1])





            return -1





    except Exception as e:





        OUT["supa_count_error"] = str(e)





        return -1








def count_local() -> int:





    try:





        with sqlite3.connect(str(SQLITE_PATH)) as c:





            return int(c.execute("SELECT COUNT(*) FROM envois").fetchone()[0] or 0)





    except Exception as e:





        OUT["local_count_error"] = str(e)





        return -1








def sample_diff(maxn=5):





    try:





        with sqlite3.connect(str(SQLITE_PATH)) as c:





            c.row_factory = sqlite3.Row





            loc = [


                r["id"]


                for r in c.execute("SELECT id FROM envois ORDER BY id DESC LIMIT 200")


            ]





        if not loc:





            return []





        s = get_supa()





        if hasattr(s, "client") and s.client:





            r = (


                s.client.table("envois")


                .select("id")


                .in_("id", loc)


                .limit(len(loc))


                .execute()


            )





            remote = {d["id"] for d in (getattr(r, "data", []) or [])}





        else:





            # Mode requests: rà©cupà©rer tous les IDs et filtrer cà´tà© client





            rows = s.rest_select("envois", select="id", limit=200)





            remote = {r["id"] for r in (rows or [])}





        missing = [x for x in loc if x not in remote]





        return missing[:maxn]





    except Exception as e:





        OUT["diff_error"] = str(e)





        return []








def main():





    OUT["schema_ok"] = supabase_has_reference()





    OUT["count_local"] = count_local()





    OUT["count_supabase"] = count_supabase()





    OUT["local_missing_in_supabase_sample"] = sample_diff()





    print(json.dumps(OUT, ensure_ascii=False, indent=2))








if __name__ == "__main__":





    main()


