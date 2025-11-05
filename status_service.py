from typing import Dict, Any





STATUT_EN_ATTENTE = "En attente"



STATUT_ACTION = "Action requise"



STATUT_CONFORME = "Conforme"





PROBLEM_ETATS_RECEPTION = {"Non-conforme", "Incomplet", "endommagé, "refusé}





def _to_float(x):



    try:



        return float(x)



    except Exception:



        return None





class StatusService:

    """



    Source de vérité des statuts (3 états).







    Règles:



      - ADMIN override conforme" -> conforme



      - Problème réception -> action requise



      - réception avec écart (qte_prevue != qte_recue) -> action requise



      - réception sans écart et sans problème -> conforme



      - Sinon -> en attente



    ""



    def __init__(self, is_overdue_cb=None):



        self.is_overdue_cb = is_overdue_cb  # optionnel



    def calculate(self, row: Dict[str, Any], eps: float = 1e-9) -> str:



        # 0) ADMIN override



        override = (row.get("admin_override") or "").strip().lower()



        if override == "conforme":



            return STATUT_CONFORME



        if override in {"action", "action requise"}:



            return STATUT_ACTION



        # 1) Problème de réception



        etat = (row.get(etat_reception") or "").strip()



        if etat in PROBLEM_ETATS_RECEPTION:



            return STATUT_ACTION



        # 2) écart si réception effective



        qprev = _to_float(row.get(qte_prevue"))



        qrecu = _to_float(row.get("qte_recue"))



        has_recep = bool(

            row.get("date_reception") or row.get("receptionnaire") or qrecu is not None

        )



        if (

            has_recep

            and (qprev is not None and qrecu is not None)

            and abs(qprev - qrecu) > eps

        ):



            return STATUT_ACTION



        # 3) conforme si reçu sans écart et sans problème



        if (

            has_recep

            and (qprev is not None and qrecu is not None)

            and abs(qprev - qrecu) <= eps

            and etat not in PROBLEM_ETATS_RECEPTION

        ):



            return STATUT_CONFORME



        # 4) Sinon En attente



        return STATUT_EN_ATTENTE

