# -*- coding: utf-8 -*-

"""

- Normalise le fichier en NFC (accents corrects)

- Remplace guillemets typographiques (“ ” ‘ ’) par " ou '

- Corrige quelques mojibake (reà§u -> reçu)

- Vérifie que l'AST parse; sinon montre le voisinage fautif

"""

import unicodedata

import sys

import ast

import pathlib


target = sys.argv[1] if len(sys.argv) > 1 else "main_app.py"

FP = pathlib.Path(target)


txt = FP.read_text(encoding="utf-8", errors="replace")


# 1) normaliser unicode

txt = unicodedata.normalize("NFC", txt)


# 2) guillemets “smart” -> droits

txt = txt.replace("“", '"').replace("”", '"').replace("’", "'").replace("‘", "'")


# 3) mojibake fréquents

fixes = {
    "Marquer reà§u": "Marquer reçu",
    "Và©rifier": "Vérifier",
    "retardsÂ": "retards",
    "Rà©fà©rence": "Référence",
    'Connexion €" Logistics': "Connexion — Logistics",
    "€“": "-",
    "€”": "—",
    '€"': "—",
    "€™": "’",
    "€œ": "“",
    "€\x9d": "”",
}

for k, v in fixes.items():

    txt = txt.replace(k, v)


# 4) sauvegarder provisoirement

FP.write_text(txt, encoding="utf-8")


# 5) valider AST ou afficher contexte d'erreur

try:

    ast.parse(txt)

except SyntaxError as e:

    line = e.lineno or 1

    start = max(1, line - 5)

    end = line + 5

    lines = txt.splitlines()

    context = "\n".join(
        f"{i+1:05d}: {lines[i]}" for i in range(start - 1, min(end, len(lines)))
    )

    print("❌ SyntaxError:", e)

    print("---- context ----")

    print(context)

    sys.exit(1)


print("✅ AST OK")
