




from typing import Any, Callable, Dict


def normalize_int(x):





    if x is None or x == "":





        return None





    try:





        return int(str(x).replace(",", ".").split(".")[0])





    except Exception:





        return None








def normalize_float(x):





    if x is None or x == "":





        return None





    try:





        return float(str(x).replace(",", "."))





    except Exception:





        return None








# Mapping des noms locaux -> colonnes Supabase





ENVOIS_COLUMN_MAP = {


    # locaux : distants


    "reference": "reference",


    "qte_prevue": "qte_prevue",


    "qte_recue": "qte_recue",


    # alias locaux "poids" et "cout" †’ colonnes rà©elles cà´tà© Supabase


    "poids": "poids_kg",  # <- adapte ici si ta table distante a "poids"


    "cout": "cout_transport",  # <- adapte ici si ta table distante a "cout"


    "ecart": "ecart",


    "type": "type",


    "description": "description",


    "expediteur": "expediteur",


    "destinataire": "destinataire",


    "adresse": "adresse",


    "date_envoi": "date_envoi",


    "mode": "mode",


    "transporteur": "transporteur",


}








# Casts / normalisation par champ distant





CASTERS: Dict[str, Callable[[Any], Any]] = {


    "qte_prevue": normalize_int,


    "qte_recue": normalize_int,


    "ecart": normalize_int,


    "poids_kg": normalize_float,


    "cout_transport": normalize_float,


}








def to_supabase_row(local_payload: Dict[str, Any]) -> Dict[str, Any]:





    out: Dict[str, Any] = {}





    for local_key, remote_key in ENVOIS_COLUMN_MAP.items():





        if local_key in local_payload:





            val = local_payload[local_key]





            caster = CASTERS.get(remote_key)





            out[remote_key] = caster(val) if caster else val





    return out


