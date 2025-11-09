#!/usr/bin/env python3
"""
Déduplication précise et complète de main_app.py
Suppression définitive de TOUTES les duplications
"""

import re
from collections import OrderedDict


def aggressive_deduplication():
    """Suppression complète et définitive des duplications"""

    print("⚔️ DÉDUPLICATION COMPLÈTE ET DÉFINITIVE")
    print("=" * 50)

    try:
        with open("main_app.py", encoding="utf-8") as f:
            content = f.read()

        lines = content.split("\n")
        original_count = len(lines)
        print(f"📊 Lignes avant traitement: {original_count}")

        # Étape 1: Extraction des sections principales
        print("\n🔍 Identification des sections principales...")

        # Structure cible du fichier final
        final_sections = OrderedDict(
            [
                ("header", []),  # Imports et constantes
                ("utilities", []),  # Fonctions utilitaires
                ("firebase", []),  # Classe FirebaseManager (une seule)
                ("ui_components", []),  # Classes UI (une seule de chaque)
                ("main_window", []),  # Classe MainWindow (une seule)
                ("main", []),  # Point d'entrée
            ]
        )

        # Tracking des définitions déjà gardées
        kept_functions = set()
        kept_classes = set()

        i = 0
        current_section = "header"

        while i < len(lines):
            line = lines[i]

            # Imports et constantes → header
            if (
                line.strip().startswith(("import ", "from ", "#"))
                or re.match(r"^[A-Z_]+ = ", line.strip())
                or line.strip() == ""
                and current_section == "header"
            ):
                final_sections["header"].append(line)
                i += 1
                continue

            # Fonctions utilitaires
            func_match = re.match(r"^def\s+([a-zA-Z_][a-zA-Z0-9_]*)", line)
            if func_match:
                func_name = func_match.group(1)

                # Fonctions utilitaires spécifiques (une seule occurrence)
                utility_functions = {
                    "normalize_status",
                    "safe_get_column",
                    "add_eye_inside",
                    "get_all_envois",
                    "create_envoi",
                    "update_envoi",
                    "delete_envoi",
                }

                if func_name in utility_functions and func_name not in kept_functions:
                    func_block = extract_block(lines, i, get_indent_level(line))
                    final_sections["utilities"].extend(func_block)
                    kept_functions.add(func_name)
                    i += len(func_block)
                    print(f"   ✅ Gardé fonction utilitaire: {func_name}")
                elif func_name in utility_functions and func_name in kept_functions:
                    # Duplication détectée - on ignore
                    func_block = extract_block(lines, i, get_indent_level(line))
                    i += len(func_block)
                    print(f"   🗑️ Supprimé (duplication): {func_name}")
                else:
                    # Fonction non critique - on garde une seule fois
                    if func_name not in kept_functions:
                        func_block = extract_block(lines, i, get_indent_level(line))
                        final_sections["utilities"].extend(func_block)
                        kept_functions.add(func_name)
                        i += len(func_block)
                    else:
                        func_block = extract_block(lines, i, get_indent_level(line))
                        i += len(func_block)
                        print(f"   🗑️ Supprimé (duplication): {func_name}")
                continue

            # Classes
            class_match = re.match(r"^class\s+([a-zA-Z_][a-zA-Z0-9_]*)", line)
            if class_match:
                class_name = class_match.group(1)

                if class_name not in kept_classes:
                    class_block = extract_block(lines, i, get_indent_level(line))

                    # Classification des classes
                    if class_name == "FirebaseManager":
                        final_sections["firebase"].extend(class_block)
                    elif class_name == "MainWindow":
                        final_sections["main_window"].extend(class_block)
                    else:
                        final_sections["ui_components"].extend(class_block)

                    kept_classes.add(class_name)
                    i += len(class_block)
                    print(f"   ✅ Gardé classe: {class_name}")
                else:
                    # Duplication de classe - on ignore
                    class_block = extract_block(lines, i, get_indent_level(line))
                    i += len(class_block)
                    print(f"   🗑️ Supprimé (duplication classe): {class_name}")
                continue

            # Point d'entrée principal
            if line.strip().startswith("if __name__"):
                main_block = extract_main_block(lines, i)
                final_sections["main"].extend(main_block)
                i += len(main_block)
                print("   ✅ Gardé point d'entrée principal")
                continue

            # Ligne normale dans la section courante
            if current_section == "header":
                final_sections["header"].append(line)

            i += 1

        # Étape 2: Reconstruction du fichier optimisé
        print("\n🏗️ Reconstruction du fichier optimisé...")

        final_lines = []

        # Header avec déduplication des imports
        seen_imports = set()
        for line in final_sections["header"]:
            if line.strip().startswith(("import ", "from ")):
                if line.strip() not in seen_imports:
                    seen_imports.add(line.strip())
                    final_lines.append(line)
            else:
                final_lines.append(line)

        # Séparateur
        final_lines.extend(["", "# --- Fonctions Utilitaires ---", ""])
        final_lines.extend(final_sections["utilities"])

        if final_sections["firebase"]:
            final_lines.extend(["", "# --- Firebase Manager ---", ""])
            final_lines.extend(final_sections["firebase"])

        if final_sections["ui_components"]:
            final_lines.extend(["", "# --- Composants UI ---", ""])
            final_lines.extend(final_sections["ui_components"])

        if final_sections["main_window"]:
            final_lines.extend(["", "# --- Fenêtre Principale ---", ""])
            final_lines.extend(final_sections["main_window"])

        if final_sections["main"]:
            final_lines.extend(["", "# --- Point d'Entrée ---", ""])
            final_lines.extend(final_sections["main"])

        # Nettoyage final
        final_lines = clean_excessive_empty_lines(final_lines)

        # Sauvegarde
        final_content = "\n".join(final_lines)
        with open("main_app.py", "w", encoding="utf-8", newline="\n") as f:
            f.write(final_content)

        final_count = len(final_lines)
        reduction = original_count - final_count
        reduction_percent = (reduction / original_count) * 100

        print("\n✅ DÉDUPLICATION COMPLÈTE TERMINÉE:")
        print(f"   • Lignes originales: {original_count:,}")
        print(f"   • Lignes finales: {final_count:,}")
        print(f"   • Lignes supprimées: {reduction:,} ({reduction_percent:.1f}%)")
        print(f"   • Fonctions uniques conservées: {len(kept_functions)}")
        print(f"   • Classes uniques conservées: {len(kept_classes)}")

        if final_count <= 4000:
            print("   🎉 OBJECTIF ATTEINT: Fichier sous 4000 lignes !")

        return True

    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback

        traceback.print_exc()
        return False


def get_indent_level(line):
    """Retourne le niveau d'indentation d'une ligne"""
    return len(line) - len(line.lstrip())


def extract_block(lines, start_idx, base_indent):
    """Extrait un bloc complet (fonction/classe) avec gestion correcte de l'indentation"""
    block = [lines[start_idx]]
    i = start_idx + 1

    while i < len(lines):
        if i >= len(lines):
            break

        line = lines[i]

        # Ligne vide: on continue
        if not line.strip():
            block.append(line)
            i += 1
            continue

        line_indent = get_indent_level(line)

        # Si on retourne au niveau de base ou moins, le bloc est terminé
        if line_indent <= base_indent:
            break

        block.append(line)
        i += 1

    return block


def extract_main_block(lines, start_idx):
    """Extrait le bloc if __name__ == '__main__'"""
    block = []
    i = start_idx

    while i < len(lines):
        block.append(lines[i])
        i += 1

    return block


def clean_excessive_empty_lines(lines):
    """Limite les lignes vides consécutives à 2 maximum"""
    cleaned = []
    empty_count = 0

    for line in lines:
        if not line.strip():
            empty_count += 1
            if empty_count <= 2:
                cleaned.append(line)
        else:
            empty_count = 0
            cleaned.append(line)

    return cleaned


if __name__ == "__main__":
    aggressive_deduplication()
