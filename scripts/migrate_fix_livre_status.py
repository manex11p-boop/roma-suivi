#!/usr/bin/env python3

# -*- coding: utf-8 -*-

"""

Migration utilitaire: remplace les statuts 'Livré' existants par un statut canonique

selon les règles métier (Écart/Problème → Action requise ; Reçu sans écart → Conforme ; sinon En attente).



Lancer une fois:

  python scripts/migrate_fix_livre_status.py

"""

from typing import Optional


try:

    from src.data.local_repository import LocalRepository

except Exception:

    # fallback if run from project root

    from data.local_repository import LocalRepository  # type: ignore


# Statuts canoniques

STATUT_EN_ATTENTE = "En attente"

STATUT_ACTION = "Action requise"

STATUT_CONFORME = "Conforme"

ALLOWED_STATUS = {STATUT_EN_ATTENTE, STATUT_ACTION, STATUT_CONFORME}

PROBLEM_ETATS_RECEPTION = {"Non-conforme", "Incomplet", "Endommagé", "Refusé"}


def normalize_status(value: Optional[str]) -> str:

    s = (value or "").strip()

    lowered = s.lower()

    if lowered in {"en attente", "attente"}:

        return STATUT_EN_ATTENTE

    if lowered in {"action requise", "action", "action reclise", "requise"}:

        return STATUT_ACTION

    if lowered in {"conforme", "ok"}:

        return STATUT_CONFORME

    return ""


def _safe_float(x):

    try:

        return float(x)

    except Exception:

        return None


def calculate_official_status(row: dict, eps: float = 1e-9) -> str:

    # 0) Admin override

    override = (row.get("admin_override") or "").strip().lower()

    if override == "conforme":

        return STATUT_CONFORME

    if override in {"action", "action requise"}:

        return STATUT_ACTION

    # 1) Problèmes

    etat = (row.get("etat_reception") or "").strip()

    if etat in PROBLEM_ETATS_RECEPTION:

        return STATUT_ACTION

    # 2) Écart si réception

    qp = _safe_float(row.get("qte_prevue") or row.get("quantite_prevue"))

    qr = _safe_float(row.get("qte_recue") or row.get("quantite_receptionnee"))

    has_recep = bool(
        row.get("date_reception") or row.get("receptionnaire") or (qr is not None)
    )

    if has_recep and qp is not None and qr is not None and abs(qp - qr) > eps:

        return STATUT_ACTION

    # 3) Conforme si reçu sans écart

    if (
        has_recep
        and qp is not None
        and qr is not None
        and abs(qp - qr) <= eps
        and etat not in PROBLEM_ETATS_RECEPTION
    ):

        return STATUT_CONFORME

    return STATUT_EN_ATTENTE


def migrate_fix_status():

    repo = LocalRepository()

    rows = repo.get_all_envois()

    fixed = 0

    for r in rows:

        s = (r.get("statut") or "").strip()

        if s.lower().startswith("livr"):

            r["admin_override"] = ""

            new_status = calculate_official_status(r)

            new_status = normalize_status(new_status) or STATUT_EN_ATTENTE

            if new_status not in ALLOWED_STATUS:

                new_status = STATUT_EN_ATTENTE

            updates = {
                "admin_override": r.get("admin_override", ""),
                "statut": new_status,
            }

            ok = repo.update_envoi(r.get("id"), updates)

            if ok:

                fixed += 1

    print(f"Migration terminée. Statuts corrigés: {fixed}")


if __name__ == "__main__":

    migrate_fix_status()
