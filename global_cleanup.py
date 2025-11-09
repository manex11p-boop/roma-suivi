#!/usr/bin/env python3
"""
Nettoyage global et méthodique de main_app.py
"""


def global_cleanup():
    """Nettoyage global et méthodique du fichier"""
    try:
        # Lecture du fichier
        with open("main_app.py", encoding="utf-8") as f:
            content = f.read()

        print("🧹 Début du nettoyage global...")

        # Étape 1: Correction des guillemets mixtes dans les chaînes
        import re

        # Correction des patterns spécifiques identifiés
        specific_fixes = [
            # Guillemets mixtes dans les définitions
            (r'STATUT_EN_ATTENTE = \'En attente"', 'STATUT_EN_ATTENTE = "En attente"'),
            (r'STATUT_ACTION = \'Action requise"', 'STATUT_ACTION = "Action requise"'),
            (r'STATUT_CONFORME = \'Conforme"', 'STATUT_CONFORME = "Conforme"'),
            # Sets avec guillemets mixtes
            (
                r'{STATUT_EN_ATTENTE", STATUT_ACTION", STATUT_CONFORME}',
                "{STATUT_EN_ATTENTE, STATUT_ACTION, STATUT_CONFORME}",
            ),
            # Chaînes avec guillemets non fermés
            (
                r'"supabase" if \(_sup_url and _sup_key\) else "json\'',
                '"supabase" if (_sup_url and _sup_key) else "json"',
            ),
            # Paramètres de fonction avec guillemets mixtes
            (
                r"def safe_get_column\(row, idx, column_name\', default=None\):",
                "def safe_get_column(row, idx, column_name, default=None):",
            ),
            # F-strings avec guillemets problématiques
            (
                r"f\'Erreur accès colonne \'{column_name}\\\':",
                r'f"Erreur accès colonne \'{column_name}\':"',
            ),
        ]

        for pattern, replacement in specific_fixes:
            content = re.sub(pattern, replacement, content)

        # Étape 2: Correction générale des guillemets mixtes
        # Pattern pour détecter les chaînes avec guillemets mixtes
        mixed_quotes_patterns = [
            (r"'([^']*)'\"", r'"\1"'),  # 'texte'" -> "texte"
            (r"\"([^\"]*)\"'", r'"\1"'),  # "texte"' -> "texte"
            (r"'([^']*)\"", r'"\1"'),  # 'texte" -> "texte"
        ]

        for pattern, replacement in mixed_quotes_patterns:
            content = re.sub(pattern, replacement, content)

        # Étape 3: Correction des docstrings malformées
        content = re.sub(r'"""([^"]*)"([^"]*)"""', r'"""\1\2"""', content)
        content = re.sub(r'"([^"]*)"([^"]*)"([^"]*)"', r'"\1\2\3"', content)

        # Étape 4: Correction des expressions malformées
        # (value or ) -> (value or "")
        content = re.sub(r"\(value or \)", '(value or "")', content)

        # Étape 5: Correction de l'indentation problématique
        lines = content.split("\n")
        corrected_lines = []

        for i, line in enumerate(lines):
            # Détection d'indentation incorrecte après def/class/if/etc.
            if i > 0:
                prev_line = lines[i - 1].strip()
                current_line = line

                # Si la ligne précédente se termine par : et la ligne courante n'est pas indentée correctement
                if (
                    prev_line.endswith(":")
                    and current_line.strip()
                    and not current_line.startswith("    ")
                ):
                    # Si ce n'est pas déjà une ligne de définition ou un commentaire
                    if not current_line.strip().startswith(("def ", "class ", "#")):
                        line = "    " + line.lstrip()

            corrected_lines.append(line)

        content = "\n".join(corrected_lines)

        # Étape 6: Suppression des caractères de contrôle restants
        content = re.sub(r"[\x00-\x08\x0b-\x0c\x0e-\x1f\x7f-\x9f]", "", content)

        # Étape 7: Normalisation des espaces et fin de lignes
        content = re.sub(r"[ \t]+\n", "\n", content)  # Supprime espaces en fin de ligne
        content = re.sub(r"\n\s*\n\s*\n+", "\n\n", content)  # Max 2 lignes vides consécutives

        # Sauvegarde
        with open("main_app.py", "w", encoding="utf-8", newline="\n") as f:
            f.write(content)

        print("✅ Nettoyage global terminé")
        print("🔍 Vérifions maintenant la syntaxe...")

        return True

    except Exception as e:
        print(f"❌ Erreur lors du nettoyage global: {e}")
        return False


if __name__ == "__main__":
    global_cleanup()
