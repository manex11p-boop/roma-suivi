




from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Any, Dict, Optional


def _int_or_none(v) -> Optional[int]:





    try:





        if v is None or str(v).strip() == "":





            return None





        return int(float(str(v).replace(",", ".")))





    except Exception:





        return None








def _float_or_none(v) -> Optional[float]:





    try:





        if v is None or str(v).strip() == "":





            return None





        return float(str(v).replace(",", "."))





    except Exception:





        return None








def _dt_or_none(v) -> Optional[str]:





    if v is None or str(v).strip() == "":





        return None





    if isinstance(v, datetime):





        return v.isoformat()





    try:





        # trust ISO-like strings





        s = str(v).strip()





        # trim microseconds/trailing Z variations





        if "T" in s and s.endswith("Z"):





            return s[:-1]





        return s





    except Exception:





        return None








@dataclass


class EnvoiPayload:





    # IMPORTANT: do not send id from app; DB should generate uuid





    reference: str





    site_code: str





    type: Optional[str] = None





    description: Optional[str] = None





    expediteur: Optional[str] = None





    destinataire: Optional[str] = None





    adresse: Optional[str] = None





    date_envoi: Optional[str] = None  # timestamptz ISO str





    statut: Optional[str] = None





    qte_prevue: Optional[int] = None





    qte_recue: Optional[int] = None





    ecart: Optional[int] = None





    poids_kg: Optional[float] = None





    transporteur: Optional[str] = None





    mode: Optional[str] = None





    cout_transport: Optional[float] = None





    created_at: Optional[str] = None  # set by DB





    updated_at: Optional[str] = None  # set by DB





    def normalize(self) -> None:





        if not self.site_code or not str(self.site_code).strip():





            raise ValueError("site_code obligatoire")





        self.site_code = str(self.site_code).strip()





        # normalize types





        self.qte_prevue = _int_or_none(self.qte_prevue)





        self.qte_recue = _int_or_none(self.qte_recue)





        self.poids_kg = _float_or_none(self.poids_kg)





        self.cout_transport = _float_or_none(self.cout_transport)





        self.date_envoi = _dt_or_none(self.date_envoi)





        # compute ecart if missing: coalesce(qte_prevue,0) - coalesce(qte_recue,0)





        if self.ecart is None:





            qp = self.qte_prevue or 0





            qr = self.qte_recue or 0





            self.ecart = int(qp - qr)





    def to_record(self) -> Dict[str, Any]:





        if not self.reference or not str(self.reference).strip():





            raise ValueError("reference obligatoire")





        self.normalize()





        d = asdict(self)





        # Remove DB-managed fields and None values





        d.pop("created_at", None)





        d.pop("updated_at", None)





        cleaned = {k: v for k, v in d.items() if v is not None}





        return cleaned


