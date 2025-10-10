# -*- coding: utf-8 -*-
"""
demo_table.py — Petit écran de test pour voir les couleurs (RowColorDelegate)
Exécution:  py -m src.ui.demo_table
"""
from __future__ import annotations

import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QTableView
from PyQt5.QtGui import QStandardItemModel, QStandardItem

from PyQt5.QtCore import Qt, QSortFilterProxyModel, QRegExp
from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLineEdit,
    QLabel,
    QComboBox,
)

# ↓↓↓ Garde UNIQUEMENT ce bloc pour DataStore ↓↓↓
try:
    from src.data.datastore_sqlite import DataStore
except Exception:
    from datastore_sqlite import DataStore  # fallback vers le fichier à la racine
# ↑↑↑

from src.ui.row_color_delegate import RowColorDelegate

HEADERS = [
    "id",
    "description",
    "expediteur",
    "destinataire",
    "statut",
    "date_prevue",
    "date_envoi",
]


class DemoWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ROMA — Démo couleurs")
        self.resize(1100, 600)

        # --- conteneur central + barre filtres ---
        central = QWidget(self)
        self.setCentralWidget(central)
        vbox = QVBoxLayout(central)

        bar = QHBoxLayout()
        bar.addWidget(QLabel("Recherche:"))
        self.search = QLineEdit()
        self.search.setPlaceholderText(
            "Référence / description / expéditeur / destinataire ..."
        )
        bar.addWidget(self.search, 1)

        bar.addWidget(QLabel("Statut:"))
        self.cb_status = QComboBox()
        self.cb_status.addItems(
            ["(Tous)", "Nouveau", "En attente", "Action requise", "Conforme"]
        )
        bar.addWidget(self.cb_status)

        vbox.addLayout(bar)

        # --- table ---
        self.table = QTableView(self)
        vbox.addWidget(self.table, 1)

        # Charger données
        ds = DataStore()
        rows = ds.get_envois(limit=200)  # on garde sans order_by pour l’instant

        model = QStandardItemModel(0, len(HEADERS), self)
        display_headers = [
            "Référence" if h == "id" else h.capitalize() for h in HEADERS
        ]
        model.setHorizontalHeaderLabels(display_headers)
        for r in rows:
            model.appendRow(
                [
                    QStandardItem("" if r.get(h) is None else str(r.get(h)))
                    for h in HEADERS
                ]
            )

        # --- proxy filtre + tri ---
        self.proxy = QSortFilterProxyModel(self)
        self.proxy.setSourceModel(model)
        self.proxy.setFilterKeyColumn(-1)  # filtre sur toutes colonnes
        self.proxy.setFilterCaseSensitivity(Qt.CaseInsensitive)

        self.table.setModel(self.proxy)
        self.table.setItemDelegate(RowColorDelegate(self.table))
        self.table.setSortingEnabled(True)  # tri par clic
        self.table.sortByColumn(5, Qt.AscendingOrder)  # 5 = "date_prevue"
        self.table.resizeColumnsToContents()
        self.table.setAlternatingRowColors(True)

        # branchements filtres
        self.search.textChanged.connect(self._apply_filters)
        self.cb_status.currentIndexChanged.connect(self._apply_filters)

    def _apply_filters(self):
        # filtre texte basique
        text = self.search.text()
        self.proxy.setFilterRegExp(QRegExp(text, Qt.CaseInsensitive))

        # filtre statut exact (en plus du texte)
        wanted = self.cb_status.currentText()
        if wanted == "(Tous)":
            # utiliser le comportement normal (texte uniquement)
            def accepts(row, parent):
                return QSortFilterProxyModel.filterAcceptsRow(self.proxy, row, parent)

        else:

            def accepts(row, parent):
                if not QSortFilterProxyModel.filterAcceptsRow(self.proxy, row, parent):
                    return False
                src = self.proxy.sourceModel()
                col = HEADERS.index("statut")
                val = (src.index(row, col).data() or "").strip().lower()
                return val == wanted.lower()

        # injecte notre fonction et invalide
        self.proxy.filterAcceptsRow = accepts
        self.proxy.invalidateFilter()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = DemoWindow()
    w.show()
    sys.exit(app.exec_())
