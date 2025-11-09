




"""





RowColorDelegate — Coloration des lignes selon statut et date_prevue











Règles:





- Rouge   : statut == "Action requise" OU (date_prevue < aujourd'hui ET statut != "Conforme")





- Orange  : statut ∈ {"Nouveau", "En attente"}





- Vert    : statut == "Conforme"











Intégration:





    from src.ui.row_color_delegate import RowColorDelegate





    delegate = RowColorDelegate(tableView)





    tableView.setItemDelegate(delegate)











⚠️ Les en-têtes de colonnes du modèle doivent être "statut" et "date_prevue".





Si tes entêtes sont différents, ajuste STATUS_COL_NAME / DATEPREVUE_COL_NAME.





"""





from __future__ import annotations

from datetime import date, datetime

from PyQt5.QtCore import QModelIndex, Qt
from PyQt5.QtGui import QBrush, QColor
from PyQt5.QtWidgets import QStyledItemDelegate

from src.config import DATE_FORMAT


STATUS_COL_NAME = "statut"





DATEPREVUE_COL_NAME = "date_prevue"








# Couleurs





COLOR_RED = QColor(220, 70, 70)





COLOR_ORANGE = QColor(245, 160, 60)





COLOR_GREEN = QColor(80, 170, 80)








class RowColorDelegate(QStyledItemDelegate):





    def __init__(self, parent=None):





        super().__init__(parent)





    # --- helpers ------------------------------------------------------------





    def _col_index(self, model, name: str) -> int:





        cols = model.columnCount()





        for c in range(cols):





            header = model.headerData(c, Qt.Horizontal)





            if str(header).strip().lower() == name.lower():





                return c





        return -1





    def _is_overdue(self, date_text: str | None, statut: str) -> bool:





        if not date_text or statut == "Conforme":





            return False





        try:





            d = datetime.strptime(date_text, DATE_FORMAT).date()





            return d < date.today()





        except Exception:





            return False





    # --- peinture -----------------------------------------------------------





    def paint(self, painter, option, index: QModelIndex):





        model = index.model()





        row = index.row()





        c_statut = self._col_index(model, STATUS_COL_NAME)





        c_datepv = self._col_index(model, DATEPREVUE_COL_NAME)





        statut = str(model.index(row, c_statut).data()) if c_statut >= 0 else ""





        datepv = str(model.index(row, c_datepv).data()) if c_datepv >= 0 else None





        bg = None





        if statut == "Conforme":





            bg = COLOR_GREEN





        elif statut == "Action requise" or self._is_overdue(datepv, statut):





            bg = COLOR_RED





        elif statut in ("Nouveau", "En attente"):





            bg = COLOR_ORANGE





        if bg is not None:





            painter.save()





            painter.fillRect(option.rect, QBrush(bg))





            painter.restore()





        # peinture standard





        super().paint(painter, option, index)


