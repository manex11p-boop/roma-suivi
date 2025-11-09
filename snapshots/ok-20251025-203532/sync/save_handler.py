




import os
from datetime import datetime
from typing import Any, Dict

from src.models import EnvoiPayload
from src.sync.envois_sync import upsert_envoi


SITE_CODE = os.getenv("SITE_CODE", "SITE")








def _to_int(value: Any):





    try:





        return int(value) if value not in ("", None) else None





    except Exception:





        return None








def _to_float(value: Any):





    try:





        return float(value) if value not in ("", None) else None





    except Exception:





        return None








def on_save_click(values: Dict[str, Any]):


    """Prepare payload from UI values and push to Supabase."""





    ref = (values.get("reference") or "").strip()





    if not ref:





        ref = f"{SITE_CODE}-{datetime.now().strftime('%Y%m%d-%H%M%S')}"





    payload = EnvoiPayload(


        reference=ref,


        site_code=SITE_CODE,


        type=values.get("type"),


        description=values.get("description"),


        expediteur=values.get("expediteur"),


        destinataire=values.get("destinataire"),


        adresse=values.get("adresse"),


        date_envoi=datetime.utcnow(),


        statut=values.get("statut") or "envoyà©",


        qte_prevue=_to_int(values.get("qte_prevue")),


        qte_recue=_to_int(values.get("qte_recue")),


        poids_kg=_to_float(values.get("poids_kg")),


        transporteur=values.get("transporteur"),


        mode=values.get("mode"),


        cout_transport=_to_float(values.get("cout_transport")),


    )





    return upsert_envoi(payload)


