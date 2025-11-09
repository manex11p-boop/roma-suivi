




"""





Supabase sync module pour table public.envois.











Fournit des fonctions pour:





- Sauvegarder un envoi avec toutes les colonnes correctes





- Marquer un envoi comme reà§u avec calculs automatiques (ecart, delai_calcule)





- Normalisation des types (empty string †’ None, numerics validation)





- Logging dà©taillà© (warnings pour colonnes manquantes, conversions, payload final)











Ground truth: Colonnes exactes de public.envois:





- uuid (text, PK)





- date_envoi (date)





- statut (text)





- qte_prev (numeric)





- qte_recue (numeric)





- ecart (numeric) - calculà©: ABS(qte_prev - qte_recue)





- delai_calcule (int4) - calculà©: heures entre date_envoi et date_reception





- receptionnaire (text)





- date_reception (date)





- etat_reception (text)





- commentaire_reception (text)





- date_prevue (date)





- poids (numeric)





- transporteur (text)





"""








import logging
import logging.handlers
import math
import os
import re
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any, Dict, Optional

import requests
from dotenv import dotenv_values, load_dotenv


logger = logging.getLogger(__name__)








# Configuration du rotating file handler pour logs/sync.log





_log_dir = Path(__file__).parent.parent.parent / "logs"





_log_dir.mkdir(exist_ok=True)








_handler = logging.handlers.RotatingFileHandler(


    _log_dir / "sync.log",


    maxBytes=5 * 1024 * 1024,  # 5MB


    backupCount=3,


    encoding="utf-8",


)





_handler.setFormatter(


    logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")


)





logger.addHandler(_handler)





logger.setLevel(logging.INFO)








# Colonnes exactes de public.envois (ground truth)





# IMPORTANT: Utiliser "id" comme clà© primaire (UUID), pas "uuid"





ENVOIS_COLUMNS = [


    "id",


    "date_envoi",


    "statut",


    "qte_prevue",  # Nom normalisà© (alias: qte_prev)


    "qte_recue",


    "ecart",


    "delai_calcule",


    "receptionnaire",


    "date_reception",


    "etat_reception",


    "commentaire_reception",


    "date_prevue",


    "poids",


    "transporteur",


    "expediteur",


    "destinataire",


    "type",


    "description",


]








# Mapping centralisà© (canonique -> colonne DB) pour public.envois.





# Utiliser ces clà©s canoniques dans le code, puis mapper vers la colonne DB finale.





ENVOIS_CANON_MAPPING = {


    # requis principaux


    "id": "id",


    "reference": "reference",  # si absent en DB, ignorer au moment de l'upsert


    "qte_prevue": "qte_prevue",


    "qte_receptionnee": "qte_recue",


    "poids": "poids",


    "prix": "cout",  # si la DB utilise cout/price, adapter ici


    "date": "date_envoi",


}








def _normalize_number(value: Any) -> Optional[float]:


    """





    Convertit une valeur en float, ou None si vide/invalide.





    Log un WARNING si conversion de "" †’ None.





    """





    if value is None:





        return None





    if value == "":





        logger.warning("normalize_number: empty string converted to None")





        return None





    try:





        # Convertir en Decimal d'abord pour prà©cision, puis en float pour JSON





        return float(Decimal(str(value)))





    except (InvalidOperation, ValueError, TypeError) as e:





        logger.warning(f"normalize_number: invalid value '{value}' -> None ({e})")





        return None








def _normalize_int(value: Any) -> Optional[int]:


    """





    Convertit une valeur en int, ou None si vide/invalide.





    """





    if value is None or value == "":





        return None





    try:





        return int(float(value))





    except (ValueError, TypeError) as e:





        logger.warning(f"normalize_int: invalid value '{value}' -> None ({e})")





        return None








def _normalize_date(value: Any) -> Optional[str]:


    """





    Normalise une date (accepte ISO string, datetime, etc).





    Retourne str ISO ou None.





    """





    if value is None or value == "":





        return None





    if isinstance(value, datetime):





        return value.date().isoformat()





    if isinstance(value, str):





        # Và©rifier si c'est une date valide





        try:





            # Essayer de parser pour valider





            datetime.fromisoformat(value.replace("Z", "+00:00").split("T")[0])





            return value.split("T")[0]  # Garder seulement la partie date





        except ValueError:





            logger.warning(f"normalize_date: invalid date string '{value}' -> None")





            return None





    return None








def health() -> bool:


    """Lightweight health check against Supabase envois table."""





    try:





        from src.clients.supabase_client import get_client





        cli = get_client()





        cli.table("envois").select("id").limit(1).execute()





        return True





    except Exception:





        return False








def check_health_verbose() -> dict:


    """Perform a REST health check with precise error cause (URL/KEY/RLS/TABLE).











    Returns a dict with keys: url_ok, key_ok, rls_ok, table_ok, status, message.





    """





    try:





        load_dotenv(override=True)





    except Exception:





        pass





    url = os.getenv("SUPABASE_URL")





    key = os.getenv("SUPABASE_ANON_KEY")





    # Fallback to dotenv_values if still missing





    if not url or not key:





        try:





            vals = dotenv_values()





            url = url or vals.get("SUPABASE_URL")





            key = key or vals.get("SUPABASE_ANON_KEY")





        except Exception:





            pass





    base = (url or "").strip().rstrip("/")





    url_ok = bool(re.match(r"^https://[a-z0-9-]+\.supabase\.co$", base))





    key_ok = bool(key and key.strip())





    if not url_ok:





        return {


            "url_ok": False,


            "key_ok": key_ok,


            "rls_ok": None,


            "table_ok": None,


            "status": None,


            "message": "URL invalide",


        }





    if not key_ok:





        return {


            "url_ok": True,


            "key_ok": False,


            "rls_ok": None,


            "table_ok": None,


            "status": 401,


            "message": "KEY manquante",


        }





    rest = f"{base}/rest/v1/envois?select=id&limit=1"





    headers = {


        "apikey": key,


        "Authorization": f"Bearer {key}",


        "Prefer": "count=exact",


    }





    try:





        r = requests.get(rest, headers=headers, timeout=8)





        code = r.status_code





        if code == 200:





            return {


                "url_ok": True,


                "key_ok": True,


                "rls_ok": True,


                "table_ok": True,


                "status": 200,


                "message": "OK",


            }





        if code == 401:





            msg = "KEY invalide ou manquante"





        elif code == 403:





            msg = "RLS bloque (policies)"





        elif code == 404:





            msg = "URL/Table incorrecte"





        else:





            msg = f"HTTP {code}: {r.text[:200]}"





        return {


            "url_ok": True,


            "key_ok": True,


            "rls_ok": (code != 403) if code in (200, 401, 403, 404) else None,


            "table_ok": (code != 404) if code in (200, 401, 403, 404) else None,


            "status": code,


            "message": msg,


        }





    except Exception as e:





        return {


            "url_ok": True,


            "key_ok": True,


            "rls_ok": None,


            "table_ok": None,


            "status": None,


            "message": f"Network error: {e}",


        }








def _compute_ecart(qte_prev: Any, qte_recue: Any) -> Optional[Decimal]:


    """





    Calcule |qte_prev - qte_recue|.





    Retourne None si l'un des deux est None.





    """





    prev = _normalize_number(qte_prev)





    recue = _normalize_number(qte_recue)





    if prev is None or recue is None:





        return None





    return abs(prev - recue)








def _compute_delai(date_envoi: Any, date_reception: Any) -> Optional[int]:


    """





    Calcule le dà©lai en heures (ceil) entre date_envoi et date_reception.





    Retourne None si l'une des dates est None.





    """





    d_envoi = _normalize_date(date_envoi)





    d_recep = _normalize_date(date_reception)





    if not d_envoi or not d_recep:





        return None





    try:





        dt_envoi = datetime.fromisoformat(d_envoi)





        dt_recep = datetime.fromisoformat(d_recep)





        delta_seconds = (dt_recep - dt_envoi).total_seconds()





        return math.ceil(delta_seconds / 3600)





    except (ValueError, AttributeError) as e:





        logger.warning(f"compute_delai: error computing delay ({e}) -> None")





        return None








def save_envoi_to_supabase(envoi: Dict[str, Any]) -> None:


    """





    Sauvegarde (upsert) un envoi dans public.envois avec toutes les colonnes.











    Args:





        envoi: Dictionnaire avec les donnà©es de l'envoi (peut avoir des noms de colonnes locaux)











    Mappings locaux †’ Supabase:





        - id †’ uuid





        - quantite_prevue / qte_prevue †’ qte_prev





        - quantite_receptionnee / qte_recue †’ qte_recue





        - poids_kg / poids †’ poids





        - cout_transport / cout †’ (non dans public.envois, ignorà©)











    Raises:





        RuntimeError: Si Supabase retourne une erreur





    """





    from src.supabase_client import SupabaseClient





    supabase = SupabaseClient()





    # Mapping des noms de colonnes locaux †’ Supabase





    # Priorità©: si la clà© Supabase existe directement, on la prend





    id_val = envoi.get("id") or envoi.get("uuid")





    if not id_val:





        logger.error("save_envoi_to_supabase: missing id/uuid")





        raise ValueError("id is required")





    # Construction du payload avec noms Supabase exacts





    payload = {


        "id": id_val,


        "date_envoi": _normalize_date(envoi.get("date_envoi")),


        "statut": envoi.get("statut"),


        "qte_prevue": _normalize_number(


            envoi.get("qte_prevue")


            or envoi.get("qte_prev")


            or envoi.get("quantite_prevue")


        ),


        "qte_recue": _normalize_number(


            envoi.get("qte_recue")


            or envoi.get("quantite_receptionnee")


            or envoi.get("quantite_recue")


        ),


        "ecart": _normalize_number(envoi.get("ecart")),


        "delai_calcule": _normalize_int(envoi.get("delai_calcule")),


        "receptionnaire": envoi.get("receptionnaire"),


        "date_reception": _normalize_date(envoi.get("date_reception")),


        "etat_reception": envoi.get("etat_reception"),


        "commentaire_reception": envoi.get("commentaire_reception"),


        "date_prevue": _normalize_date(envoi.get("date_prevue")),


        "poids": _normalize_number(envoi.get("poids") or envoi.get("poids_kg")),


        "transporteur": envoi.get("transporteur"),


        "expediteur": envoi.get("expediteur"),


        "destinataire": envoi.get("destinataire"),


        "type": envoi.get("type"),


        "description": envoi.get("description"),


    }





    # NE PAS ENVOYER created_at/updated_at - gà©rà©s par Supabase





    # Filtrer explicitement si prà©sents





    payload = {


        k: v


        for k, v in payload.items()


        if k not in ["created_at", "updated_at", "deleted_at"]


    }





    # Calculer ecart si manquant mais qte_prevue et qte_recue disponibles





    if (


        payload["ecart"] is None


        and payload["qte_prevue"] is not None


        and payload["qte_recue"] is not None


    ):





        payload["ecart"] = _compute_ecart(payload["qte_prevue"], payload["qte_recue"])





        logger.info(f"save_envoi_to_supabase: computed ecart={payload['ecart']}")





    # Calculer delai_calcule si manquant mais dates disponibles





    if (


        payload["delai_calcule"] is None


        and payload["date_envoi"]


        and payload["date_reception"]


    ):





        payload["delai_calcule"] = _compute_delai(


            payload["date_envoi"], payload["date_reception"]


        )





        logger.info(


            f"save_envoi_to_supabase: computed delai_calcule={payload['delai_calcule']}"


        )





    # Warn pour colonnes manquantes dans l'envoi source





    for col in ENVOIS_COLUMNS:





        if col not in envoi and col not in [


            "ecart",


            "delai_calcule",


        ]:  # Ces deux sont calculà©s





            # Và©rifier les mappings alternatifs





            alt_names = {


                "id": ["uuid"],  # id peut venir de uuid


                "qte_prevue": ["qte_prev", "quantite_prevue"],


                "qte_recue": ["quantite_receptionnee", "quantite_recue"],


                "poids": ["poids_kg"],


            }





            found_alt = False





            if col in alt_names:





                for alt in alt_names[col]:





                    if alt in envoi:





                        found_alt = True





                        break





            if not found_alt:





                logger.debug(


                    f"save_envoi_to_supabase: column '{col}' not in source envoi"


                )





    # Log payload final (sans secrets)





    logger.info(


        f"save_envoi_to_supabase: id={id_val}, payload_keys={list(payload.keys())}"


    )





    logger.debug(f"save_envoi_to_supabase: full payload={payload}")





    # Upsert dans public.envois avec on_conflict="id"





    try:





        supabase.rest_upsert("envois", payload, on_conflict="id")





        logger.info(f"save_envoi_to_supabase: SUCCESS id={id_val}")





    except Exception as e:





        logger.error(f"save_envoi_to_supabase: FAILED id={id_val}, error={e}")





        # Tenter d'extraire le body PostgREST si disponible





        if hasattr(e, "args") and e.args:





            logger.error(f"save_envoi_to_supabase: PostgREST body={e.args}")





        raise








def mark_envoi_received(envoi_id: str, reception: Dict[str, Any]) -> None:


    """





    Marque un envoi comme reà§u en mettant à  jour les champs de rà©ception.











    Calcule automatiquement:





    - ecart = qte_recue - qte_prevue (si qte_prevue NULL †’ ecart = qte_recue)





    - statut = "Clà´turà©" si qte_recue == qte_prevue ET qte_prevue non NULL, sinon "Action requise"





    - delai_calcule = heures entre date_envoi et date_reception (ceil)











    Args:





        envoi_id: ID de l'envoi à  mettre à  jour





        reception: Dictionnaire contenant:





            - qte_recue (ou quantite_receptionnee)





            - date_reception





            - etat_reception (optionnel)





            - commentaire_reception (optionnel)





            - receptionnaire (optionnel)











    Raises:





        RuntimeError: Si l'envoi n'existe pas ou Supabase erreur





    """





    from src.supabase_client import SupabaseClient





    supabase = SupabaseClient()





    # Rà©cupà©rer l'envoi existant pour obtenir qte_prevue et date_envoi





    try:





        rows = supabase.rest_select(


            "envois",


            select="id,qte_prevue,date_envoi",


            params={"id": f"eq.{envoi_id}"},


            limit=1,


        )





        if not rows or len(rows) == 0:





            logger.error(f"mark_envoi_received: envoi not found id={envoi_id}")





            raise RuntimeError(f"Envoi not found: {envoi_id}")





        row = rows[0]





        qte_prevue = row.get("qte_prevue")





        date_envoi = row.get("date_envoi")





        logger.info(


            f"mark_envoi_received: found envoi id={envoi_id}, qte_prevue={qte_prevue}, date_envoi={date_envoi}"


        )





    except Exception as e:





        logger.error(


            f"mark_envoi_received: failed to fetch envoi id={envoi_id}, error={e}"


        )





        raise





    # Extraire les donnà©es de rà©ception





    qte_recue = _normalize_number(


        reception.get("qte_recue")


        or reception.get("quantite_receptionnee")


        or reception.get("quantite_recue")


    )





    date_reception = _normalize_date(reception.get("date_reception"))





    etat_reception = reception.get("etat_reception")





    commentaire_reception = reception.get("commentaire_reception")





    receptionnaire = reception.get("receptionnaire")





    # Calcul à©cart: qte_recue - qte_prevue (si qte_prevue NULL †’ ecart = qte_recue)





    if qte_prevue is None:





        ecart = qte_recue if qte_recue is not None else 0





    else:





        qte_prevue_float = _normalize_number(qte_prevue) or 0





        qte_recue_float = qte_recue if qte_recue is not None else 0





        ecart = qte_recue_float - qte_prevue_float





    # Dà©terminer statut: "Clà´turà©" si qte_recue == qte_prevue ET qte_prevue non NULL





    if qte_prevue is not None and qte_recue is not None:





        qte_prevue_float = _normalize_number(qte_prevue) or 0





        qte_recue_float = qte_recue





        if (


            qte_prevue_float and abs(qte_recue_float - qte_prevue_float) < 0.001


        ):  # Tolà©rance float





            statut = "Clà´turà©"





        else:





            statut = "Action requise"





    else:





        statut = "Action requise"





    # Calcul dà©lai





    delai_calcule = _compute_delai(date_envoi, date_reception)





    logger.info(


        f"mark_envoi_received: computed ecart={ecart}, delai_calcule={delai_calcule}, statut={statut}"


    )





    # Payload d'update





    update = {


        "qte_recue": qte_recue,


        "ecart": ecart,


        "delai_calcule": delai_calcule,


        "receptionnaire": receptionnaire,


        "date_reception": date_reception,


        "etat_reception": etat_reception,


        "commentaire_reception": commentaire_reception,


        "statut": statut,


    }





    # Log payload





    logger.info(


        f"mark_envoi_received: id={envoi_id}, update_keys={list(update.keys())}"


    )





    logger.debug(f"mark_envoi_received: full update={update}")





    # Update via rest_update





    try:





        supabase.rest_update("envois", filter_expr=f"id=eq.{envoi_id}", updates=update)





        logger.info(f"mark_envoi_received: SUCCESS id={envoi_id}")





    except Exception as e:





        logger.error(f"mark_envoi_received: FAILED id={envoi_id}, error={e}")





        if hasattr(e, "args") and e.args:





            logger.error(f"mark_envoi_received: PostgREST body={e.args}")





        raise


