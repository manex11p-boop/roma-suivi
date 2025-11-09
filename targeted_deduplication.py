#!/usr/bin/env python3
"""
Suppression ciblée des duplications spécifiques identifiées
"""


def targeted_deduplication():
    """Suppression ciblée basée sur l'analyse précédente"""

    print("🎯 SUPPRESSION CIBLÉE DES DUPLICATIONS")
    print("=" * 50)

    try:
        with open("main_app.py", encoding="utf-8") as f:
            lines = f.readlines()

        original_count = len(lines)
        print(f"📊 Lignes originales: {original_count}")

        # Duplications spécifiques détectées (garder seulement la première occurrence)
        duplications_to_remove = {
            "__init__": [703, 820, 1039, 2320, 2662, 2763, 3177],  # Garder ligne 349
            "paintEvent": [907],  # Garder ligne 736
            "get_all_envois": [2769, 3351],  # Garder ligne 1354
            "create_envoi": [2985, 3834],  # Garder ligne 1615
            "update_envoi": [3120, 4641],  # Garder ligne 1648
            "delete_envoi": [3144, 4922],  # Garder ligne 1705
            "_primary_btn": [5390],  # Garder ligne 2359
        }

        # Marquer les lignes à supprimer
        lines_to_remove = set()

        for func_name, line_numbers in duplications_to_remove.items():
            for line_num in line_numbers:
                if line_num <= len(lines):
                    # Trouver le bloc complet de la fonction/méthode
                    start_line = line_num - 1  # Conversion vers index 0

                    # Vérifier que c'est bien la bonne fonction
                    if start_line < len(lines) and func_name in lines[start_line]:
                        base_indent = get_line_indent(lines[start_line])

                        # Marquer toutes les lignes du bloc
                        lines_to_remove.add(start_line)
                        i = start_line + 1

                        while i < len(lines):
                            line = lines[i]

                            # Ligne vide: on continue
                            if line.strip() == "":
                                lines_to_remove.add(i)
                                i += 1
                                continue

                            line_indent = get_line_indent(line)

                            # Si retour au niveau de base, fin du bloc
                            if line_indent <= base_indent and line.strip():
                                break

                            lines_to_remove.add(i)
                            i += 1

                        print(f"   🗑️ Marqué pour suppression: {func_name} (ligne {line_num})")

        # Créer le nouveau fichier sans les lignes marquées
        filtered_lines = []
        for i, line in enumerate(lines):
            if i not in lines_to_remove:
                filtered_lines.append(line)

        # Nettoyage des lignes vides excessives
        cleaned_lines = []
        empty_count = 0

        for line in filtered_lines:
            if line.strip() == "":
                empty_count += 1
                if empty_count <= 2:
                    cleaned_lines.append(line)
            else:
                empty_count = 0
                cleaned_lines.append(line)

        # Sauvegarde
        with open("main_app.py", "w", encoding="utf-8", newline="\n") as f:
            f.writelines(cleaned_lines)

        final_count = len(cleaned_lines)
        removed_count = original_count - final_count
        reduction_percent = (removed_count / original_count) * 100

        print("\n✅ SUPPRESSION CIBLÉE TERMINÉE:")
        print(f"   • Lignes originales: {original_count:,}")
        print(f"   • Lignes supprimées: {removed_count:,}")
        print(f"   • Lignes finales: {final_count:,}")
        print(f"   • Réduction: {reduction_percent:.1f}%")

        if final_count <= 4000:
            print("   🎉 OBJECTIF ATTEINT: Sous 4000 lignes !")

        return True

    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback

        traceback.print_exc()
        return False


def get_line_indent(line):
    """Retourne le niveau d'indentation d'une ligne"""
    return len(line) - len(line.lstrip())


if __name__ == "__main__":
    targeted_deduplication()
