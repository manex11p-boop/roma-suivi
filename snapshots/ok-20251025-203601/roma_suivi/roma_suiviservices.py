




from __future__ import annotations


"""Services mà©tiers : import/export et fusion de conflits."""








import csv
import io
from datetime import datetime

from .models.shipment import Shipment


class ImportErrorLigne(Exception):


    """Exception levà©e lorsque des donnà©es sont invalides."""








def importer_csv(contenu: str) -> tuple[list[Shipment], list[dict[str, str]]]:


    """Importe un CSV d'envois et retourne les envois valides et erreurs."""





    reader = csv.DictReader(io.StringIO(contenu))





    shipments: list[Shipment] = []





    erreurs: list[dict[str, str]] = []





    for ligne_no, ligne in enumerate(reader, start=2):





        try:





            if not ligne.get("id"):





                raise ImportErrorLigne("Identifiant manquant")





            shipments.append(Shipment.from_dict(ligne))





        except Exception as exc:





            erreurs.append({"ligne": str(ligne_no), "erreur": str(exc)})





    return shipments, erreurs








def merge_last_write_wins(local: Shipment, distant: Shipment) -> Shipment:


    """Rà©sout un conflit en gardant la version la plus rà©cente."""





    local_updated = (


        local.updated_at


        if isinstance(local.updated_at, datetime)


        else datetime.fromisoformat(str(local.updated_at))


    )





    distant_updated = (


        distant.updated_at


        if isinstance(distant.updated_at, datetime)


        else datetime.fromisoformat(str(distant.updated_at))


    )





    return distant if distant_updated >= local_updated else local








def fusionner_commentaires(local: Shipment, distant: Shipment) -> Shipment:


    """Fusionne les commentaires et quantità©s en privilà©giant les donnà©es rà©centes."""





    merged = local.to_dict()





    merged["quantite_recue"] = max(local.quantite_recue, distant.quantite_recue)





    merged["commentaire_reception"] = "\n".join(


        filter(


            None,


            {


                str(local.commentaire_reception).strip(),


                str(distant.commentaire_reception).strip(),


            },


        )


    )





    merged["updated_at"] = max(str(local.updated_at), str(distant.updated_at))





    return Shipment.from_dict(merged)


