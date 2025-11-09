#!/usr/bin/env python3
"""
Correction finale de la ligne 487
"""


def fix_line_487():
    """Corrige spécifiquement la ligne 487 avec l'emoji"""
    try:
        # Lecture du fichier ligne par ligne
        with open("main_app.py", encoding="utf-8") as f:
            lines = f.readlines()

        print("🔧 Correction de la ligne 487...")

        # Trouvons et corrigeons toute ligne avec setText et emoji
        for i, line in enumerate(lines):
            if "btn.setText(" in line and ("👁" in line or "Y'" in line):
                print(f"📝 Ligne trouvée {i+1}: {line.strip()}")
                lines[i] = '    btn.setText("👁")\n'
                print(f"✅ Corrigée: {lines[i].strip()}")

        # Sauvegarde
        with open("main_app.py", "w", encoding="utf-8", newline="\n") as f:
            f.writelines(lines)

        print("✅ Correction terminée")

        return True

    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False


if __name__ == "__main__":
    fix_line_487()
