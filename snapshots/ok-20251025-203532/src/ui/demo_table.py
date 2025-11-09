




"""





demo_table.py — Petit écran de test pour voir les couleurs (RowColorDelegate)





Exécution:  py -m src.ui.demo_table





"""





from __future__ import annotations

import sys

from PyQt5.QtCore import QRegExp, QSortFilterProxyModel, Qt
from PyQt5.QtGui import QStandardItem, QStandardItemModel
from PyQt5.QtWidgets import (
    QApplication,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QTableView,
    QVBoxLayout,
    QWidget,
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


            "id / description / expéditeur / destinataire ..."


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





        model.setHorizontalHeaderLabels(HEADERS)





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





        try:





            self.ensure_archives_ui()





        except Exception as e:





            import traceback





            print("⚠️ ensure_archives_ui() a échoué:", e)





            traceback.print_exc()





    # --- INJECTION ARCHIVES: menu + toolbar + raccourci global ---





    def _open_archives_dialog(self):





        try:





            from PyQt5.QtWidgets import QDialog, QVBoxLayout

            from src.ui.archives_tab import ArchivesTab





        except Exception as e:





            import traceback





            print("❌ Impossible d’importer ArchivesTab :", e)





            traceback.print_exc()





            return





        dlg = QDialog(self)





        dlg.setWindowTitle("Archives")





        layout = QVBoxLayout(dlg)





        layout.addWidget(ArchivesTab(dlg))





        dlg.resize(1000, 600)





        dlg.exec_()





    def ensure_archives_ui(self):


        """Ajoute Fichier→Archives…, un bouton toolbar, et un raccourci global Ctrl+H (idempotent)."""





        from PyQt5.QtWidgets import QAction, QToolBar





        print("[Archives] ensure_archives_ui() start")





        # 1) Raccourci global (Ctrl+H)





        if not hasattr(self, "_act_archives_global"):





            self._act_archives_global = QAction("Archives…", self)





            self._act_archives_global.setShortcut("Ctrl+H")





            self._act_archives_global.triggered.connect(self._open_archives_dialog)





            self.addAction(self._act_archives_global)





            print("[Archives] Raccourci global Ctrl+H ajouté")





        # 2) Menu Fichier → Archives…





        try:





            mb = self.menuBar() if hasattr(self, "menuBar") else None





            file_menu = None





            if mb:





                for m in mb.children():





                    try:





                        if hasattr(m, "title") and (


                            "Fichier" in m.title() or "File" in m.title()


                        ):





                            file_menu = m





                            break





                    except Exception:





                        pass





                if file_menu is None:





                    file_menu = mb.addMenu("Fichier")





                    print("[Archives] Menu 'Fichier' créé")





                already = False





                for act in getattr(file_menu, "actions", lambda: [])():





                    try:





                        if act.text().replace("&", "").strip().lower() in (


                            "archives…",


                            "archives...",


                            "archives",


                        ):





                            already = True





                            break





                    except Exception:





                        pass





                if not already:





                    act = QAction("Archives…", self)





                    act.setStatusTip("Ouvrir la consultation des archives")





                    act.setShortcut("Ctrl+H")





                    act.triggered.connect(self._open_archives_dialog)





                    file_menu.addAction(act)





                    print("[Archives] Item menu 'Fichier → Archives…' ajouté")





            else:





                print("[Archives] Pas de menuBar détectée")





        except Exception as e:





            import traceback





            print("⚠️ Ajout menu échoué:", e)





            traceback.print_exc()





        # 3) Bouton toolbar “Archives”





        try:





            tb = None





            for child in self.findChildren(QToolBar):





                tb = child





                break





            if tb is None:





                tb = QToolBar("Outils", self)





                self.addToolBar(tb)





                print("[Archives] Toolbar créée")





            exists = any(


                getattr(a, "text", lambda: "")() in ("Archives", "Archives…")


                for a in tb.actions()


            )





            if not exists:





                btn = QAction("Archives", self)





                btn.triggered.connect(self._open_archives_dialog)





                tb.addAction(btn)





                print("[Archives] Bouton toolbar 'Archives' ajouté")





        except Exception as e:





            import traceback





            print("⚠️ Ajout toolbar échoué:", e)





            traceback.print_exc()





        print("[Archives] ensure_archives_ui() done")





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


