# fix_syntax_errors.py

"""

Correction automatique des erreurs de syntaxe causées par la correction orthographique

"""

import re


def fix_syntax_errors(content):
    """Corrige les erreurs de syntaxe communes"""

    # Fix quote issues

    fixes = [
        # Guillemets manquantes à la fin
        (r'"([^"]*),\s*([^)]+)\)', r'"\1", \2)'),
        (r'"([^"]*):,\s*\[', r'"\1": ['),
        (r'"([^"]*),\s*\]', r'"\1"]'),
        (r'"([^"]*),\s*}', r'"\1"}'),
        # Corrections spécifiques
        (r'"([^"]*),\s*"', r'"\1", "'),
        (r':\s*\[([^"]*),', r': ["\1",'),
        # Fix broken dictionary entries
        (r'"([^"]*): \[', r'"\1": ['),
    ]

    for pattern, replacement in fixes:

        content = re.sub(pattern, replacement, content)

    return content


def main():

    filename = "main_app.py"

    with open(filename, encoding="utf-8") as f:

        content = f.read()

    original = content

    content = fix_syntax_errors(content)

    if content != original:

        with open(filename, "w", encoding="utf-8") as f:

            f.write(content)

        print(f"✅ Erreurs de syntaxe corrigées dans {filename}")

    else:

        print(f"ℹ️ Aucune correction nécessaire dans {filename}")


if __name__ == "__main__":

    main()
