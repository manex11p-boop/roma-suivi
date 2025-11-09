#!/usr/bin/env python3
"""
Correction systématique des imports malformés et syntaxe Python
"""


def fix_malformed_imports():
    """Corrige tous les imports malformés et autres erreurs de syntaxe"""
    try:
        # Lecture du fichier
        with open("main_app.py", encoding="utf-8") as f:
            content = f.read()

        fixes_applied = []

        # Dictionnaire des corrections d'imports spécifiques
        import_fixes = {
            'from firebase_admin import credentials", firestore': "from firebase_admin import credentials, firestore",
            'from reportlab.platypus import SimpleDocTemplate, Table, TableStyle", Spacer': "from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Spacer",
        }

        # Application des corrections d'imports
        for wrong_import, correct_import in import_fixes.items():
            if wrong_import in content:
                content = content.replace(wrong_import, correct_import)
                fixes_applied.append(f"Import corrigé: {wrong_import[:50]}...")

        # Correction générale des imports avec guillemets malformés
        import re

        # Pattern: from module import a", b -> from module import a, b
        pattern_import_quotes = re.compile(r'(from\s+[\w.]+\s+import\s+[^"]*)"(\s*,\s*\w+)')
        matches = pattern_import_quotes.findall(content)
        if matches:
            content = pattern_import_quotes.sub(r"\1\2", content)
            fixes_applied.append(f"Imports avec guillemets corrompus: {len(matches)} occurrences")

        # Pattern: import a", b -> import a, b
        pattern_simple_import = re.compile(r'(import\s+[^"]*)"(\s*,\s*\w+)')
        matches = pattern_simple_import.findall(content)
        if matches:
            content = pattern_simple_import.sub(r"\1\2", content)
            fixes_applied.append(f"Imports simples avec guillemets: {len(matches)} occurrences")

        # Correction des chaînes avec guillemets malformés dans le code
        # Pattern: "texte", autre -> "texte", autre (sans guillemet fermant)
        pattern_string_quotes = re.compile(r'"([^"]*)"(\s*,)')
        content = pattern_string_quotes.sub(r'"\1"\2', content)

        # Correction des apostrophes non échappées dans les chaînes
        # Recherche des chaînes comme "texte d'exemple" avec apostrophe
        pattern_apostrophe = re.compile(r'"([^"]*\'[^"]*)"')
        matches = pattern_apostrophe.findall(content)
        if matches:
            # Remplace par des guillemets simples ou échappe l'apostrophe
            for match in matches:
                if "'" in match and '"' not in match:
                    # Remplace par guillemets simples si pas de guillemet double interne
                    old_string = f'"{match}"'
                    new_string = f"'{match}'"
                    content = content.replace(old_string, new_string)
            fixes_applied.append(f"Apostrophes dans chaînes: {len(matches)} occurrences")

        # Suppression des caractères invisibles et de contrôle
        # Supprime BOM et autres caractères invisibles
        content = content.replace("\ufeff", "")  # BOM UTF-8
        content = content.replace("\u200b", "")  # Zero width space
        content = content.replace("\u00a0", " ")  # Non-breaking space -> espace normal

        # Normalisation des fin de lignes
        content = content.replace("\r\n", "\n").replace("\r", "\n")

        # Suppression des lignes vides excessives
        content = re.sub(r"\n\s*\n\s*\n+", "\n\n", content)

        # Écriture du fichier corrigé
        with open("main_app.py", "w", encoding="utf-8", newline="\n") as f:
            f.write(content)

        print("🔧 Correction imports malformés terminée")

        if fixes_applied:
            print("✅ Corrections appliquées:")
            for fix in fixes_applied:
                print(f"   • {fix}")
        else:
            print("ℹ️ Aucun import malformé trouvé")

        return True

    except Exception as e:
        print(f"❌ Erreur lors de la correction: {e}")
        return False


if __name__ == "__main__":
    fix_malformed_imports()
