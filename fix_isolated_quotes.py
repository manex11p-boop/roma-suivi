#!/usr/bin/env python3
"""
Correction des guillemets isolés et erreurs de début de fichier
"""


def fix_isolated_quotes():
    """Corrige les guillemets isolés et malformations"""
    try:
        # Lecture du fichier
        with open("main_app.py", encoding="utf-8") as f:
            lines = f.readlines()

        fixes_applied = []

        # Correction ligne par ligne
        for i, line in enumerate(lines):

            # Supprime les lignes avec juste un guillemet
            if line.strip() == '"':
                lines[i] = ""
                fixes_applied.append(f"Ligne {i+1}: guillemet isolé supprimé")

            # Supprime les lignes avec juste des guillemets et espaces
            elif line.strip() in ['"', '""', '"""']:
                lines[i] = ""
                fixes_applied.append(f"Ligne {i+1}: guillemets isolés supprimés")

            # Correction des commentaires malformés avec guillemets
            elif line.strip().startswith("#'") and '", ' in line:
                # Ligne 6: #' Version clean & autonome (local par défaut", Firestore/Firebase optionnel)
                new_line = line.replace("#'", "# ").replace('", ', ", ")
                lines[i] = new_line
                fixes_applied.append(f"Ligne {i+1}: commentaire corrigé")

        # Suppression des lignes vides consécutives en début de fichier
        while len(lines) > 0 and lines[0].strip() == "":
            lines.pop(0)
            fixes_applied.append("Ligne vide en début supprimée")

        # Écriture du fichier corrigé
        with open("main_app.py", "w", encoding="utf-8") as f:
            f.writelines(lines)

        print("🔧 Correction guillemets isolés terminée")

        if fixes_applied:
            print("✅ Corrections appliquées:")
            for fix in fixes_applied[:10]:  # Limite à 10
                print(f"   • {fix}")
            if len(fixes_applied) > 10:
                print(f"   • ... et {len(fixes_applied) - 10} autres corrections")
        else:
            print("ℹ️ Aucun guillemet isolé trouvé")

        return True

    except Exception as e:
        print(f"❌ Erreur lors de la correction: {e}")
        return False


if __name__ == "__main__":
    fix_isolated_quotes()
