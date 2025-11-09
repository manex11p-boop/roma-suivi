#!/usr/bin/env python3
"""
Correction finale et robuste de toutes les erreurs de syntaxe
"""


def final_syntax_cleanup():
    """Correction finale et complète de toutes les erreurs de syntaxe"""
    try:
        # Lecture du fichier
        with open("main_app.py", encoding="utf-8") as f:
            lines = f.readlines()

        fixes_applied = []

        # Correction ligne par ligne
        for i, line in enumerate(lines):
            original_line = line
            modified = False

            # Cas 1: Ligne se terminant par guillemet + virgule (import multilignes)
            if line.strip().endswith('",') or line.strip().endswith('"'):
                # Si c'est dans un contexte d'import ou de liste
                if any(
                    keyword in line
                    for keyword in ["import", "from", "QAction", "QSpinBox", "QToolButton"]
                ):
                    # Supprime les guillemets en trop
                    line = line.replace('",', ",").replace('"', "")
                    modified = True

            # Cas 2: Lignes d'import malformées spécifiques
            specific_fixes = {
                'QSpinBox, QToolButton",': "QSpinBox, QToolButton",
                'from firebase_admin import credentials", firestore': "from firebase_admin import credentials, firestore",
                'from reportlab.platypus import SimpleDocTemplate, Table, TableStyle", Spacer': "from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Spacer",
            }

            for wrong, correct in specific_fixes.items():
                if wrong in line:
                    line = line.replace(wrong, correct)
                    modified = True

            # Cas 3: Guillemets isolés sur leur propre ligne
            if line.strip() in ['"', '""', '"""', "'"]:
                line = ""
                modified = True

            # Cas 4: Commentaires malformés
            if line.strip().startswith("#'"):
                line = line.replace("#'", "# ")
                modified = True

            if modified:
                lines[i] = line
                fixes_applied.append(f"Ligne {i+1}: {original_line.strip()[:50]}...")

        # Correction post-traitement avec regex
        content = "".join(lines)

        import re

        # Supprime les guillemets orphelins dans les imports/listes
        content = re.sub(r'([,\s]+)"([,\s]*\n)', r"\1\2", content)
        content = re.sub(r'([,\s]+)"([,\s]*\))', r"\1\2", content)

        # Nettoie les doubles virgules
        content = re.sub(r",\s*,", ",", content)

        # Nettoie les virgules en fin de ligne dans les imports
        content = re.sub(r",\s*\n\s*\)", r"\n)", content)

        # Écriture du fichier final
        with open("main_app.py", "w", encoding="utf-8", newline="\n") as f:
            f.write(content)

        print("🎯 Correction finale terminée")

        if fixes_applied:
            print(f"✅ {len(fixes_applied)} corrections appliquées:")
            for fix in fixes_applied[:10]:  # Affiche les 10 premières
                print(f"   • {fix}")
            if len(fixes_applied) > 10:
                print(f"   • ... et {len(fixes_applied) - 10} autres corrections")
        else:
            print("ℹ️ Aucune correction nécessaire")

        return True

    except Exception as e:
        print(f"❌ Erreur lors de la correction finale: {e}")
        return False


if __name__ == "__main__":
    final_syntax_cleanup()
