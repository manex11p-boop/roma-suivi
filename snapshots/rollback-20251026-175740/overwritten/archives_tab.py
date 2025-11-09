




import csv

from PyQt5.QtCore import QDate
from PyQt5.QtWidgets import (
    QComboBox,
    QDateEdit,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from src.store.archives_store import list_archives


class ArchivesTab(QWidget):





    def __init__(self, parent=None):





        super().__init__(parent)





        self._build_ui()





        self.refresh()





    def _build_ui(self):





        self.search = QLineEdit()





        self.search.setPlaceholderText(


            "Rechercher (rà©fà©rence, expà©diteur, destinataire, transporteur)"


        )





        self.status = QComboBox()





        self.status.addItems(["Tous", "Synchro (synced=1)", "Non synchro (synced=0)"])





        self.from_date = QDateEdit()





        self.from_date.setCalendarPopup(True)





        self.from_date.setDate(QDate.currentDate().addMonths(-1))





        self.to_date = QDateEdit()





        self.to_date.setCalendarPopup(True)





        self.to_date.setDate(QDate.currentDate())





        self.btn_refresh = QPushButton("Actualiser")





        self.btn_export = QPushButton("Exporter CSV")





        top = QHBoxLayout()





        for w in [


            self.search,


            self.status,


            self.from_date,


            self.to_date,


            self.btn_refresh,


            self.btn_export,


        ]:





            top.addWidget(w)





        self.table = QTableWidget(0, 8)





        self.table.setHorizontalHeaderLabels(


            [


                "id",


                "reference",


                "expediteur",


                "destinataire",


                "statut",


                "date_reception",


                "date_archivage",


                "synced",


            ]


        )





        self.lbl_info = QLabel("")





        layout = QVBoxLayout(self)





        layout.addLayout(top)





        layout.addWidget(self.table)





        layout.addWidget(self.lbl_info)





        self.btn_refresh.clicked.connect(self.refresh)





        self.btn_export.clicked.connect(self.export_csv)





    def _filters(self):





        q = self.search.text().strip()





        idx = self.status.currentIndex()





        status = None if idx == 0 else (1 if idx == 1 else 0)





        df = self.from_date.date().toString("yyyy-MM-dd")





        dt = self.to_date.date().toString("yyyy-MM-dd")





        return q, status, df, dt





    def refresh(self):





        q, status, df, dt = self._filters()





        rows, total = list_archives(


            q=q, status=status, date_from=df, date_to=dt, limit=1000


        )





        self.table.setRowCount(len(rows))





        cols = [


            "id",


            "reference",


            "expediteur",


            "destinataire",


            "statut",


            "date_reception",


            "date_archivage",


            "synced",


        ]





        for r, row in enumerate(rows):





            for c, key in enumerate(cols):





                val = "" if row.get(key) is None else str(row.get(key))





                self.table.setItem(r, c, QTableWidgetItem(val))





        self.lbl_info.setText(f"{len(rows)} affichà©s / {total} au total")





    def export_csv(self):





        path, _ = QFileDialog.getSaveFileName(


            self, "Exporter CSV", "archives.csv", "CSV (*.csv)"


        )





        if not path:





            return





        q, status, df, dt = self._filters()





        rows, _ = list_archives(


            q=q, status=status, date_from=df, date_to=dt, limit=100000


        )





        cols = [


            "id",


            "reference",


            "expediteur",


            "destinataire",


            "statut",


            "date_reception",


            "date_archivage",


            "synced",


        ]





        with open(path, "w", newline="", encoding="utf-8") as f:





            w = csv.writer(f, delimiter=";")





            w.writerow(cols)





            for row in rows:





                w.writerow([row.get(k, "") for k in cols])


