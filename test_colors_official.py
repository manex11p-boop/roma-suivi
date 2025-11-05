#!/usr/bin/env python3

"""Visual test to verify status colors in the main application."""


import os

import sys

from PyQt5.QtWidgets import QApplication


# Add the project root to sys.path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


from main_app import MainWindow, FirebaseManager

from status_service import STATUT_EN_ATTENTE, STATUT_ACTION, STATUT_CONFORME


def test_color_mapping():

    print("🎨 Test StatusService - Color Mapping")

    print("=" * 60)

    # Create minimal app context

    app = (
        QApplication(sys.argv)
        if not QApplication.instance()
        else QApplication.instance()
    )

    # Create main window

    fb = FirebaseManager()

    window = MainWindow(fb, level=1, username="admin")

    # Test color mapping

    colors = {
        STATUT_EN_ATTENTE: window._get_status_colors(STATUT_EN_ATTENTE),
        STATUT_ACTION: window._get_status_colors(STATUT_ACTION),
        STATUT_CONFORME: window._get_status_colors(STATUT_CONFORME),
    }

    print("Status Colors (bg, fg):")

    for status, (bg, fg) in colors.items():

        emoji = (
            "🟠"
            if status == STATUT_EN_ATTENTE
            else "🔴" if status == STATUT_ACTION else "🟢"
        )

        print(f"  {emoji} {status}: bg={bg}, fg={fg}")

    # Verify official colors

    expected = {
        STATUT_EN_ATTENTE: ("#F59E42", "#1F2937"),  # orange
        STATUT_ACTION: ("#DC2626", "#FFFFFF"),  # red
        STATUT_CONFORME: ("#22C55E", "#FFFFFF"),  # green
    }

    for status, (exp_bg, exp_fg) in expected.items():

        actual_bg, actual_fg = colors[status]

        assert (
            actual_bg == exp_bg
        ), f"Status {status}: expected bg {exp_bg}, got {actual_bg}"

        assert (
            actual_fg == exp_fg
        ), f"Status {status}: expected fg {exp_fg}, got {actual_fg}"

    print("\n✅ Couleurs officielles appliquées correctement!")

    print("Les couleurs Qt correspondent aux spécifications:")

    print("  🟠 Orange (#F59E42) pour 'En attente'")

    print("  🔴 Rouge (#DC2626) pour 'Action requise'")

    print("  🟢 Vert (#22C55E) pour 'Conforme'")

    # Don't show window, just test

    return True


if __name__ == "__main__":

    test_color_mapping()
