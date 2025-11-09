




from datetime import datetime, timedelta

from roma_suivi.models.shipment import Shipment
from roma_suivi.services import (
    fusionner_commentaires,
    importer_csv,
    merge_last_write_wins,
)


def test_importer_csv_ignore_incomplet():





    contenu = """id,description





,Test incomplet





ROMA-1,Valide





"""





    shipments, erreurs = importer_csv(contenu)





    assert len(shipments) == 1





    assert shipments[0].id == "ROMA-1"





    assert erreurs and erreurs[0]["ligne"] == "2"








def test_merge_last_write_wins():





    base = {


        "id": "ROMA-1",


        "type": "pià¨ces",


        "description": "Test",


        "expediteur": "A",


        "destinataire": "B",


        "adresse": "C",


        "date_envoi": "2023-09-01",


        "date_prevue": "2023-09-05",


        "statut": "Nouveau",


        "quantite_prevue": 10,


        "quantite_recue": 0,


        "ecart": 0,


        "delai_calcule": 0,


        "receptionnaire": "",


        "date_reception": None,


        "commentaire_reception": "",


        "etat_reception": "OK",


        "poids_kg": 0,


        "transporteur": "",


        "mode": "air",


        "cout_transport": 0,


        "created_at": datetime.utcnow().isoformat(),


        "updated_at": (datetime.utcnow() - timedelta(days=1)).isoformat(),


    }





    local = Shipment.from_dict(base)





    distant = Shipment.from_dict(


        {


            **base,


            "commentaire_reception": "Nouvelle info",


            "updated_at": datetime.utcnow().isoformat(),


        }


    )





    merged = merge_last_write_wins(local, distant)





    assert merged.commentaire_reception == "Nouvelle info"








def test_fusionner_commentaires():





    base = {


        "id": "ROMA-1",


        "type": "pià¨ces",


        "description": "Test",


        "expediteur": "A",


        "destinataire": "B",


        "adresse": "C",


        "date_envoi": "2023-09-01",


        "date_prevue": "2023-09-05",


        "statut": "Nouveau",


        "quantite_prevue": 10,


        "quantite_recue": 3,


        "ecart": 0,


        "delai_calcule": 0,


        "receptionnaire": "",


        "date_reception": None,


        "commentaire_reception": "Loc",


        "etat_reception": "OK",


        "poids_kg": 0,


        "transporteur": "",


        "mode": "air",


        "cout_transport": 0,


        "created_at": datetime.utcnow().isoformat(),


        "updated_at": datetime.utcnow().isoformat(),


    }





    local = Shipment.from_dict(base)





    distant = Shipment.from_dict(


        {**base, "quantite_recue": 5, "commentaire_reception": "Dist"}


    )





    fusion = fusionner_commentaires(local, distant)





    assert fusion.quantite_recue == 5





    assert (


        "Loc" in fusion.commentaire_reception and "Dist" in fusion.commentaire_reception


    )


