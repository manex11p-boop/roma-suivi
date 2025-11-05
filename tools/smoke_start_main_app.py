from PyQt5.QtWidgets import QApplication

import sys

import os

import importlib.util


# Load main_app.py by path to avoid import path issues

sys.path.insert(0, os.path.abspath("."))

spec = importlib.util.spec_from_file_location(
    "main_app", os.path.abspath("main_app.py")
)

main_app = importlib.util.module_from_spec(spec)

spec.loader.exec_module(main_app)


app = QApplication(sys.argv)

win = main_app.MainWindow(fb=main_app.FirebaseManager(), level=1, username="admin")

print("SMOKE OK")
