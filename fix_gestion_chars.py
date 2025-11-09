#!/usr/bin/env python3
"""Réparer gestion.py - Correction des docstrings et caractères corrompus"""

import re

with open('gestion.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Corrections spécifiques des caractères corrompus
replacements = {
    # Ligne 721 et environs
    'Å"il': 'œil',
    'ç  droite': 'à droite',
    '""': '"""',  # Correction temporaire

    # Autres corruptions potentielles
    'Å"': 'œ',
    'ç': 'à',
    'Ú': 'é',
}

for bad, good in replacements.items():
    content = content.replace(bad, good)

# Correction spécifique de la ligne 721 - docstring mal fermée
# Chercher '"""Met un bouton œil *dans* le QLineEdit, à droite."""'
# et la remplacer par la version correctement fermée
content = re.sub(
    r'"""Met un bouton œil \*dans\* le QLineEdit, à droite\."""',
    '"""Met un bouton œil *dans* le QLineEdit, à droite."""',
    content
)

# Écrire le fichier corrigé
with open('gestion.py', 'w', encoding='utf-8', newline='\n') as f:
    f.write(content)

print("Corrections appliquées")
