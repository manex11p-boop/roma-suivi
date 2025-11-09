#!/usr/bin/env python3
"""
Correction des erreurs de syntaxe Python dans main_app.py
"""


def fix_python_syntax():
    """Corrige les erreurs de syntaxe Python spécifiques"""
    try:
        # Lecture du fichier
        with open("main_app.py", encoding="utf-8") as f:
            content = f.read()

        fixes_applied = []

        # Fix 1: Correction de l'import reportlab mal formé
        wrong_import = (
            'from reportlab.platypus import SimpleDocTemplate, Table, TableStyle", Spacer'
        )
        correct_import = (
            "from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Spacer"
        )

        if wrong_import in content:
            content = content.replace(wrong_import, correct_import)
            fixes_applied.append("Import reportlab corrigé")

        # Fix 2: Correction des guillemets mal appariés
        import re

        # Recherche des chaînes avec guillemets incorrects
        # Pattern: "texte" au lieu de "texte"
        pattern_quotes = re.compile(r'"([^"]*)"([^,\s\)\]}])')
        matches = pattern_quotes.findall(content)
        if matches:
            # Remplace les guillemets mal fermés
            content = pattern_quotes.sub(r'"\1"\2', content)
            fixes_applied.append(f"Guillemets corrigés ({len(matches)} occurrences)")

        # Fix 3: Correction des apostrophes dans les chaînes
        # Remplace les ' non échappées dans les chaînes "..."
        # Utilisation d'un pattern sécurisé
        content = re.sub(r"\"([^\"]*)'([^\"]*)\"", r'"\1\'\2"', content)

        # Fix 4: Correction des doubles guillemets consécutifs
        content = re.sub(r'""([^"])', r'"\1', content)
        content = re.sub(r'([^"])""', r'\1"', content)

        # Fix 5: Suppression des caractères de contrôle restants
        control_chars = {
            "\x00": "",  # Null
            "\x01": "",  # Start of Heading
            "\x02": "",  # Start of Text
            "\x03": "",  # End of Text
            "\x04": "",  # End of Transmission
            "\x05": "",  # Enquiry
            "\x06": "",  # Acknowledge
            "\x07": "",  # Bell
            "\x08": "",  # Backspace
            "\x0b": "",  # Vertical Tab
            "\x0c": "",  # Form Feed
            "\x0e": "",  # Shift Out
            "\x0f": "",  # Shift In
        }

        for ctrl_char, replacement in control_chars.items():
            if ctrl_char in content:
                content = content.replace(ctrl_char, replacement)
                fixes_applied.append(f"Caractère de contrôle {repr(ctrl_char)} supprimé")

        # Sauvegarde
        with open("main_app.py", "w", encoding="utf-8") as f:
            f.write(content)

        print("🔧 Correction syntaxe Python terminée")

        if fixes_applied:
            print("✅ Corrections appliquées:")
            for fix in fixes_applied:
                print(f"   • {fix}")
        else:
            print("ℹ️ Aucune erreur de syntaxe trouvée")

        return True

    except Exception as e:
        print(f"❌ Erreur lors de la correction syntaxe: {e}")
        return False


if __name__ == "__main__":
    fix_python_syntax()
