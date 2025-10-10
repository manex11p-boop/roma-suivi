# gestion.py
# -*- coding: utf-8 -*-

from typing import Iterable, Tuple
from PyQt5.QtCore import QTimer
from PyQt5.QtWidgets import QAbstractItemView

__all__ = ["USE_REALTIME", "apply_role", "wire_auto_refresh"]

# ----------------------------------------------------------------------
# Config "temps rÃ©el"
# Laisser False si tu es en mode "pull" (SQLite local, Firestore sans listen, etc.).
# Passe Ã  True quand tu brancheras un client avec abonnements (ex: Supabase Realtime).
# ----------------------------------------------------------------------
USE_REALTIME = False


def apply_role(
    win,
    niveau: int,
    editable_widget_names: Iterable[str] = (
        "btn_add",
        "btn_edit",
        "btn_delete",
        "btn_save",
        "action_add",
        "action_edit",
        "action_delete",
    ),
    # Essaie plusieurs noms possibles pour une vue tableau
    table_names: Tuple[str, ...] = ("tableView", "tableWidget", "table"),
) -> bool:
    """
    Applique les droits d'Ã©dition selon le niveau d'accÃ¨s.
      - niveau == 1 -> admin (plein accÃ¨s)
      - sinon       -> lecture seule

    Params
    ------
    win : QMainWindow (ou similaire) contenant les widgets/actions
    editable_widget_names : noms d'attributs Ã  activer/dÃ©sactiver s'ils existent
    table_names : attribut(s) pointant vers une QTableView/QTableWidget

    Returns
    -------
    bool : True si admin, False sinon
    """
    is_admin = int(niveau) == 1
    # Flag rÃ©utilisable ailleurs dans l'app
    setattr(win, "is_admin", is_admin)

    # Active/dÃ©sactive les boutons/actions demandÃ©s s'ils existent
    for name in editable_widget_names:
        w = getattr(win, name, None)
        if w is None:
            continue
        try:
            w.setEnabled(is_admin)
        except Exception:
            # TolÃ©rant si ce n'est pas un QWidget/QAction compatible
            pass

    # DÃ©tecte une vue tableau et rÃ¨gle ses triggers d'Ã©dition
    tv = None
    for attr in table_names:
        cand = getattr(win, attr, None)
        if isinstance(cand, QAbstractItemView):
            tv = cand
            break

    if isinstance(tv, QAbstractItemView):
        tv.setEditTriggers(
            QAbstractItemView.AllEditTriggers
            if is_admin
            else QAbstractItemView.NoEditTriggers
        )

    return is_admin


def wire_auto_refresh(win, fetch_fn, interval_ms: int = 30_000) -> None:
    """
    RafraÃ®chit pÃ©riodiquement la vue quand USE_REALTIME == False.
    Appelle `fetch_fn()` toutes `interval_ms` millisecondes.

    Exemple :
        wire_auto_refresh(self, self._refresh_tab, 15000)

    Si USE_REALTIME est True, ne fait rien (tu gÃ¨res via abonnements).
    """
    if USE_REALTIME:
        return
    if not callable(fetch_fn):
        return

    timer = QTimer(win)
    timer.setInterval(max(1000, int(interval_ms)))
    timer.timeout.connect(fetch_fn)
    timer.start()

    # Ã‰vite que le timer soit collectÃ© par le GC
    if not hasattr(win, "_timers"):
        win._timers = []
    win._timers.append(timer)
