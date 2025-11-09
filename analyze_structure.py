#!/usr/bin/env python3
"""
Analyse de structure et détection des duplications dans main_app.py
"""

import re
from collections import Counter


def analyze_main_app_structure():
    """Analyse la structure de main_app.py pour détecter les duplications"""

    print("🔍 ANALYSE STRUCTURELLE DE main_app.py")
    print("=" * 50)

    try:
        with open("main_app.py", encoding="utf-8") as f:
            content = f.read()

        lines = content.split("\n")
        total_lines = len(lines)

        print("📊 STATISTIQUES GÉNÉRALES:")
        print(f"   • Lignes totales: {total_lines}")
        print(f"   • Taille fichier: {len(content):,} caractères")

        # Analyse des fonctions et classes
        function_definitions = {}
        class_definitions = {}

        # Expressions régulières pour détecter les définitions
        func_pattern = re.compile(r"^(\s*)def\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\(")
        class_pattern = re.compile(r"^(\s*)class\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\(")

        for i, line in enumerate(lines, 1):
            # Détecter les fonctions
            func_match = func_pattern.match(line)
            if func_match:
                indent, func_name = func_match.groups()
                if func_name not in function_definitions:
                    function_definitions[func_name] = []
                function_definitions[func_name].append((i, len(indent)))

            # Détecter les classes
            class_match = class_pattern.match(line)
            if class_match:
                indent, class_name = class_match.groups()
                if class_name not in class_definitions:
                    class_definitions[class_name] = []
                class_definitions[class_name].append((i, len(indent)))

        print("\n📋 DÉFINITIONS TROUVÉES:")
        print(f"   • Fonctions uniques: {len(function_definitions)}")
        print(f"   • Classes uniques: {len(class_definitions)}")

        # Détecter les duplications de fonctions
        duplicate_functions = {
            name: occurrences
            for name, occurrences in function_definitions.items()
            if len(occurrences) > 1
        }

        if duplicate_functions:
            print("\n⚠️ FONCTIONS DUPLIQUÉES DÉTECTÉES:")
            for func_name, occurrences in duplicate_functions.items():
                print(f"   • '{func_name}': {len(occurrences)} définitions")
                for line_num, indent in occurrences:
                    print(f"     - Ligne {line_num} (indent: {indent} espaces)")
        else:
            print("\n✅ Aucune fonction dupliquée détectée")

        # Détecter les duplications de classes
        duplicate_classes = {
            name: occurrences
            for name, occurrences in class_definitions.items()
            if len(occurrences) > 1
        }

        if duplicate_classes:
            print("\n⚠️ CLASSES DUPLIQUÉES DÉTECTÉES:")
            for class_name, occurrences in duplicate_classes.items():
                print(f"   • '{class_name}': {len(occurrences)} définitions")
                for line_num, indent in occurrences:
                    print(f"     - Ligne {line_num} (indent: {indent} espaces)")
        else:
            print("\n✅ Aucune classe dupliquée détectée")

        # Analyser les lignes vides excessives
        empty_line_sequences = []
        empty_count = 0
        for i, line in enumerate(lines):
            if line.strip() == "":
                empty_count += 1
            else:
                if empty_count > 2:  # Plus de 2 lignes vides consécutives
                    empty_line_sequences.append((i - empty_count + 1, empty_count))
                empty_count = 0

        if empty_line_sequences:
            print("\n📏 LIGNES VIDES EXCESSIVES:")
            total_excessive_empty = sum(count - 2 for _, count in empty_line_sequences)
            print(f"   • {len(empty_line_sequences)} séquences de >2 lignes vides")
            print(f"   • {total_excessive_empty} lignes vides supprimables")

        # Analyser les imports
        import_lines = [line for line in lines if line.strip().startswith(("import ", "from "))]
        import_counter = Counter(import_lines)
        duplicate_imports = {imp: count for imp, count in import_counter.items() if count > 1}

        if duplicate_imports:
            print("\n📦 IMPORTS DUPLIQUÉS:")
            for imp, count in duplicate_imports.items():
                print(f"   • {count}x: {imp.strip()}")

        # Estimation de l'optimisation possible
        potential_savings = 0
        if empty_line_sequences:
            potential_savings += sum(count - 2 for _, count in empty_line_sequences)
        if duplicate_imports:
            potential_savings += sum(count - 1 for count in duplicate_imports.values())
        if duplicate_functions:
            # Estimation: chaque fonction dupliquée = ~20 lignes en moyenne
            potential_savings += sum((len(occ) - 1) * 20 for occ in duplicate_functions.values())

        print("\n💡 POTENTIEL D'OPTIMISATION:")
        print(f"   • Lignes économisables estimées: ~{potential_savings}")
        print(f"   • Taille finale estimée: ~{total_lines - potential_savings} lignes")

        return {
            "total_lines": total_lines,
            "duplicate_functions": duplicate_functions,
            "duplicate_classes": duplicate_classes,
            "empty_line_sequences": empty_line_sequences,
            "duplicate_imports": duplicate_imports,
            "potential_savings": potential_savings,
        }

    except Exception as e:
        print(f"❌ Erreur lors de l'analyse: {e}")
        return None


if __name__ == "__main__":
    analyze_main_app_structure()
