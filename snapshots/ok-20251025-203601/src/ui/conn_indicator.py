




# src/ui/conn_indicator.py





from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import QHBoxLayout, QLabel, QWidget


class ConnIndicator(QWidget):





    def __init__(self, parent=None):





        super().__init__(parent)





        self._dot = QLabel()





        self._dot.setFixedSize(12, 12)





        self._dot.setStyleSheet(


            "border-radius:6px;background:#aaa;border:1px solid #777;"


        )





        self._text = QLabel("Supabase: €¦")





        f = QFont()





        f.setPointSize(f.pointSize() - 1)





        self._text.setFont(f)





        lay = QHBoxLayout(self)





        lay.setContentsMargins(6, 0, 6, 0)





        lay.setSpacing(6)





        lay.addWidget(self._dot)





        lay.addWidget(self._text)





        lay.addStretch()





        self.set_status("offline", tooltip="Và©rification€¦")





    def set_status(


        self, status: str, latency_ms=None, tooltip: str = "", pending: int = 0


    ):





        color = {"online": "#22c55e", "degraded": "#f59e0b", "offline": "#ef4444"}.get(


            status, "#aaa"


        )





        self._dot.setStyleSheet(


            f"border-radius:6px;background:{color};border:1px solid #555;"


        )





        label = {


            "online": "Connectà©",


            "degraded": "Instable",


            "offline": "Hors-ligne",


        }.get(status, status)





        if latency_ms is not None:





            label += f" ({latency_ms}ms)"





        if pending > 0:





            label += f" | Sync en attente: {pending}"





        self._text.setText(f"Supabase: {label}")





        if tooltip:





            self.setToolTip(tooltip)





            self._text.setToolTip(tooltip)





            self._dot.setToolTip(tooltip)


