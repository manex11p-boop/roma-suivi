# models.py





from dataclasses import asdict, dataclass
from typing import Optional


@dataclass


class EnvoiPayload:


    """





    Représente la structure de données pour un envoi, alignée sur la table Supabase.





    Utilisé pour la validation de type et la sérialisation avant l'envoi à l'API.





    """





    # Champs obligatoires





    envoi_id: str





    site_code: str





    created_at: str  # Utiliser str pour le format ISO 8601





    statut: str





    # Champs optionnels





    destinataire: Optional[str] = None





    type_envoi: Optional[str] = None





    date_statut: Optional[str] = None





    poids_kg: Optional[float] = None





    coli_id: Optional[str] = None





    # Champ pour le suivi de la synchronisation





    last_synced_at: Optional[str] = None





    def to_dict(self):


        """Convertit le dataclass en dictionnaire pour l'envoi à Supabase."""





        return asdict(self)








if __name__ == "__main__":





    # Exemple de création et de conversion





    from datetime import datetime





    now_iso = datetime.now().isoformat()





    envoi_test = EnvoiPayload(


        envoi_id="TEST-12345",


        site_code="SITEA",


        created_at=now_iso,


        statut="Pris en charge",


        destinataire="John Doe",


        type_envoi="Colis",


        date_statut=now_iso,


        poids_kg=2.5,


        coli_id="COLIS-67890",


        last_synced_at=now_iso,


    )





    print("EnvoiPayload instance:")





    print(envoi_test)





    print("\nConverted to dictionary:")





    print(envoi_test.to_dict())


