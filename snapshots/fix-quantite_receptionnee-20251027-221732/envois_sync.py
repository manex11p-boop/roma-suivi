import json
import logging
import time
from sqlite3 import Connection

from models import EnvoiPayload
from supabase_client import get_client


def upsert_envoi(payload: EnvoiPayload):





    sb = get_client()





    data = payload.to_dict()





    # Important : ne jamais envoyer 'id' (PK générée en DB)





    try:





        res = sb.table("envois").upsert(data, on_conflict="reference").execute()





        return res





    except Exception as e:





        logging.error(


            "Supabase upsert failed for reference=%s: %s", data.get("reference"), e


        )





        raise








def drain_outbox(conn: Connection, max_retries: int = 5):





    cur = conn.cursor()





    cur.execute(


        """





        SELECT id, payload_json, retries





        FROM outbox





        WHERE table_name='envois' AND status='pending'





        ORDER BY created_at ASC





    """


    )





    rows = cur.fetchall()





    for oid, payload_json, retries in rows:





        try:





            upsert_envoi(EnvoiPayload(**json.loads(payload_json)))





            cur.execute(


                "UPDATE outbox SET status='synced', synced_at=CURRENT_TIMESTAMP WHERE id=?",


                (oid,),


            )





            conn.commit()





        except Exception as e:





            retries = (retries or 0) + 1





            cur.execute(


                "UPDATE outbox SET retries=?, last_error=? WHERE id=?",


                (retries, str(e), oid),


            )





            conn.commit()





            if retries >= max_retries:





                logging.error(


                    f"Outbox item {oid} abandonné après {retries} essais : {e}"


                )





            time.sleep(min(30, 2**retries))


