#!/usr/bin/env python3
"""
Script de remplacement des dialogues QMessageBox par les helpers centralisés.
"""
import re
from pathlib import Path


def replace_qmessagebox_patterns(file_path):
    """Remplace les patterns QMessageBox par les helpers centralisés."""

    with open(file_path, encoding="utf-8") as f:
        content = f.read()

    original_content = content

    # Pattern 1: QMessageBox.information simple pour succès
    content = re.sub(
        r'QMessageBox\.information\(self,\s*"[^"]*",\s*([^)]+)\)',
        r"self.dialog_helper.show_success(\1)",
        content,
    )

    # Pattern 2: QMessageBox.warning simple
    content = re.sub(
        r'QMessageBox\.warning\(\s*self,\s*"[^"]*",\s*"([^"]+)"\s*\)',
        r'self.dialog_helper.show_warning("\1")',
        content,
    )

    # Pattern 3: QMessageBox.critical simple
    content = re.sub(
        r'QMessageBox\.critical\(self,\s*"[^"]*",\s*"([^"]+)"\s*\)',
        r'self.dialog_helper.show_error("Erreur", "\1")',
        content,
    )

    # Pattern 4: QMessageBox.critical avec variable
    content = re.sub(
        r'QMessageBox\.critical\(self,\s*"([^"]*)",\s*([^)]+)\)',
        r'self.dialog_helper.show_error("\1", str(\2))',
        content,
    )

    # Pattern 5: QMessageBox multilignes - warning
    pattern_warning_multiline = re.compile(
        r'QMessageBox\.warning\(\s*\n\s*self,\s*\n\s*"[^"]*",\s*\n\s*"([^"]+)",?\s*\n\s*\)',
        re.MULTILINE,
    )
    content = pattern_warning_multiline.sub(r'self.dialog_helper.show_warning("\1")', content)

    # Pattern 6: QMessageBox multilignes - critical
    pattern_critical_multiline = re.compile(
        r'QMessageBox\.critical\(\s*\n\s*self,\s*\n\s*"([^"]*)",\s*\n\s*"([^"]+)",?\s*\n\s*\)',
        re.MULTILINE,
    )
    content = pattern_critical_multiline.sub(r'self.dialog_helper.show_error("\1", "\2")', content)

    # Pattern 7: QMessageBox multilignes - information
    pattern_info_multiline = re.compile(
        r'QMessageBox\.information\(\s*\n\s*self,\s*\n\s*"[^"]*",\s*\n\s*([^),]+),?\s*\n\s*\)',
        re.MULTILINE,
    )
    content = pattern_info_multiline.sub(r"self.dialog_helper.show_success(\1)", content)

    # Pattern 8: QMessageBox multilignes plus complexes avec plusieurs espaces
    pattern_complex_multiline = re.compile(
        r'QMessageBox\.(warning|critical|information)\(\s*\n\s*self,\s*\n\s*"([^"]*)",\s*\n\s*([^,\n]+),?\s*\n\s*\)',
        re.MULTILINE,
    )

    def replace_complex(match):
        msg_type = match.group(1)
        title = match.group(2)
        content_str = match.group(3).strip()

        if msg_type == "warning":
            return f"self.dialog_helper.show_warning({content_str})"
        elif msg_type == "information":
            return f"self.dialog_helper.show_success({content_str})"
        else:  # critical
            return f'self.dialog_helper.show_error("{title}", {content_str})'

    content = pattern_complex_multiline.sub(replace_complex, content)

    if content != original_content:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Remplacements effectués dans {file_path}")
        return True
    else:
        print(f"Aucun remplacement dans {file_path}")
        return False


if __name__ == "__main__":
    file_path = Path("main_app.py")
    replace_qmessagebox_patterns(file_path)
