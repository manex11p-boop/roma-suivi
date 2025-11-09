




"""





Pydantic models for the application's data structures.





"""








from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class Envoi(BaseModel):


    """





    Represents a single shipment (envoi).





    """





    id: UUID = Field(default_factory=uuid4)





    type_envoi: Optional[str] = None





    reference: Optional[str] = None





    description: Optional[str] = None





    expediteur: Optional[str] = None





    destinataire: Optional[str] = None





    adresse: Optional[str] = None





    date_envoi: Optional[datetime] = None





    statut: str = "En cours"





    quantite_prevue: Optional[int] = None





    quantite_receptionnee: Optional[int] = None





    ecart: Optional[int] = None





    receptionnaire: Optional[str] = None





    date_reception: Optional[datetime] = None





    commentaire_recep: Optional[str] = None





    etat_recep: Optional[str] = None





    date_prevue: Optional[datetime] = None





    poids_kg: Optional[float] = None





    transporteur: Optional[str] = None





    mode_transport: Optional[str] = None





    cout_transport: Optional[float] = None





    # Timestamps





    created_at: datetime = Field(default_factory=datetime.now)





    updated_at: datetime = Field(default_factory=datetime.now)





    class Config:





        orm_mode = True





        # Allows to use field names that are not valid Python identifiers





        allow_population_by_field_name = True





        # Example for aliasing if needed, e.g. if db columns are different





        # fields = {





        #     'type_envoi': 'type'





        # }


