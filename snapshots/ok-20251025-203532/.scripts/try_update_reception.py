




import json
import os
import sys

from dotenv import load_dotenv


load_dotenv()





sys.path.insert(0, os.getcwd())





from src.supabase_client import SupabaseClient


sc = SupabaseClient()





print("Using requests fallback:", getattr(sc, "_use_requests", False))








# detect table





table = None





for t in ("envois", "shipments"):





    try:





        rows = sc.rest_select(t, select="id", limit=1)





        if rows:





            table = t





            break





    except Exception:





        continue





if not table:





    print("No envois/shipments table found")





    raise SystemExit(1)








rows = sc.rest_select(table, select="*", limit=1)





if not rows:





    print("No rows to test")





    raise SystemExit(1)





row = rows[0]





print("Sample id:", row.get("id"))








# emulate mapping/prune from adapter





mapping_ui = {


    "quantite_receptionnee": "qty_received",


    "ecart": "gap",


    "date_reception": "received_at",


    "receptionnaire": "note_receipt",


    "etat_recep": "delivery_state",


    "commentaire_recep": "comment_receipt",


    "statut": "status",


}





col = {


    "id": "id",


    "type": "type",


    "description": "description",


    "sender": "expediteur",


    "recipient": "destinataire",


    "address": "adresse",


    "send_date": "date_envoi",


    "status": "statut",


    "qty_expected": "quantite_prevue",


    "qty_received": "quantite_receptionnee",


    "gap": "ecart",


    "eta": "date_prevue",


    "delivery_state": "etat_recep",


    "weight_kg": "poids",


    "carrier": "transporteur",


    "mode": "mode",


    "cost": "cout",


    "note_receipt": "receptionnaire",


    "comment_receipt": "commentaire_recep",


    "received_at": "date_reception",


}





avail = set(row.keys())








updates = {


    "quantite_receptionnee": 1,


    "ecart": 0,


    "date_reception": "2025-10-09 12:00:00",


    "receptionnaire": "test-op",


    "etat_recep": "Conforme",


    "commentaire_recep": "ok",


}








# choose col





import re


def choose_col(desired, avail):





    d = desired.lower()





    if d in (c.lower() for c in avail):





        for c in avail:





            if c.lower() == d:





                return c





    tokens = [t for t in re.split(r"[ _]", d) if t]





    if tokens:





        for c in avail:





            low = c.lower()





            if all(tok in low for tok in tokens):





                return c





        for c in avail:





            low = c.lower()





            if any(tok in low for tok in tokens):





                return c





    return desired








mapped = {}





for k, v in updates.items():





    canon = mapping_ui.get(k, k)





    colname = col.get(canon, canon)





    chosen = choose_col(colname, avail)





    mapped[chosen] = v








# prune keys not present





for k in list(mapped.keys()):





    if k not in avail:





        print("Pruning unknown key:", k)





        del mapped[k]








print("Final payload to send:", json.dumps(mapped, indent=2, ensure_ascii=False))








# perform update using unquoted UUID





filter_expr = f"id=eq.{row.get('id')}"





try:





    res = sc.rest_update(table, filter_expr, mapped, return_representation=False)





    print("Update response:", res)





except Exception as e:





    print("Update failed:", e)





    raise


