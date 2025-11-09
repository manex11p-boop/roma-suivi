




from __future__ import annotations


"""Fenêtre principale PyQt5 pour ROMA Suivi."""








import uuid
from datetime import datetime
from pathlib import Path

from color_delegate import RowColorDelegate
from PyQt5 import QtGui
from PyQt5.QtCore import QAbstractTableModel, QModelIndex, QSortFilterProxyModel, Qt
from PyQt5.QtWidgets import (
    QAction,
    QFileDialog,
    QHeaderView,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QStatusBar,
    QTableView,
    QToolBar,
    QVBoxLayout,
    QWidget,
)

from ..config import RomaConfig, Settings
from ..datastore.base import DataStoreBase
from ..models.shipment import Shipment, badge_urgent, determiner_couleur
from ..models.user import User
from ..sync.manager import Mutation, SyncManager
from .dialogs.shipment_form import ShipmentDialog


class ShipmentsTableModel(QAbstractTableModel):


    """Table Qt affichant les envois."""





    headers = [


        "ID",


        "Description",


        "Statut",


        "Date prà©vue",


        "Transporteur",


        "Qtà© prà©vue",


        "Qtà© reà§ue",


        "URGENT",


    ]





    def __init__(self, config: RomaConfig, parent=None):





        super().__init__(parent)





        self._data: list[Shipment] = []





        self.config = config





    def rowCount(self, parent: QModelIndex = QModelIndex()) -> int:  # pragma: no cover





        return len(self._data)





    def columnCount(


        self, parent: QModelIndex = QModelIndex()


    ) -> int:  # pragma: no cover





        return len(self.headers)





    def data(


        self, index: QModelIndex, role: int = Qt.DisplayRole


    ):  # pragma: no cover - Qt





        if not index.isValid():





            return None





        shipment = self._data[index.row()]





        if role == Qt.DisplayRole:





            column = index.column()





            if column == 0:





                return shipment.id





            if column == 1:





                return shipment.description





            if column == 2:





                return shipment.statut





            if column == 3:





                return shipment.date_prevue.isoformat() if shipment.date_prevue else ""





            if column == 4:





                return shipment.transporteur





            if column == 5:





                return shipment.quantite_prevue





            if column == 6:





                return shipment.quantite_recue





            if column == 7:





                return "URGENT" if badge_urgent(shipment, self.config) else ""





        if role == Qt.BackgroundRole:





            hex_color = determiner_couleur(shipment, self.config)





            return QtGui.QBrush(QtGui.QColor(hex_color))  # type: ignore[name-defined]





        if role == Qt.UserRole:





            return shipment





        return None





    def headerData(


        self, section: int, orientation: Qt.Orientation, role: int = Qt.DisplayRole


    ):  # pragma: no cover





        if role == Qt.DisplayRole and orientation == Qt.Horizontal:





            return self.headers[section]





        return super().headerData(section, orientation, role)





    def set_shipments(self, shipments: list[Shipment]) -> None:





        self.beginResetModel()





        self._data = shipments





        self.endResetModel()





    def shipment_at(self, index: QModelIndex) -> Shipment | None:





        if not index.isValid():





            return None





        return self._data[index.row()]








class MainWindow(QMainWindow):  # pragma: no cover - nà©cessite Qt


    """Fenêtre principale."""





    def __init__(


        self,


        settings: Settings,


        datastore: DataStoreBase,


        local_store: DataStoreBase,


        sync_manager: SyncManager,


        user: User | None = None,


        parent=None,


    ) -> None:





        super().__init__(parent)





        self.settings = settings





        self.datastore = datastore





        self.local_store = local_store





        self.sync_manager = sync_manager





        self.current_user = user





        self.setWindowTitle("ROMA Suivi")





        self.resize(1200, 720)





        self.table_model = ShipmentsTableModel(settings.config, self)





        self.proxy_model = QSortFilterProxyModel(self)





        self.proxy_model.setSourceModel(self.table_model)





        self.proxy_model.setFilterCaseSensitivity(Qt.CaseInsensitive)





        self.table = QTableView(self)





        self.table.setModel(self.proxy_model)





        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)





        self.table.setItemDelegate(RowColorDelegate(settings.config, self.table))





        self.search_input = QLineEdit(self)





        self.search_input.setPlaceholderText(


            "Recherche rapide (description, expà©diteur, transporteur...) "


        )





        self.search_input.textChanged.connect(self.apply_search)





        central = QWidget(self)





        layout = QVBoxLayout(central)





        layout.addWidget(self.search_input)





        layout.addWidget(self.table)





        self.setCentralWidget(central)





        self.status_bar = QStatusBar(self)





        self.setStatusBar(self.status_bar)





        self._build_toolbar()





        self.refresh()





    # --- UI helpers -----------------------------------------------------





    def _build_toolbar(self) -> None:





        toolbar = QToolBar("Actions", self)





        toolbar.setMovable(False)





        self.addToolBar(toolbar)





        add_action = QAction("Nouvel envoi", self)





        add_action.triggered.connect(self.create_shipment)





        toolbar.addAction(add_action)





        edit_action = QAction("Modifier", self)





        edit_action.triggered.connect(self.edit_shipment)





        toolbar.addAction(edit_action)





        delete_action = QAction("Supprimer", self)





        delete_action.triggered.connect(self.delete_shipment)





        toolbar.addAction(delete_action)





        export_action = QAction("Exporter Excel", self)





        export_action.triggered.connect(self.export_excel)





        toolbar.addAction(export_action)





    # --- Actions --------------------------------------------------------





    def apply_search(self, text: str) -> None:





        self.proxy_model.setFilterFixedString(text)





    def refresh(self) -> None:





        shipments = self.local_store.list_shipments()





        self.table_model.set_shipments(shipments)





        self.status_bar.showMessage(f"{len(shipments)} envois affichà©s")





    def _selected_shipment(self) -> Shipment | None:





        index = self.table.currentIndex()





        if not index.isValid():





            return None





        source_index = self.proxy_model.mapToSource(index)





        return self.table_model.shipment_at(source_index)





    def create_shipment(self) -> None:





        dialog = ShipmentDialog(self)





        if dialog.exec_() == dialog.Accepted:





            data = dialog.result_data





            shipment = Shipment.from_dict(


                {


                    **data,


                    "id": str(uuid.uuid4()),


                    "created_at": datetime.utcnow().isoformat(),


                    "updated_at": datetime.utcnow().isoformat(),


                }


            )





            self.local_store.upsert_shipment(shipment)





            self.sync_manager.queue_mutation(


                Mutation("upsert", shipment.to_dict(), datetime.utcnow())


            )





            self.refresh()





    def edit_shipment(self) -> None:





        shipment = self._selected_shipment()





        if not shipment:





            QMessageBox.information(self, "Modifier", "Sà©lectionnez un envoi")





            return





        dialog = ShipmentDialog(self, shipment)





        if dialog.exec_() == dialog.Accepted:





            data = dialog.result_data





            updated = Shipment.from_dict(


                {


                    **shipment.to_dict(),


                    **data,


                    "updated_at": datetime.utcnow().isoformat(),


                }


            )





            self.local_store.upsert_shipment(updated)





            self.sync_manager.queue_mutation(


                Mutation("upsert", updated.to_dict(), datetime.utcnow())


            )





            self.refresh()





    def delete_shipment(self) -> None:





        shipment = self._selected_shipment()





        if not shipment:





            return





        if (


            QMessageBox.question(self, "Supprimer", "Confirmer la suppression ?")


            != QMessageBox.Yes


        ):





            return





        self.local_store.delete_shipment(shipment.id)





        self.sync_manager.queue_mutation(


            Mutation("delete", {"id": shipment.id}, datetime.utcnow())


        )





        self.refresh()





    def export_excel(self) -> None:





        path, _ = QFileDialog.getSaveFileName(


            self, "Exporter", "exports/envois.xlsx", "Excel (*.xlsx)"


        )





        if not path:





            return





        Path(path).parent.mkdir(parents=True, exist_ok=True)





        try:





            from openpyxl import Workbook





        except ImportError:





            QMessageBox.warning(


                self, "Export", "openpyxl est requis pour l'export Excel"


            )





            return





        wb = Workbook()





        ws = wb.active





        ws.append(self.table_model.headers)





        for shipment in self.local_store.list_shipments():





            ws.append(


                [


                    shipment.id,


                    shipment.description,


                    shipment.statut,


                    shipment.date_prevue.isoformat() if shipment.date_prevue else "",


                    shipment.transporteur,


                    shipment.quantite_prevue,


                    shipment.quantite_recue,


                    "URGENT" if badge_urgent(shipment, self.settings.config) else "",


                ]


            )





        wb.save(path)





        self.status_bar.showMessage(f"Exportà©: {path}")


