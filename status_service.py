from typing import Dict, Any

STATUT_EN_ATTENTE = "En attente"
STATUT_ACTION = "Action requise"
STATUT_CONFORME = "Conforme"

PROBLEM_ETATS_RECEPTION = {"Non-conforme", "Incomplet", "Endommagé", "Refusé"}


def _f(x):
    try:
        return float(x)
    except Exception:
        return None


class StatusService:
    def __init__(self, is_overdue_cb=None):
        # is_overdue_cb(row)->bool  (injecté par MainWindow)
        self.is_overdue_cb = is_overdue_cb

    def calculate(self, row: Dict[str, Any], eps: float = 1e-9) -> str:
        # 0) ADMIN override
        override = (row.get("admin_override") or "").strip().lower()
        if override == "conforme":
            return STATUT_CONFORME
        if override in {"action", "action requise"}:
            return STATUT_ACTION

        # 1) Problèmes de réception
        etat = (row.get("etat_reception") or "").strip()
        if etat in PROBLEM_ETATS_RECEPTION:
            return STATUT_ACTION

        # 2) Écart s'il y a réception effective
        qp, qr = _f(row.get("qte_prevue")), _f(row.get("qte_recue"))
        has_recep = bool(row.get("date_reception") or row.get("receptionnaire") or qr is not None)
        if has_recep and qp is not None and qr is not None and abs(qp - qr) > eps:
            return STATUT_ACTION

        # 3) Retard si non reçu
        if self.is_overdue_cb and not has_recep:
            try:
                if self.is_overdue_cb(row):
                    # On garde seulement les 3 statuts canoniques; laisser En attente
                    pass
            except Exception:
                pass

        # 4) Conforme si reçu sans écart/problème
        if has_recep and qp is not None and qr is not None and abs(qp - qr) <= eps and etat not in PROBLEM_ETATS_RECEPTION:
            return STATUT_CONFORME

        # 5) Sinon En attente
        return STATUT_EN_ATTENTE
