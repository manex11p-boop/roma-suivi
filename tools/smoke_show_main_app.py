import sys

import os

import importlib.util

from PyQt5.QtWidgets import QApplication

from PyQt5.QtCore import QTimer


# Load main_app.py by path to avoid import path issues

sys.path.insert(0, os.path.abspath("."))

spec = importlib.util.spec_from_file_location(
    "main_app", os.path.abspath("main_app.py")
)

main_app = importlib.util.module_from_spec(spec)

spec.loader.exec_module(main_app)


app = QApplication(sys.argv)

win = main_app.MainWindow()

win.show()


# Close after 2 seconds so CI or non-interactive sessions don't hang

QTimer.singleShot(2000, app.quit)


print("SHOW-SMOKE: showing window for ~2s then exiting...")

app.exec_()

print("SHOW-SMOKE: done")
