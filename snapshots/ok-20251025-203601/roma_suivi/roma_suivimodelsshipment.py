




from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Any

from ..config import RomaConfig


STATUTS = ["Nouveau", "En attente", "Action requise", "Conforme", "Annulà©"]





ETATS_RECEPTION = ["OK", "Partielle", "Refusà©e"]








@dataclass


class Shipment:


    """Reprà©sente un envoi logistique."""





    id: str





    type: str





    description: str





    expediteur: str





    destinataire: str





    adresse: str





    date_envoi: date | None





    date_prevue: date | None





    statut: str





    quantite_prevue: float





    quantite_recue: float





    ecart: float





    delai_calcule: int





    receptionnaire: str





    date_reception: date | None





    commentaire_reception: str





    etat_reception: str





    poids_kg: float





    transporteur: str





    mode: str





    cout_transport: float





    created_at: datetime





    updated_at: datetime





    metadata: dict[str, Any] = field(default_factory=dict)





    @classmethod


    def from_dict(cls, data: dict[str, Any]) -> Shipment:


        """Crà©e un envoi à  partir d'un dictionnaire brut."""





        def _parse_date(value: Any):





            if value in (None, ""):





                return None





            if isinstance(value, datetime):





                return value.date()





            if isinstance(value, date):





                return value





            return datetime.fromisoformat(str(value)).date()





        def _parse_float(value: Any) -> float:





            if value in (None, ""):





                return 0.0





            return float(value)





        def _parse_datetime(value: Any) -> datetime:





            if value in (None, ""):





                return datetime.utcnow()





            if isinstance(value, datetime):





                return value





            if isinstance(value, date):





                return datetime.combine(value, datetime.min.time())





            return datetime.fromisoformat(str(value))





        return cls(


            id=str(data.get("id")),


            type=str(data.get("type", "")),


            description=str(data.get("description", "")),


            expediteur=str(data.get("expediteur", "")),


            destinataire=str(data.get("destinataire", "")),


            adresse=str(data.get("adresse", "")),


            date_envoi=_parse_date(data.get("date_envoi")),


            date_prevue=_parse_date(data.get("date_prevue")),


            statut=str(data.get("statut", "Nouveau")),


            quantite_prevue=_parse_float(data.get("quantite_prevue")),


            quantite_recue=_parse_float(data.get("quantite_recue")),


            ecart=_parse_float(data.get("ecart", 0.0)),


            delai_calcule=int(data.get("delai_calcule", 0)),


            receptionnaire=str(data.get("receptionnaire", "")),


            date_reception=_parse_date(data.get("date_reception")),


            commentaire_reception=str(data.get("commentaire_reception", "")),


            etat_reception=str(data.get("etat_reception", "OK")),


            poids_kg=_parse_float(data.get("poids_kg", 0.0)),


            transporteur=str(data.get("transporteur", "")),


            mode=str(data.get("mode", "")),


            cout_transport=_parse_float(data.get("cout_transport", 0.0)),


            created_at=_parse_datetime(data.get("created_at")),


            updated_at=_parse_datetime(data.get("updated_at")),


            metadata={


                k: v


                for k, v in data.items()


                if k


                not in {


                    "id",


                    "type",


                    "description",


                    "expediteur",


                    "destinataire",


                    "adresse",


                    "date_envoi",


                    "date_prevue",


                    "statut",


                    "quantite_prevue",


                    "quantite_recue",


                    "ecart",


                    "delai_calcule",


                    "receptionnaire",


                    "date_reception",


                    "commentaire_reception",


                    "etat_reception",


                    "poids_kg",


                    "transporteur",


                    "mode",


                    "cout_transport",


                    "created_at",


                    "updated_at",


                }


            },


        )





    def to_dict(self) -> dict[str, Any]:


        """Convertit l'objet en dictionnaire sà©rialisable."""





        return {


            "id": self.id,


            "type": self.type,


            "description": self.description,


            "expediteur": self.expediteur,


            "destinataire": self.destinataire,


            "adresse": self.adresse,


            "date_envoi": self.date_envoi.isoformat() if self.date_envoi else None,


            "date_prevue": self.date_prevue.isoformat() if self.date_prevue else None,


            "statut": self.statut,


            "quantite_prevue": self.quantite_prevue,


            "quantite_recue": self.quantite_recue,


            "ecart": self.ecart,


            "delai_calcule": self.delai_calcule,


            "receptionnaire": self.receptionnaire,


            "date_reception": (


                self.date_reception.isoformat() if self.date_reception else None


            ),


            "commentaire_reception": self.commentaire_reception,


            "etat_reception": self.etat_reception,


            "poids_kg": self.poids_kg,


            "transporteur": self.transporteur,


            "mode": self.mode,


            "cout_transport": self.cout_transport,


            "created_at": (


                self.created_at.isoformat()


                if isinstance(self.created_at, datetime)


                else str(self.created_at)


            ),


            "updated_at": (


                self.updated_at.isoformat()


                if isinstance(self.updated_at, datetime)


                else str(self.updated_at)


            ),


            **self.metadata,


        }








def calculer_delai(shipment: Shipment, aujourd_hui: date | None = None) -> int:


    """Calcule le dà©lai restant ou le retard en jours."""





    if shipment.date_prevue is None:





        return 0





    today = aujourd_hui or date.today()





    delta = (shipment.date_prevue - today).days





    return delta








def determiner_couleur(shipment: Shipment, config: RomaConfig) -> str:


    """Retourne la couleur hexadà©cimale à  appliquer pour un envoi."""





    if shipment.statut == "Conforme" and shipment.etat_reception == "OK":





        return config.couleurs_statuts.get("Conforme", "#059669")





    if shipment.statut == "Action requise":





        return config.couleurs_statuts.get("Action requise", "#DC2626")





    if shipment.date_prevue and shipment.date_reception is None:





        if shipment.date_prevue < date.today():





            return config.couleurs_statuts.get("Action requise", "#DC2626")





    if shipment.statut in ("Nouveau", "En attente"):





        return config.couleurs_statuts.get(shipment.statut, "#F97316")





    return config.couleurs_statuts.get(shipment.statut, "#4B5563")








def badge_urgent(shipment: Shipment, config: RomaConfig) -> bool:


    """Indique si le badge URGENT doit être affichà©."""





    if shipment.date_prevue is None or shipment.date_reception:





        return False





    retard = (date.today() - shipment.date_prevue).days





    return retard > max(0, config.seuil_retard_jours)


