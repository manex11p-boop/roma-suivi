




# src/sync_supabase.py





import os
from datetime import date
from decimal import Decimal

from src.clients.supabase_client import get_client
from src.normalize import normalize_envoi
from src.queue.outbox_queue import enqueue_envoi


ENVOIS_TABLE = "envois"





SITE_CODE = os.getenv("SITE_CODE", "SITE")








# mapping des anciens champs †’ nouveaux champs





_MAP = {


    "uuid": "id",


    "quantite_prevue": "qte_prevue",


    "quantite_receptionnee": "qte_recue",


    "date_envoi": "date_envoi",


    "date_reception": "date_reception",


    "receptionnaire": "receptionnaire",


    "statut": "statut",


    "ecart": "ecart",


}








def _sanitize(payload: dict) -> dict:





    p = {}





    for k, v in payload.items():





        k2 = _MAP.get(k, k)





        if k2 in ("created_at", "updated_at"):





            continue





        p[k2] = v





    # cast numà©riques (si fournis en texte)





    for k in ("qte_prevue", "qte_recue", "ecart", "delai_calcule"):





        if k in p and p[k] is not None and p[k] != "":





            p[k] = float(Decimal(str(p[k])))





    return p








def health() -> bool:





    cli = get_client()





    try:





        cli.table(ENVOIS_TABLE).select("id").limit(1).execute()





        return True





    except Exception:





        return False








def upsert_envoi(payload: dict):


    """Online-first : tente Supabase; en cas d'à©chec -> outbox."""





    client = get_client()





    p = normalize_envoi(payload)  # Normaliser avant tout





    if not p.get("site_code"):





        p["site_code"] = SITE_CODE





    try:





        res = (


            client.table(ENVOIS_TABLE)


            .upsert(


                p, on_conflict="id", ignore_duplicates=False, returning="representation"


            )


            .execute()


        )





        print(


            "[sync] upsert_envoi OK ->", (res.data[0]["id"] if res.data else "no-row")


        )





        return res





    except Exception as e:





        print("[sync] upsert_envoi ENQUEUE:", repr(e))





        if "site_code" not in payload or not payload.get("site_code"):





            payload = dict(payload)





            payload["site_code"] = SITE_CODE





        enqueue_envoi(payload)





        # renvoyer un objet factice minimal pour l'UI si besoin





        return None








def mark_received(


    id: str,


    qte_recue,


    receptionnaire: str,


    commentaire: str | None = None,


    date_reception: str | None = None,


):


    """Mise à  jour de la rà©ception + calcul à©cart + statut."""





    client = get_client()





    try:





        # lire qte_prevue synchronement; si à§a à©choue -> outbox direct





        row = (


            client.table(ENVOIS_TABLE)


            .select("qte_prevue")


            .eq("id", id)


            .single()


            .execute()


            .data


        )





        qprev = Decimal(str((row or {}).get("qte_prevue") or 0))





        qrec = Decimal(str(qte_recue or 0))





        ecart = qrec - qprev





        statut = "Clà´turà©" if qprev and qrec == qprev else "Action requise"





        payload = {


            "id": id,


            "qte_recue": float(qrec),


            "ecart": float(ecart),


            "receptionnaire": receptionnaire,


            "commentaire_reception": commentaire,


            "date_reception": (date_reception or date.today().isoformat()),


            "statut": statut,


        }





        payload.setdefault("site_code", SITE_CODE)





        # Normaliser avant upsert





        return upsert_envoi(payload)





    except Exception as e:





        # on n'a même pas pu lire qte_prevue : on enfile l'opà©ration brute





        payload = {


            "id": id,


            "qte_recue": qte_recue,


            "receptionnaire": receptionnaire,


            "commentaire_reception": commentaire,


            "date_reception": date_reception,


        }





        payload = normalize_envoi(payload)  # Normaliser avant enqueue





        if "site_code" not in payload or not payload.get("site_code"):





            payload["site_code"] = SITE_CODE





        print("[sync] mark_received ENQUEUE(read-fail):", repr(e))





        enqueue_envoi(payload)





        return None








def get_envoi(id: str, fields: str = "*"):





    client = get_client()





    return client.table(ENVOIS_TABLE).select(fields).eq("id", id).single().execute()


