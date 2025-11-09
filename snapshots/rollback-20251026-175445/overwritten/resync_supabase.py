




import os
import sqlite3
from typing import Any, Dict

from dotenv import load_dotenv

from supabase import create_client


# Force override to ensure URL/KEY from .env take precedence over parent env





load_dotenv(override=True)





URL = os.getenv("SUPABASE_URL")





KEY = os.getenv("SUPABASE_KEY")  # service_role conseillà©





if not URL or not KEY:





    raise RuntimeError("SUPABASE_URL/KEY manquantes dans .env")








# Optional: Guard against using anon key for bulk migrations (RLS would block)








def _jwt_role(token: str) -> str | None:





    try:





        parts = (token or "").split(".")





        if len(parts) < 2:





            return None





        import base64
        import json





        pad = "=" * (-len(parts[1]) % 4)





        payload = base64.urlsafe_b64decode(parts[1] + pad)





        obj = json.loads(payload.decode("utf-8", errors="ignore"))





        return obj.get("role")





    except Exception:





        return None








_role = _jwt_role(KEY)





if _role and _role != "service_role":





    raise RuntimeError(


        f"SUPABASE_KEY role='{_role}' dà©tectà©. Utilisez une service_role key pour bypasser RLS."


    )








supabase = create_client(URL, KEY)





DB = "db/roma.db"








def safe_int(x):





    if x is None or x == "":





        return None





    try:





        return int(str(x).replace(",", ".").split(".")[0])





    except Exception:





        return None








def safe_float(x):





    if x is None or x == "":





        return None





    try:





        return float(str(x).replace(",", "."))





    except Exception:





        return None








# mapping local -> distant





REMOTE_WEIGHT = "poids_kg"  # adapter si nà©cessaire





REMOTE_COST = "cout_transport"  # adapter si nà©cessaire








MAP = {


    "type": "type",


    "description": "description",


    "reference": "reference",


    "expediteur": "expediteur",


    "destinataire": "destinataire",


    "adresse": "adresse",


    "date_envoi": "date_envoi",


    "qte_prevue": "qte_prevue",


    "qte_recue": "qte_recue",


    "ecart": "ecart",


    "poids": REMOTE_WEIGHT,  # alias local ajoutà© rà©cemment


    "poids_kg": REMOTE_WEIGHT,  # au cas oà¹ la colonne existe dà©jà


    "cout": REMOTE_COST,


    "cout_transport": REMOTE_COST,


    "transporteur": "transporteur",


    "mode": "mode",


    "statut": "statut",


}








CAST = {


    "qte_prevue": safe_int,


    "qte_recue": safe_int,


    "ecart": safe_int,


    REMOTE_WEIGHT: safe_float,


    REMOTE_COST: safe_float,


}








def map_row(local: Dict[str, Any]) -> Dict[str, Any]:





    out = {}





    for lk, rk in MAP.items():





        if lk in local and local[lk] is not None:





            v = local[lk]





            out[rk] = CAST.get(rk, lambda x: x)(v)





    return out








def fetch_sqlite_rows():





    con = sqlite3.connect(DB)





    con.row_factory = sqlite3.Row





    cur = con.cursor()





    cur.execute("SELECT * FROM envois ORDER BY id ASC")





    for row in cur.fetchall():





        yield dict(row)





    con.close()








def main():





    # smoke test Supabase





    ping = supabase.table("envois").select("id").limit(1).execute()





    if getattr(ping, "error", None):





        raise RuntimeError(f"Ping Supabase KO: {ping.error}")





    batch, buf = 0, []





    for local in fetch_sqlite_rows():





        buf.append(map_row(local))





        if len(buf) >= 200:  # batch insert





            resp = supabase.table("envois").insert(buf).execute()





            if getattr(resp, "error", None):





                raise RuntimeError(resp.error)





            batch += len(buf)





            buf.clear()





    if buf:





        resp = supabase.table("envois").insert(buf).execute()





        if getattr(resp, "error", None):





            raise RuntimeError(resp.error)





        batch += len(buf)





    print(f"œ… Resync terminà© : {batch} lignes poussà©es.")








if __name__ == "__main__":





    main()


