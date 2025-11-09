




# src/ui/archives_viewer.py





import sqlite3

from PyQt5.QtCore import QDate
from PyQt5.QtWidgets import (
    QDateEdit,
    QDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from src.config import ARCHIVE_DB_PATH
from src.db.archives_sqlite import ensure_archive_db


COLUMNS = [


    "id",


    "reference",


    "expediteur",


    "destinataire",


    "statut",


    "etat_reception",


    "date_reception",


    "date_archivage",


    "poids_kg",


    "transporteur",


    "mode",


    "cout_transport",


    "synced",


]








class ArchivesViewer(QDialog):





    def __init__(self, parent=None):





        super().__init__(parent)





        self.setWindowTitle("Archives")





        self.resize(1000, 600)





        self._build_ui()





        self.refresh()





    def _build_ui(self):





        top = QHBoxLayout()





        self.q = QLineEdit()





        self.q.setPlaceholderText(


            "Recherche (rà©fà©rence/expà©diteur/destinataire/transporteur)"


        )





        self.from_d = QDateEdit()





        self.from_d.setCalendarPopup(True)





        self.from_d.setDate(QDate.currentDate().addMonths(-1))





        self.to_d = QDateEdit()





        self.to_d.setCalendarPopup(True)





        self.to_d.setDate(QDate.currentDate())





        btn = QPushButton("Rechercher")





        btn.clicked.connect(self.refresh)





        for w in (self.q, self.from_d, self.to_d, btn):





            top.addWidget(w)





        self.table = QTableWidget(0, len(COLUMNS))





        self.table.setHorizontalHeaderLabels(COLUMNS)





        info = QLabel("")





        self._info = info





        lay = QVBoxLayout(self)





        lay.addLayout(top)





        lay.addWidget(self.table)





        lay.addWidget(info)





    def refresh(self):





        ensure_archive_db()





        like = f"%{self.q.text().strip()}%"





        df = self.from_d.date().toString("yyyy-MM-dd")





        dt = self.to_d.date().toString("yyyy-MM-dd")





        sql = f"""





        SELECT {",".join(COLUMNS)}





        FROM archives





        WHERE (reference LIKE ? OR expediteur LIKE ? OR destinataire LIKE ? OR transporteur LIKE ?)





          AND date( COALESCE(date_archivage, date_reception) ) BETWEEN date(?) AND date(?)





        ORDER BY date_archivage DESC, id DESC





        """





        with sqlite3.connect(ARCHIVE_DB_PATH) as c:





            rows = c.execute(sql, (like, like, like, like, df, dt)).fetchall()





        self.table.setRowCount(len(rows))





        for r, row in enumerate(rows):





            for c, _ in enumerate(COLUMNS):





                self.table.setItem(


                    r, c, QTableWidgetItem("" if row[c] is None else str(row[c]))


                )





        self._info.setText(f"{len(rows)} ligne(s)")


