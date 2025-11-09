




"""





Service Supabase simplifià© avec normalisation des colonnes.











Objectif: à‰crire uniquement les colonnes qui existent dans public.envois





avec mapping des alias (quantite_prevue †’ qte_prevue, etc.)





"""








import logging
import os
import time
from typing import Any, Dict, Optional


logger = logging.getLogger(__name__)








# Lazy load supabase client





_supabase_client = None








def get_supabase_client():


    """Get or create Supabase client."""





    global _supabase_client





    if _supabase_client is None:





        from supabase import create_client





        url = os.getenv("SUPABASE_URL")





        key = os.getenv("SUPABASE_ANON_KEY")





        if not url or not key:





            raise RuntimeError("SUPABASE_URL or SUPABASE_ANON_KEY not set")





        _supabase_client = create_client(url, key)





        logger.info("Supabase client initialized")





    return _supabase_client








# Colonnes canoniques de public.envois (ground truth)





SUPA_ENVOIS_COLUMNS = {


    "id",


    "reference",


    "type",


    "description",


    "expediteur",


    "destinataire",


    "statut",


    "etat_reception",


    "date_envoi",


    "date_reception",


    "adresse",


    "receptionnaire",


    "qte_prevue",


    "qte_receptionnee",


    "poids_kg",


    "transporteur",


    "mode",


    "cout",


}








# Mapping des alias vers colonnes canoniques





ALIAS_MAP = {


    "uuid": "id",


    "quantite_prevue": "qte_prevue",


    "quantite_receptionnee": "qte_receptionnee",


    "quantite_recue": "qte_receptionnee",


    "qte_recue": "qte_receptionnee",


    "cout_transport": "cout",


    "poids": "poids_kg",


}








def _now_epoch() -> float:


    """Current time as epoch seconds."""





    return float(time.time())








def _normalize_payload(row: Dict[str, Any]) -> Dict[str, Any]:


    """





    Normalize payload: map aliases and keep only valid columns.











    Args:





        row: Raw payload with mixed column names











    Returns:





        Normalized payload with canonical column names only





    """





    out: Dict[str, Any] = {}





    skipped = []





    for k, v in row.items():





        # Map alias to canonical name





        k_canonical = ALIAS_MAP.get(k, k)





        # Keep only if in canonical columns





        if k_canonical in SUPA_ENVOIS_COLUMNS:





            out[k_canonical] = v





        else:





            skipped.append(k)





    if skipped:





        logger.debug(f"normalize_payload: skipped columns {skipped}")





    logger.info(f"normalize_payload: {len(out)}/{len(row)} columns kept")





    return out








def upsert_envoi(row: Dict[str, Any]) -> Dict[str, Any]:


    """





    Upsert an envoi to Supabase with normalized columns.











    Args:





        row: Envoi data (mixed column names accepted)











    Returns:





        {"status": "OK", "count": int, "ids": [str]}





    """





    try:





        supabase = get_supabase_client()





        payload = _normalize_payload(row)





        if not payload.get("id"):





            logger.warning("upsert_envoi: no 'id' field, Supabase will generate UUID")





        logger.debug(f"upsert_envoi: payload keys={list(payload.keys())}")





        res = supabase.table("envois").upsert(payload, on_conflict="id").execute()





        ids = [r.get("id") for r in (res.data or [])]





        logger.info(f"upsert_envoi: SUCCESS, ids={ids}")





        return {"status": "OK", "count": len(res.data or []), "ids": ids}





    except Exception as e:





        logger.error(f"upsert_envoi: FAILED, error={e}")





        # Try to get PostgREST error details





        if hasattr(e, "args") and e.args:





            logger.error(f"upsert_envoi: PostgREST details={e.args}")





        raise








def mark_envoi_recu(


    row_id: str,


    qte_recue: float,


    etat: str = "Conforme",


    receptionnaire: Optional[str] = None,


    date_reception: Optional[float] = None,


) -> Dict[str, Any]:


    """





    Mark an envoi as received with reception details.











    Args:





        row_id: Envoi ID (UUID)





        qte_recue: Quantity received





        etat: Reception state (default "Conforme")





        receptionnaire: Person who received (optional)





        date_reception: Reception date as epoch (default: now)











    Returns:





        {"status": "OK", "updated": int}





    """





    try:





        supabase = get_supabase_client()





        update = {


            "qte_receptionnee": qte_recue,


            "etat_reception": etat,


            "date_reception": date_reception or _now_epoch(),


        }





        if receptionnaire:





            update["receptionnaire"] = receptionnaire





        logger.debug(f"mark_envoi_recu: id={row_id}, update={update}")





        res = supabase.table("envois").update(update).eq("id", row_id).execute()





        logger.info(f"mark_envoi_recu: SUCCESS, id={row_id}")





        return {"status": "OK", "updated": len(res.data or [])}





    except Exception as e:





        logger.error(f"mark_envoi_recu: FAILED, id={row_id}, error={e}")





        if hasattr(e, "args") and e.args:





            logger.error(f"mark_envoi_recu: PostgREST details={e.args}")





        raise








def get_envoi(row_id: str) -> Optional[Dict[str, Any]]:


    """





    Get a single envoi by ID.











    Args:





        row_id: Envoi ID (UUID)











    Returns:





        Envoi data or None if not found





    """





    try:





        supabase = get_supabase_client()





        res = supabase.table("envois").select("*").eq("id", row_id).limit(1).execute()





        if res.data and len(res.data) > 0:





            logger.info(f"get_envoi: found id={row_id}")





            return res.data[0]





        else:





            logger.warning(f"get_envoi: not found id={row_id}")





            return None





    except Exception as e:





        logger.error(f"get_envoi: FAILED, id={row_id}, error={e}")





        raise








def list_envois(limit: int = 100) -> list:


    """





    List recent envois.











    Args:





        limit: Max number of rows











    Returns:





        List of envoi dicts





    """





    try:





        supabase = get_supabase_client()





        res = (


            supabase.table("envois")


            .select("*")


            .order("date_envoi", desc=True)


            .limit(limit)


            .execute()


        )





        logger.info(f"list_envois: returned {len(res.data or [])} rows")





        return res.data or []





    except Exception as e:





        logger.error(f"list_envois: FAILED, error={e}")





        raise


