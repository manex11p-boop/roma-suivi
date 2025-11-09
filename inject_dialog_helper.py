#!/usr/bin/env python3
"""
Script pour injecter l'initialisation du DialogHelper dans MainWindow.
"""
import re
from pathlib import Path


def inject_dialog_helper(file_path):
    """Injecte l'initialisation du DialogHelper dans la classe MainWindow."""

    with open(file_path, encoding="utf-8") as f:
        content = f.read()

    # Pattern pour identifier l'emplacement après self.fb = fb dans MainWindow
    pattern = r"(class MainWindow.*?def __init__.*?self\.fb = fb)"

    def replace_func(match):
        found_text = match.group(1)
        # Ajouter l'initialisation du DialogHelper après self.fb = fb
        return (
            found_text
            + "\n        \n        # Initialiser le helper de dialogues centralisé\n        self.dialog_helper = DialogHelper(self)"
        )

    new_content = re.sub(pattern, replace_func, content, flags=re.DOTALL)

    if new_content != content:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(new_content)
        print("DialogHelper injecté avec succès")
        return True
    else:
        print("Aucune modification apportée")
        return False


if __name__ == "__main__":
    file_path = Path("main_app.py")
    inject_dialog_helper(file_path)
