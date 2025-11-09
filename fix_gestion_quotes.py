#!/usr/bin/env python3
"""Réparer toutes les erreurs de syntaxe dans gestion.py"""

import re

with open('gestion.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Corrections ligne par ligne
fixes_applied = []

for i, line in enumerate(lines):
    original = line

    # Réparer les strings non terminés
    # Si une ligne se termine par une seule quote sans fermeture
    if line.rstrip().endswith('= "') or line.rstrip().endswith("= '"):
        line = line.rstrip() + '"\n' if '="' in line else line.rstrip() + "'\n"
        fixes_applied.append((i+1, 'Added missing quote', original.strip(), line.strip()))

    # Réparer les docstrings avec un nombre impair de """
    triple_count = line.count('"""')
    if triple_count % 2 == 1 and not line.strip().startswith('#'):
        # Si c'est juste une ligne avec """ sans contenu, la compléter
        if line.strip() == '"""':
            # C'est soit une ouverture soit une fermeture, on laisse tel quel
            pass
        elif line.rstrip().endswith('""'):
            # Il manque probablement une quote
            line = line.rstrip() + '"\n'
            fixes_applied.append((i+1, 'Completed triple quote', original.strip(), line.strip()))

    lines[i] = line

# Écrire le fichier corrigé
with open('gestion.py', 'w', encoding='utf-8', newline='\n') as f:
    f.writelines(lines)

print(f"Corrections appliquées: {len(fixes_applied)}")
for line_num, fix_type, before, after in fixes_applied[:20]:
    print(f"  Ligne {line_num}: {fix_type}")
    print(f"    Avant: {before}")
    print(f"    Après: {after}")
