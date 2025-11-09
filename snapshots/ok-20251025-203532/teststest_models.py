




from datetime import date, datetime, timedelta

from roma_suivi.config import RomaConfig
from roma_suivi.models.shipment import (
    Shipment,
    badge_urgent,
    calculer_delai,
    determiner_couleur,
)


def make_shipment(**kwargs):





    base = {


        "id": "ROMA-1",


        "type": "pià¨ces",


        "description": "Test",


        "expediteur": "A",


        "destinataire": "B",


        "adresse": "C",


        "date_envoi": date.today().isoformat(),


        "date_prevue": date.today().isoformat(),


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


        "mode": "route",


        "cout_transport": 0,


        "created_at": datetime.utcnow().isoformat(),


        "updated_at": datetime.utcnow().isoformat(),


    }





    base.update(kwargs)





    return Shipment.from_dict(base)








def test_couleur_nouveau():





    config = RomaConfig()





    shipment = make_shipment(statut="Nouveau")





    assert determiner_couleur(shipment, config) == config.couleurs_statuts["Nouveau"]








def test_couleur_retard():





    config = RomaConfig()





    shipment = make_shipment(


        statut="En attente", date_prevue=(date.today() - timedelta(days=1)).isoformat()


    )





    assert (


        determiner_couleur(shipment, config)


        == config.couleurs_statuts["Action requise"]


    )








def test_couleur_conforme():





    config = RomaConfig()





    shipment = make_shipment(statut="Conforme", etat_reception="OK")





    assert determiner_couleur(shipment, config) == config.couleurs_statuts["Conforme"]








def test_calcul_delai():





    shipment = make_shipment(date_prevue=(date.today() + timedelta(days=3)).isoformat())





    assert calculer_delai(shipment) == 3








def test_badge_urgent():





    config = RomaConfig(seuil_retard_jours=1)





    shipment = make_shipment(date_prevue=(date.today() - timedelta(days=3)).isoformat())





    assert badge_urgent(shipment, config) is True


