#!/usr/bin/env python3
"""Script pour réparer les erreurs de syntaxe dans gestion.py"""

import re

with open('gestion.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Chercher les docstrings problématiques autour de la ligne 1854
print("Analyse des lignes 1560-1880...")
for i in range(1560, min(1880, len(lines))):
    line = lines[i]
    if '"""' in line or "'''" in line or 'class ' in line or 'def ' in line:
        print(f"{i+1:4d}: {line.rstrip()[:100]}")

# Compter les """ pour voir s'il y a déséquilibre
triple_quote_lines = []
for i, line in enumerate(lines[:1900]):
    if '"""' in line:
        count = line.count('"""')
        triple_quote_lines.append((i+1, count, line.rstrip()[:80]))

print("\n\nTriple quotes avant ligne 1900:")
for line_num, count, text in triple_quote_lines[-20:]:
    print(f"{line_num:4d} ({count}x): {text}")
