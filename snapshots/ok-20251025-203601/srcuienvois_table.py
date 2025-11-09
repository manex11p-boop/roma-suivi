




from __future__ import annotations

from PyQt5.QtCore import QRegExp, QSortFilterProxyModel, Qt
from PyQt5.QtGui import QStandardItem, QStandardItemModel
from PyQt5.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTableView,
    QVBoxLayout,
    QWidget,
)


# DataStore: d'abord le module “propre” si présent, sinon le fichier à la racine





try:





    from src.data.datastore_sqlite import DataStore





except Exception:





    from datastore_sqlite import DataStore








from src.ui.row_color_delegate import RowColorDelegate


HEADERS: list[str] = [


    "id",


    "description",


    "expediteur",


    "destinataire",


    "statut",


    "date_prevue",


    "date_envoi",


]








class EnvoisTable(QWidget):


    """Widget autonome: recherche + filtre statut + tri + couleurs."""





    def __init__(self, parent=None):





        super().__init__(parent)





        self.ds = DataStore()





        self._build_ui()





        self.reload_data()





    # ---------- UI ----------





    def _build_ui(self):





        vbox = QVBoxLayout(self)





        # barre filtres





        bar = QHBoxLayout()





        bar.addWidget(QLabel("Recherche:"))





        self.search = QLineEdit()





        self.search.setPlaceholderText(


            "id / description / expéditeur / destinataire ..."


        )





        bar.addWidget(self.search, 1)





        bar.addWidget(QLabel("Statut:"))





        self.cb_status = QComboBox()





        self.cb_status.addItems(


            ["(Tous)", "Nouveau", "En attente", "Action requise", "Conforme"]


        )





        bar.addWidget(self.cb_status)





        self.btn_refresh = QPushButton("Rafraîchir")





        bar.addWidget(self.btn_refresh)





        vbox.addLayout(bar)





        # table





        self.table = QTableView(self)





        vbox.addWidget(self.table, 1)





        # modèle (vide pour l’instant)





        self.model = QStandardItemModel(0, len(HEADERS), self)





        self.model.setHorizontalHeaderLabels(HEADERS)





        # proxy filtre + tri





        self.proxy = QSortFilterProxyModel(self)





        self.proxy.setSourceModel(self.model)





        self.proxy.setFilterKeyColumn(-1)





        self.proxy.setFilterCaseSensitivity(Qt.CaseInsensitive)





        self.table.setModel(self.proxy)





        self.table.setItemDelegate(RowColorDelegate(self.table))





        self.table.setSortingEnabled(True)





        self.table.sortByColumn(5, Qt.AscendingOrder)  # date_prevue





        self.table.setAlternatingRowColors(True)





        # signaux





        self.search.textChanged.connect(self._apply_filters)





        self.cb_status.currentIndexChanged.connect(self._apply_filters)





        self.btn_refresh.clicked.connect(self.reload_data)





    # ---------- Data ----------





    def reload_data(self):


        """Recharge les lignes depuis la base et remplit le modèle."""





        rows: list[dict] = self.ds.get_envois(


            limit=500


        )  # tu pourras ajouter order_by plus tard





        self.model.removeRows(0, self.model.rowCount())





        for r in rows:





            items = [


                QStandardItem("" if r.get(h) is None else str(r.get(h)))


                for h in HEADERS


            ]





            self.model.appendRow(items)





        self.table.resizeColumnsToContents()





        self._apply_filters()





    # ---------- Filtres ----------





    def _apply_filters(self):





        text = self.search.text()





        self.proxy.setFilterRegExp(QRegExp(text, Qt.CaseInsensitive))





        wanted = self.cb_status.currentText()





        if wanted == "(Tous)":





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





        self.proxy.filterAcceptsRow = accepts





        self.proxy.invalidateFilter()


