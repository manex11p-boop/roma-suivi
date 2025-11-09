#!/usr/bin/env python3
"""
Déduplication et nettoyage agressif de main_app.py
Objectif: Ramener de ~20k lignes à ~4k lignes maximum
"""

import re


def deduplicate_main_app():
    """Supprime les duplications et nettoie main_app.py"""

    print("🔧 DÉDUPLICATION AGRESSIVE DE main_app.py")
    print("=" * 50)

    try:
        # Lecture du fichier
        with open("main_app.py", encoding="utf-8") as f:
            lines = f.readlines()

        original_count = len(lines)
        print(f"📊 Lignes originales: {original_count}")

        # Étape 1: Suppression des lignes vides excessives
        print("\n🧹 Étape 1: Nettoyage des lignes vides excessives...")
        cleaned_lines = []
        empty_count = 0

        for line in lines:
            if line.strip() == "":
                empty_count += 1
                if empty_count <= 2:  # Max 2 lignes vides consécutives
                    cleaned_lines.append(line)
            else:
                empty_count = 0
                cleaned_lines.append(line)

        lines = cleaned_lines
        print(f"   ✅ Après nettoyage lignes vides: {len(lines)} lignes")

        # Étape 2: Identification et suppression des blocs dupliqués
        print("\n🔍 Étape 2: Suppression des définitions dupliquées...")

        # Dictionnaire pour tracker les définitions vues
        seen_functions = {}
        seen_classes = {}
        final_lines = []

        i = 0
        while i < len(lines):
            line = lines[i]

            # Détecter les définitions de fonction
            func_match = re.match(r"^(\s*)def\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\(", line)
            if func_match:
                indent, func_name = func_match.groups()
                indent_level = len(indent)

                # Fonctions critiques à garder (première occurrence seulement)
                critical_functions = {
                    "__init__",
                    "get_all_envois",
                    "create_envoi",
                    "update_envoi",
                    "delete_envoi",
                    "paintEvent",
                    "_primary_btn",
                }

                if func_name in critical_functions:
                    if func_name not in seen_functions:
                        # Première occurrence: on la garde
                        seen_functions[func_name] = i
                        function_block = extract_function_block(lines, i, indent_level)
                        final_lines.extend(function_block)
                        i += len(function_block)
                        print(f"   ✅ Gardé: {func_name} (ligne {i})")
                    else:
                        # Duplication: on la supprime
                        function_block = extract_function_block(lines, i, indent_level)
                        i += len(function_block)
                        print(f"   🗑️ Supprimé (duplication): {func_name} (ligne {i})")
                else:
                    # Fonction non critique: on la garde directement
                    function_block = extract_function_block(lines, i, indent_level)
                    final_lines.extend(function_block)
                    i += len(function_block)

            # Détecter les définitions de classe
            elif re.match(r"^(\s*)class\s+([a-zA-Z_][a-zA-Z0-9_]*)", line):
                class_match = re.match(r"^(\s*)class\s+([a-zA-Z_][a-zA-Z0-9_]*)", line)
                indent, class_name = class_match.groups()
                indent_level = len(indent)

                if class_name not in seen_classes:
                    seen_classes[class_name] = i
                    class_block = extract_class_block(lines, i, indent_level)
                    final_lines.extend(class_block)
                    i += len(class_block)
                    print(f"   ✅ Gardé: classe {class_name}")
                else:
                    # Duplication de classe: on la supprime
                    class_block = extract_class_block(lines, i, indent_level)
                    i += len(class_block)
                    print(f"   🗑️ Supprimé (duplication): classe {class_name}")

            else:
                # Ligne normale: on la garde
                final_lines.append(line)
                i += 1

        lines = final_lines

        # Étape 3: Déduplication des imports
        print("\n📦 Étape 3: Déduplication des imports...")
        seen_imports = set()
        deduplicated_lines = []

        for line in lines:
            if line.strip().startswith(("import ", "from ")):
                if line.strip() not in seen_imports:
                    seen_imports.add(line.strip())
                    deduplicated_lines.append(line)
                # Sinon on ignore (duplication d'import)
            else:
                deduplicated_lines.append(line)

        lines = deduplicated_lines

        # Étape 4: Nettoyage final
        print("\n🎯 Étape 4: Nettoyage final...")

        # Suppression des lignes vides en début/fin de fichier
        while lines and lines[0].strip() == "":
            lines.pop(0)
        while lines and lines[-1].strip() == "":
            lines.pop()

        # Uniformisation de l'encodage
        final_content = "".join(lines)

        # Sauvegarde
        with open("main_app.py", "w", encoding="utf-8", newline="\n") as f:
            f.write(final_content)

        final_count = len(lines)
        reduction = original_count - final_count
        reduction_percent = (reduction / original_count) * 100

        print("\n✅ DÉDUPLICATION TERMINÉE:")
        print(f"   • Lignes originales: {original_count:,}")
        print(f"   • Lignes finales: {final_count:,}")
        print(f"   • Lignes supprimées: {reduction:,} ({reduction_percent:.1f}%)")

        if final_count <= 4000:
            print("   🎉 OBJECTIF ATTEINT: Fichier ramené sous 4000 lignes !")
        else:
            print("   ⚠️ Encore trop volumineux, déduplication supplémentaire nécessaire")

        return True

    except Exception as e:
        print(f"❌ Erreur lors de la déduplication: {e}")
        return False


def extract_function_block(lines, start_idx, base_indent):
    """Extrait un bloc de fonction complet"""
    block = [lines[start_idx]]  # Ligne de définition
    i = start_idx + 1

    while i < len(lines):
        line = lines[i]

        # Si ligne vide, on continue
        if line.strip() == "":
            block.append(line)
            i += 1
            continue

        # Calcul de l'indentation
        line_indent = len(line) - len(line.lstrip())

        # Si indentation <= base_indent, on a fini le bloc
        if line_indent <= base_indent and line.strip():
            break

        block.append(line)
        i += 1

    return block


def extract_class_block(lines, start_idx, base_indent):
    """Extrait un bloc de classe complet"""
    return extract_function_block(lines, start_idx, base_indent)


if __name__ == "__main__":
    deduplicate_main_app()
