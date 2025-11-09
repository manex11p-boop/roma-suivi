




# src/normalize.py








from typing import Any, Dict, Optional


def _to_int(v: Any) -> Optional[int]:





    if v in ("", None):





        return None





    try:





        return int(float(str(v).replace(",", ".")))





    except Exception:





        return None








def _to_float(v: Any) -> Optional[float]:





    if v in ("", None):





        return None





    try:





        return float(str(v).replace(",", "."))





    except Exception:





        return None








def _to_text(v: Any) -> Optional[str]:





    if v is None:





        return None





    s = str(v).strip()





    return s if s else None








def normalize_envoi(payload: Dict[str, Any]) -> Dict[str, Any]:


    """Coerce les types + renomme les champs pour Supabase."""





    out = dict(payload)  # copie





    # FIX: Mapping des colonnes renommà©es SQLite †’ Supabase





    # quantite_* †’ qte_*





    if "quantite_prevue" in out and "qte_prevue" not in out:





        out["qte_prevue"] = out.pop("quantite_prevue")





    if "quantite_receptionnee" in out and "qte_recue" not in out:





        out["qte_recue"] = out.pop("quantite_receptionnee")





    # FIX: poids_kg †’ poids, cout_transport †’ cout





    if "poids_kg" in out and "poids" not in out:





        out["poids"] = out.pop("poids_kg")





    if "cout_transport" in out and "cout" not in out:





        out["cout"] = out.pop("cout_transport")





    # Coercions





    out["qte_prevue"] = _to_int(out.get("qte_prevue"))





    out["qte_recue"] = _to_int(out.get("qte_recue"))





    out["ecart"] = (


        None


        if out.get("qte_prevue") is None or out.get("qte_recue") is None


        else (out["qte_recue"] - out["qte_prevue"])


    )





    out["poids"] = _to_float(out.get("poids"))





    out["cout"] = _to_float(out.get("cout"))





    out["reference"] = _to_text(out.get("reference"))





    out["type"] = _to_text(out.get("type"))





    out["expediteur"] = _to_text(out.get("expediteur"))





    out["destinataire"] = _to_text(out.get("destinataire"))





    out["adresse"] = _to_text(out.get("adresse"))





    out["transporteur"] = _to_text(out.get("transporteur"))





    out["mode"] = _to_text(out.get("mode"))





    out["statut"] = _to_text(out.get("statut"))





    out["commentaire_reception"] = _to_text(out.get("commentaire_reception"))





    out["receptionnaire"] = _to_text(out.get("receptionnaire"))





    out["site_code"] = _to_text(out.get("site_code"))





    # Dates: on laisse None si vide, Supabase accepte NULL





    for key in ("date_envoi", "date_reception", "date_prevue"):





        if out.get(key) in ("", None):





            out[key] = None





    return out


