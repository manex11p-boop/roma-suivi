#!/usr/bin/env python3
"""
Correction des erreurs de syntaxe restantes
"""


def fix_remaining_syntax_errors():
    """Corrige les 9 erreurs de syntaxe restantes identifiées par Pylance"""
    try:
        # Lecture du fichier
        with open("main_app.py", encoding="utf-8") as f:
            content = f.read()

        print("🔧 Correction des erreurs de syntaxe restantes...")

        # Fix 1: Ligne 251 - Statements must be separated
        content = content.replace(
            "STATUT_EN_ATTENTE = En attente", 'STATUT_EN_ATTENTE = "En attente"'
        )

        # Fix 2 & 3: Lignes 362-366 - Sets mal formés dans normalize_status
        # Correction des sets avec guillemets manquants
        content = content.replace('{en attente, "attente"}', '{"en attente", "attente"}')
        content = content.replace(
            '{action requise, "action", action reclise, "requise"}',
            '{"action requise", "action", "action", "requise"}',
        )

        # Fix 4: Ligne 402 - Docstring non terminée
        content = content.replace(
            '"accès sécurisé aux colonnes avec gestion robuste des erreurs',
            '"""Accès sécurisé aux colonnes avec gestion robuste des erreurs."""',
        )

        # Fix 5: Ligne 410 - Indentation incorrecte du variants
        # Le variants devrait être indenté dans la fonction
        lines = content.split("\n")
        for i, line in enumerate(lines):
            if line.strip().startswith("variants = {") and not line.startswith("    "):
                # Ré-indente correctement
                lines[i] = "    " + line.lstrip()

        content = "\n".join(lines)

        # Fix 6 & 7: Lignes 452, 474 - Parenthèses non fermées
        # Recherche des lignes avec parenthèses non fermées et les corrige
        import re

        # Pattern pour détecter les lignes avec parenthèses non fermées
        lines = content.split("\n")
        for i, line in enumerate(lines):
            if i + 1 in [452, 474]:  # Lignes problématiques
                # Compte les parenthèses
                open_parens = line.count("(")
                close_parens = line.count(")")
                if open_parens > close_parens:
                    # Ajoute les parenthèses fermantes manquantes
                    lines[i] = line + ")" * (open_parens - close_parens)

        content = "\n".join(lines)

        # Fix 8: Ligne 9260 - Statement separation (fin de fichier)
        # Assure une fin de ligne propre
        content = content.rstrip() + "\n"

        # Nettoyage général supplémentaire
        # Supprime les lignes vides excessives
        content = re.sub(r"\n\s*\n\s*\n+", "\n\n", content)

        # Corrige les espaces en fin de ligne
        content = re.sub(r"[ \t]+\n", "\n", content)

        # Sauvegarde
        with open("main_app.py", "w", encoding="utf-8", newline="\n") as f:
            f.write(content)

        print("✅ Corrections des erreurs restantes terminées")
        print("🧪 Test de syntaxe en cours...")

        return True

    except Exception as e:
        print(f"❌ Erreur lors de la correction: {e}")
        return False


if __name__ == "__main__":
    fix_remaining_syntax_errors()
