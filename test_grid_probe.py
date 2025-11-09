#!/usr/bin/env python3
"""Test pour capturer grid_value REF-PROBE depuis main_app.py."""

import os
import sys


sys.path.insert(0, os.path.abspath("."))

import logging

from PyQt5.QtWidgets import QApplication

from main_app import MainWindow


# Configure le logging DEBUG
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.FileHandler("grid_test.log", "w", encoding="utf-8")],
)


def test_grid_ref_probe():
    """Test pour capturer les logs REF-PROBE de grid_value."""
    print("🔍 Test grid_value REF-PROBE")

    try:
        # Créer l'application Qt (nécessaire pour MainWindow)
        app = QApplication.instance()
        if app is None:
            app = QApplication([])

        # Créer MainWindow
        window = MainWindow()

        # Déclencher le peuplement de la table pour capturer grid_value
        print("📋 Déclenchement du peuplement de la table...")
        window._populate_table()  # Cette méthode devrait déclencher REF-PROBE grid_value

        print("✅ Peuplement terminé - vérifiez grid_test.log pour REF-PROBE grid_value")

    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    test_grid_ref_probe()
