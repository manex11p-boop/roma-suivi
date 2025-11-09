#!/usr/bin/env python3
"""
Script de test pour vérifier les dialogues centralisés.
"""
import sys

from PyQt5.QtWidgets import QApplication

from ui.dialogs import DialogHelper, show_error, show_warning


def test_dialogs():
    """Test des dialogues avec helper."""
    app = QApplication(sys.argv)

    # Test avec helper
    print("Test 1: DialogHelper avec parent")
    helper = DialogHelper(None)
    helper.show_success("Test de succès: Les helpers fonctionnent correctement!")

    print("Test 2: Fonction de commodité show_warning")
    show_warning(
        None, "Ceci est un test d'avertissement avec les nouvelles fonctions centralisées."
    )

    print("Test 3: Dialogue d'erreur avec debug info et bouton logs")
    debug_info = {
        "Version": "1.0.0",
        "Timestamp": "2024-11-04 10:35:00",
        "Module": "ui.dialogs",
        "Fonction": "test_dialogs",
    }
    show_error(
        None,
        "Erreur de test",
        "Ceci est un test du dialogue d'erreur.\n\nLe bouton 'Voir les logs' devrait ouvrir le fichier logs/app.log dans votre système.",
        debug_info,
    )

    app.quit()


if __name__ == "__main__":
    test_dialogs()
