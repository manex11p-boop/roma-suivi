#!/usr/bin/env python3
"""
Correction directe de la ligne 475 problématique
"""


def fix_line_475():
    """Corrige spécifiquement la ligne 475"""
    try:
        # Lecture du fichier ligne par ligne
        with open("main_app.py", encoding="utf-8") as f:
            lines = f.readlines()

        print(f"🔧 Correction de la ligne 475 sur {len(lines)} lignes totales...")

        # Correction de la ligne 475 (index 474)
        if len(lines) > 474:
            original_line = lines[474]
            print(f"📝 Ligne originale: {original_line.strip()}")

            # Remplace la ligne problématique
            lines[474] = '    """Met un bouton œil *dans* le QLineEdit, à droite."""\n'

            print(f"✅ Nouvelle ligne: {lines[474].strip()}")
        else:
            print(f"⚠️ Le fichier n'a que {len(lines)} lignes, ligne 475 introuvable")

        # Recherche et correction de toute autre ligne similaire
        for i, line in enumerate(lines):
            if '"Met un bouton' in line and "il *dans*" in line:
                print(f"🔧 Correction ligne {i+1}: {line.strip()}")
                lines[i] = '    """Met un bouton œil *dans* le QLineEdit, à droite."""\n'

        # Sauvegarde
        with open("main_app.py", "w", encoding="utf-8", newline="\n") as f:
            f.writelines(lines)

        print("✅ Correction de la ligne 475 terminée")

        return True

    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False


if __name__ == "__main__":
    fix_line_475()
