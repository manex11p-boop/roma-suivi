#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Nettoyage complet des caractères corrompus dans main_app.py
"""

def clean_corrupted_characters():
    """Nettoie tous les caractères corrompus"""
    try:
        # Lecture du fichier
        with open('main_app.py', 'r', encoding='utf-8', errors='replace') as f:
            content = f.read()

        original_length = len(content)

        # Dictionnaire de correction des caractères corrompus
        corrupted_chars = {
            '€': '-',           # Euro vers tiret
            '†': '#',           # Dagger vers dièse (commentaire)
            '‚': ',',           # Single low-9 quotation mark
            'ƒ': 'f',           # Latin small letter f with hook
            '„': '"',           # Double low-9 quotation mark
            '…': '...',         # Horizontal ellipsis
            '‡': '#',           # Double dagger
            'ˆ': '^',           # Modifier letter circumflex accent
            '‰': '%',           # Per mille sign
            'Š': 'S',           # Latin capital letter S with caron
            '‹': '<',           # Single left-pointing angle quotation mark
            'Œ': 'OE',          # Latin capital ligature OE
            ''': "'",           # Left single quotation mark
            ''': "'",           # Right single quotation mark
            '"': '"',           # Left double quotation mark
            '"': '"',           # Right double quotation mark
            '•': '*',           # Bullet
            '–': '-',           # En dash
            '—': '-',           # Em dash
            '˜': '~',           # Small tilde
            '™': 'TM',          # Trade mark sign
            'š': 's',           # Latin small letter s with caron
            '›': '>',           # Single right-pointing angle quotation mark
            'œ': 'oe',          # Latin small ligature oe
            'Ÿ': 'Y',           # Latin capital letter Y with diaeresis
            '¡': '!',           # Inverted exclamation mark
            '¢': 'c',           # Cent sign
            '£': 'L',           # Pound sign
            '¤': '$',           # Generic currency symbol
            '¥': 'Y',           # Yen sign
            '¦': '|',           # Broken bar
            '§': 'S',           # Section sign
            '¨': '"',           # Diaeresis
            '©': '(c)',         # Copyright sign
            'ª': 'a',           # Feminine ordinal indicator
            '«': '"',           # Left-pointing double angle quotation mark
            '¬': '-',           # Not sign
            '®': '(R)',         # Registered sign
            '¯': '-',           # Macron
            '°': 'deg',         # Degree sign
            '±': '+-',          # Plus-minus sign
            '²': '2',           # Superscript two
            '³': '3',           # Superscript three
            '´': "'",           # Acute accent
            'µ': 'u',           # Micro sign
            '¶': 'P',           # Pilcrow sign
            '·': '*',           # Middle dot
            '¸': ',',           # Cedilla
            '¹': '1',           # Superscript one
            'º': 'o',           # Masculine ordinal indicator
            '»': '"',           # Right-pointing double angle quotation mark
            '¼': '1/4',         # Vulgar fraction one quarter
            '½': '1/2',         # Vulgar fraction one half
            '¾': '3/4',         # Vulgar fraction three quarters
            '¿': '?',           # Inverted question mark
        }

        corrections_made = []

        # Application des corrections
        for corrupted, clean in corrupted_chars.items():
            if corrupted in content:
                count = content.count(corrupted)
                content = content.replace(corrupted, clean)
                corrections_made.append(f"'{corrupted}' → '{clean}' ({count} occurrences)")

        # Nettoyage des lignes vides excessives
        import re
        content = re.sub(r'\n\s*\n\s*\n', '\n\n', content)

        # Correction des commentaires malformés commençant par #'
        content = re.sub(r"#'\s*", "# ", content)

        # Sauvegarde
        with open('main_app.py', 'w', encoding='utf-8') as f:
            f.write(content)

        print("🧹 Nettoyage des caractères corrompus terminé")
        print(f"📊 Taille originale: {original_length} caractères")
        print(f"📊 Taille finale: {len(content)} caractères")

        if corrections_made:
            print("✅ Corrections appliquées:")
            for correction in corrections_made[:10]:  # Limite à 10 pour éviter le spam
                print(f"   • {correction}")
            if len(corrections_made) > 10:
                print(f"   • ... et {len(corrections_made) - 10} autres corrections")
        else:
            print("ℹ️ Aucun caractère corrompu trouvé")

        return True

    except Exception as e:
        print(f"❌ Erreur lors du nettoyage: {e}")
        return False

if __name__ == "__main__":
    clean_corrupted_characters()
