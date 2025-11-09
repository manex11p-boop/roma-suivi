




#!/usr/bin/env python3





"""Test simple du voyant de connexion Supabase"""





import sys
from pathlib import Path


sys.path.insert(0, str(Path(__file__).parent.parent))








from PyQt5.QtCore import QTimer
from PyQt5.QtWidgets import QApplication, QLabel, QMainWindow, QVBoxLayout, QWidget

from src.tools.supabase_health import check_supabase_health
from src.ui.conn_indicator import ConnIndicator


class TestWindow(QMainWindow):





    def __init__(self):





        super().__init__()





        self.setWindowTitle("Test Voyant Connexion Supabase")





        self.setGeometry(100, 100, 600, 200)





        central = QWidget()





        layout = QVBoxLayout(central)





        title = QLabel("Test du voyant de connexion Supabase")





        title.setStyleSheet("font-size: 16px; font-weight: bold;")





        layout.addWidget(title)





        info = QLabel(


            "Le voyant devrait apparaà®tre dans la barre de statut en bas à  droite.\n"


            "Il se rafraà®chit toutes les 20 secondes."


        )





        layout.addWidget(info)





        self.setCentralWidget(central)





        # Voyant dans la barre de statut





        sb = self.statusBar()





        self._conn_widget = ConnIndicator(self)





        sb.addPermanentWidget(self._conn_widget, 0)





        def _update():





            res = check_supabase_health()





            tip = res.error or f"Dernier check: OK ({res.latency_ms or '-'}ms)"





            self._conn_widget.set_status(res.status, res.latency_ms, tooltip=tip)





            print(f"[{res.status}] latency={res.latency_ms}ms, error={res.error}")





        _update()  # check initial





        self._timer = QTimer(self)





        self._timer.setInterval(20000)





        self._timer.timeout.connect(_update)





        self._timer.start()








if __name__ == "__main__":





    app = QApplication(sys.argv)





    win = TestWindow()





    win.show()





    sys.exit(app.exec_())


