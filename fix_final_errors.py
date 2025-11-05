#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Correction finale des 4 dernières erreurs de syntaxe
"""

def fix_final_syntax_errors():
    """Corrige les 4 dernières erreurs de syntaxe"""
    try:
        # Lecture du fichier
        with open('main_app.py', 'r', encoding='utf-8') as f:
            content = f.read()

        print("🔧 Correction des 4 dernières erreurs...")

        # Fix 1: Ligne 475 - Docstring non terminée avec caractères corrompus
        # "Met un bouton Å"il *dans* le QLineEdit, à  droite.
        content = content.replace(
            '"Met un bouton Å"il *dans* le QLineEdit, à  droite.',
            '"""Met un bouton œil *dans* le QLineEdit, à droite."""'
        )

        # Fix 2: Ligne 481 - Expression expected (ligne avec "or" isolé)
        content = content.replace(
            'existing = edit.styleSheet() or',
            'existing = edit.styleSheet() or ""'
        )

        # Fix 3: Ligne 487 - Parenthèse non fermée et caractères corrompus
        # btn.setText(ðY')
        content = content.replace(
            'btn.setText(ðY\')',
            'btn.setText("👁")'
        )

        # Fix 4: Ligne 9254 - Statement separation en fin de fichier
        # Assure une fin propre du fichier
        content = content.rstrip() + '\n'

        # Nettoyage final des caractères corrompus restants
        corrupted_chars_final = {
            'Å': 'œ',      # Å -> œ (caractère œil)
            'à ': 'à ',    # Normalisation des espaces après à
            'ð': '👁',     # ð -> emoji œil
            '': '',       # Caractères invisibles
        }

        for corrupted, clean in corrupted_chars_final.items():
            content = content.replace(corrupted, clean)

        # Suppression finale des caractères de contrôle
        import re
        content = re.sub(r'[\x00-\x08\x0b-\x0c\x0e-\x1f\x7f-\x9f]', '', content)

        # Normalisation des espaces
        content = re.sub(r'[ \t]+\n', '\n', content)
        content = re.sub(r'\n\s*\n\s*\n+', '\n\n', content)

        # Sauvegarde
        with open('main_app.py', 'w', encoding='utf-8', newline='\n') as f:
            f.write(content)

        print("✅ Corrections finales terminées")
        print("🎯 Toutes les erreurs de syntaxe devraient être corrigées")

        return True

    except Exception as e:
        print(f"❌ Erreur lors de la correction finale: {e}")
        return False

if __name__ == "__main__":
    fix_final_syntax_errors()
