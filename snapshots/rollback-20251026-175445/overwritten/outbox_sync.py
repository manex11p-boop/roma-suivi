




import json
import logging
import sqlite3
import time

from src.supabase_client import SupabaseClient


try:





    from src.sync.sync_supabase import check_health_verbose





except Exception:





    check_health_verbose = None








DB = "db/roma.db"





BATCH = 10





logger = logging.getLogger("outbox_sync")








def _conn():





    return sqlite3.connect(DB)








def _now():





    import time as _t





    return int(_t.time())








def fetch_batch():





    con = _conn()





    con.row_factory = sqlite3.Row





    cur = con.cursor()





    cur.execute(


        """





      SELECT * FROM outbox





      WHERE status='queued' AND (next_attempt_at IS NULL OR next_attempt_at <= ?)





      ORDER BY id ASC LIMIT ?





    """,


        (_now(), BATCH),


    )





    rows = [dict(r) for r in cur.fetchall()]





    con.close()





    return rows








def mark_sending(ids):





    if not ids:





        return





    con = _conn()





    cur = con.cursor()





    cur.execute(


        f"UPDATE outbox SET status='sending', updated_at=strftime('%s','now') WHERE id IN ({','.join('?'*len(ids))})",


        ids,


    )





    con.commit()





    con.close()








def mark_sent(ids):





    if not ids:





        return





    con = _conn()





    cur = con.cursor()





    cur.execute(


        f"DELETE FROM outbox WHERE id IN ({','.join('?'*len(ids))})",


        ids,


    )





    con.commit()





    con.close()








def mark_failed(id_, err, retries):





    con = _conn()





    cur = con.cursor()





    delay = min(60 * (2 ** (retries or 0)), 3600)





    cur.execute(


        """





      UPDATE outbox





      SET status='queued', retries=?, last_error=?, next_attempt_at=?, updated_at=strftime('%s','now')





      WHERE id=?





    """,


        ((retries or 0) + 1, str(err)[:500], _now() + delay, id_),


    )





    con.commit()





    con.close()








# ---- mapping local -> colonnes distantes ----








def _int(x):





    try:





        return int(str(x).replace(",", ".").split(".")[0])





    except Exception:





        return None








def _flt(x):





    try:





        return float(str(x).replace(",", "."))





    except Exception:





        return None








# Colonnes distantes harmonisà©es avec sync_supabase.py





# poids: utiliser "poids" (et non poids_kg)





REMOTE_WEIGHT = "poids"





# coà»t: optionnel, peut ne pas exister -> conservà© si prà©sent cà´tà© local





REMOTE_COST = "cout"








def to_supabase_row(local_payload: dict) -> dict:





    # Map local keys -> remote columns (public.envois)





    m = {


        "reference": "reference",


        "qte_prevue": "qte_prevue",


        "qte_recue": "qte_recue",


        "poids": REMOTE_WEIGHT,


        "cout": REMOTE_COST,


        "ecart": "ecart",


        "type": "type",


        "description": "description",


        "expediteur": "expediteur",


        "destinataire": "destinataire",


        "adresse": "adresse",


        "date_envoi": "date_envoi",


        # statut et mode/transporteur s'ils existent


        "mode": "mode",


        "transporteur": "transporteur",


    }





    casts = {


        "qte_prevue": _int,


        "qte_recue": _int,


        "ecart": _int,


        REMOTE_WEIGHT: _flt,


        REMOTE_COST: _flt,


    }





    out = {}





    for lk, rk in m.items():





        if lk in local_payload:





            v = local_payload[lk]





            out[rk] = casts.get(rk, lambda x: x)(v)





    # Nettoyage: retirer clà©s None pour à©viter erreurs NOT NULL si absentes





    out = {k: v for k, v in out.items() if v is not None}





    return out








def process_once():





    # Health gate before sending





    if check_health_verbose:





        h = check_health_verbose()





        if not (h.get("url_ok") and h.get("key_ok") and h.get("status") == 200):





            logging.getLogger("outbox_sync").warning(


                "Outbox paused: %s (status=%s)", h.get("message"), h.get("status")


            )





            return 0





    batch = fetch_batch()





    if not batch:





        return 0





    ids = [r["id"] for r in batch]





    # Dry-run insert+delete with first item to catch NOT NULL constraints early





    try:





        sample_payload = json.loads(batch[0]["payload_json"]) if batch else {}





        row = to_supabase_row(sample_payload)





        client = SupabaseClient()





        created = client.rest_insert("envois", row, return_representation=True)





        # try to delete immediately





        inserted_id = None





        try:





            if isinstance(created, list) and created:





                inserted_id = created[0].get("id") or created[0].get("uuid")





            elif isinstance(created, dict):





                inserted_id = created.get("id") or created.get("uuid")





        except Exception:





            inserted_id = None





        if inserted_id:





            client.rest_delete("envois", f"id=eq.{inserted_id}")





        elif row.get("reference"):





            ref = str(row.get("reference"))





            client.rest_delete("envois", f"reference=eq.{ref}")





    except Exception as e:





        # If 400 null value in column ... or any schema problem, pause





        logging.getLogger("outbox_sync").error("Dry-run failed: %s", e)





        return 0





    # Proceed with actual sending





    mark_sending(ids)





    sent = []





    wrapper = SupabaseClient()





    for r in batch:





        try:





            payload = json.loads(r["payload_json"])





            table = r.get("table_name") or payload.get("_table") or "envois"





            if table != "envois":





                raise RuntimeError(f"Table non gà©rà©e: {table}")





            row = to_supabase_row(payload)





            wrapper.rest_insert("envois", row, return_representation=False)





            sent.append(r["id"])





        except Exception as e:





            logger.exception("send failed")





            mark_failed(r["id"], e, r.get("retries"))





    if sent:





        mark_sent(sent)





    return len(sent)








def run_forever(sleep=2):





    while True:





        try:





            process_once()





        except Exception:





            logger.exception("loop error")





        time.sleep(sleep)


