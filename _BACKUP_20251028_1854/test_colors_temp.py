# Test des couleurs pour les différents statuts

import sys


sys.path.append(".")


try:

    from main_app import MainWindow

    from PyQt5.QtWidgets import QApplication

    # Créer une instance mock pour tester les couleurs

    app = QApplication([])

    from unittest.mock import MagicMock

    mock_fb = MagicMock()

    mock_window = MainWindow(mock_fb, "admin", "test_user")

    # Tester les couleurs pour chaque statut

    statuts_test = ["Conforme", "En attente", "En retard", "Action requise"]

    print("=== Test des couleurs par statut ===")

    for statut in statuts_test:

        colors = mock_window._get_status_colors(statut)

        print(f"{statut}: {colors}")

    app.quit()

    print("\n✅ Test des couleurs réussi!")


except Exception as e:

    print(f"❌ Erreur: {e}")

    import traceback

    traceback.print_exc()
