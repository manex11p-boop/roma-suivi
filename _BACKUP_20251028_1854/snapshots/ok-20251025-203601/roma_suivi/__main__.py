# -*- coding: utf-8 -*-

from __future__ import annotations

import sys

from PyQt5.QtWidgets import QApplication

from .roma_suivimain_window import MainWindow  # ce fichier est bien dans roma_suivi/


def main():

    app = QApplication(sys.argv)

    win = MainWindow()

    win.show()

    sys.exit(app.exec_())


if __name__ == "__main__":

    main()
