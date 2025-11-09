#!/usr/bin/env python3
"""
Nettoyage conservateur et standardisation de main_app.py
Garde la fonctionnalité intacte, améliore seulement la présentation
"""


def conservative_cleanup():
    """Nettoyage conservateur qui préserve toute la fonctionnalité"""

    print("🧹 NETTOYAGE CONSERVATEUR DE main_app.py")
    print("=" * 50)

    try:
        # Sauvegarde de sécurité
        with open("main_app.py", encoding="utf-8") as f:
            content = f.read()

        with open("main_app_backup_before_cleanup.py", "w", encoding="utf-8") as f:
            f.write(content)
        print("💾 Sauvegarde créée: main_app_backup_before_cleanup.py")

        lines = content.split("\n")
        original_count = len(lines)
        print(f"📊 Lignes originales: {original_count:,}")

        # Étape 1: Suppression des lignes vides excessives (>2 consécutives)
        print("\n🔧 Étape 1: Optimisation des lignes vides...")
        cleaned_lines = []
        empty_count = 0

        for line in lines:
            if line.strip() == "":
                empty_count += 1
                if empty_count <= 2:  # Maximum 2 lignes vides consécutives
                    cleaned_lines.append(line)
            else:
                empty_count = 0
                cleaned_lines.append(line)

        step1_count = len(cleaned_lines)
        step1_removed = original_count - step1_count
        print(f"   ✅ Lignes vides supprimées: {step1_removed}")

        # Étape 2: Déduplication des imports
        print("\n📦 Étape 2: Déduplication des imports...")
        seen_imports = set()
        deduplicated_lines = []
        imports_removed = 0

        for line in cleaned_lines:
            if line.strip().startswith(("import ", "from ")):
                clean_import = line.strip()
                if clean_import not in seen_imports:
                    seen_imports.add(clean_import)
                    deduplicated_lines.append(line)
                else:
                    imports_removed += 1
            else:
                deduplicated_lines.append(line)

        print(f"   ✅ Imports dupliqués supprimés: {imports_removed}")

        # Étape 3: Standardisation de l'indentation (4 espaces)
        print("\n📐 Étape 3: Standardisation de l'indentation...")
        standardized_lines = []
        indentation_fixes = 0

        for line in deduplicated_lines:
            if line.strip():  # Ligne non vide
                # Compter les espaces/tabs au début
                leading_whitespace = len(line) - len(line.lstrip())
                content = line.lstrip()

                # Si la ligne contient des tabs, les convertir en espaces
                if "\t" in line[:leading_whitespace]:
                    # Remplacer chaque tab par 4 espaces
                    tabs = line[:leading_whitespace].count("\t")
                    spaces = line[:leading_whitespace].count(" ")
                    new_indent = (tabs * 4) + spaces
                    standardized_lines.append(" " * new_indent + content)
                    indentation_fixes += 1
                else:
                    standardized_lines.append(line)
            else:
                standardized_lines.append(line)

        print(f"   ✅ Lignes avec indentation corrigée: {indentation_fixes}")

        # Étape 4: Suppression des espaces en fin de ligne
        print("\n✂️ Étape 4: Suppression des espaces en fin de ligne...")
        trimmed_lines = []
        trailing_spaces_removed = 0

        for line in standardized_lines:
            original_line = line
            trimmed_line = line.rstrip()
            if len(original_line) != len(trimmed_line):
                trailing_spaces_removed += 1
            trimmed_lines.append(trimmed_line)

        print(f"   ✅ Lignes avec espaces finaux supprimés: {trailing_spaces_removed}")

        # Étape 5: Organisation des imports en haut du fichier
        print("\n📚 Étape 5: Organisation des imports...")
        imports_section = []
        code_section = []
        in_imports = True

        for line in trimmed_lines:
            if line.strip().startswith(("import ", "from ")) and in_imports:
                imports_section.append(line)
            elif line.strip().startswith("#") or line.strip() == "":
                # Commentaires et lignes vides peuvent être dans les imports
                if in_imports:
                    imports_section.append(line)
                else:
                    code_section.append(line)
            else:
                # Premier code non-import rencontré
                in_imports = False
                code_section.append(line)

        # Regrouper les imports par type
        import_groups = {"standard": [], "third_party": [], "local": []}

        standard_modules = {
            "sys",
            "os",
            "json",
            "re",
            "logging",
            "datetime",
            "time",
            "typing",
            "collections",
            "functools",
            "pathlib",
        }

        for line in imports_section:
            if line.strip().startswith(("import ", "from ")):
                # Déterminer le type d'import
                if any(std in line for std in standard_modules):
                    import_groups["standard"].append(line)
                elif "PyQt5" in line or "matplotlib" in line or "reportlab" in line:
                    import_groups["third_party"].append(line)
                else:
                    import_groups["local"].append(line)
            else:
                # Commentaire ou ligne vide dans les imports
                import_groups["standard"].append(line)

        # Reconstruction avec imports organisés
        final_lines = []

        # Header
        final_lines.extend(
            [
                "#!/usr/bin/env python3",
                "# -*- coding: utf-8 -*-",
                '"""',
                "Application PyQt5 - Gestion des Envois (ROMA)",
                "Version nettoyée et standardisée",
                '"""',
                "",
            ]
        )

        # Imports organisés
        if import_groups["standard"]:
            final_lines.append("# --- Standard Library ---")
            final_lines.extend(import_groups["standard"])
            final_lines.append("")

        if import_groups["third_party"]:
            final_lines.append("# --- Third Party ---")
            final_lines.extend(import_groups["third_party"])
            final_lines.append("")

        if import_groups["local"]:
            final_lines.append("# --- Local Imports ---")
            final_lines.extend(import_groups["local"])
            final_lines.append("")

        # Code principal
        final_lines.extend(code_section)

        # Sauvegarde du fichier nettoyé
        final_content = "\n".join(final_lines)
        with open("main_app.py", "w", encoding="utf-8", newline="\n") as f:
            f.write(final_content)

        final_count = len(final_lines)
        total_removed = original_count - final_count
        reduction_percent = (total_removed / original_count) * 100

        print("\n✅ NETTOYAGE CONSERVATEUR TERMINÉ:")
        print(f"   • Lignes originales: {original_count:,}")
        print(f"   • Lignes finales: {final_count:,}")
        print(f"   • Lignes optimisées: {total_removed:,} ({reduction_percent:.1f}%)")
        print(f"   • Imports dupliqués supprimés: {imports_removed}")
        print(f"   • Corrections d'indentation: {indentation_fixes}")
        print(f"   • Nettoyage espaces finaux: {trailing_spaces_removed}")

        return True

    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback

        traceback.print_exc()
        return False


if __name__ == "__main__":
    conservative_cleanup()
