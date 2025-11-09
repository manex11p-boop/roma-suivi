#!/usr/bin/env python3
"""
Reconstruction complète du dictionnaire variants avec orthographe française correcte
"""


def reconstruct_variants_dict():
    """Reconstruit le dictionnaire variants avec syntaxe Python correcte"""

    # Dictionnaire variants correct avec noms français standardisés
    variants_dict_text = """        variants = {
            "Quantité Prévue": [
                "Quantité prévue", "Quantité Prévue", "Qté Prévue", "Qté Prévue",
                "quantite_prevue", "qte_prevue", "qprev"
            ],
            "Quantité Réceptionnée": [
                "Quantité réceptionnée", "Quantité Réceptionnée", "Qté Reçue", "Qté Reçue",
                "quantite_receptionnee", "qte_recue", "qrec"
            ],
            "Écart": ["Écart", "ecart"],
            "Poids (kg)": ["Poids (kg)", "poids_kg", "poids"],
            "Coût Transport": ["Coût transport", "Coût Transport", "cout_transport", "cout"],
            "Statut": ["statut", "Statut", "status", "Status"],
            "ID": ["id", "ID", "Id"],
            "Transporteur": ["transp", "Transp", "transport", "Transport", "Transporteur"],
            "Mode": ["mode", "Mode"],
            "Date Envoi": ["date_envoi", "Date envoi", "Date Envoi", "date_expedition"],
            "Date Prévue": ["date_prev", "Date prévue", "Date Prévue", "date_prevue"],
            "Date Réception": ["date_recep", "Date réception", "Date Réception", "date_reception"],
            "Délai": ["delai", "Délai", "delay"],
            "État Réception": [
                "etat_reception", "État réception", "État Réception",
                "etat_recep", "reception_state"
            ],
            "Commentaire Réception": [
                "commentaire_recep", "commentaire_recp", "Commentaire réception",
                "Commentaire Réception", "comment_recep"
            ]
        }"""

    try:
        # Lecture du fichier
        with open("main_app.py", encoding="utf-8") as f:
            content = f.read()

        print("🔧 Reconstruction du dictionnaire variants...")

        # Localisation du début et fin de la section corrompue
        # Cherche le début après "# Essayer des variantes"
        start_marker = "# Essayer des variantes du nom de colonne        variants = {"

        start_pos = content.find(start_marker)
        if start_pos == -1:
            # Essayons un marqueur alternatif
            start_marker = "variants = {"
            start_pos = content.find(start_marker)

        if start_pos != -1:
            # Trouve la fin en cherchant le "}" correspondant
            # Compte les { et } pour trouver la fermeture correcte
            brace_count = 0
            end_pos = start_pos

            for i, char in enumerate(content[start_pos:], start_pos):
                if char == "{":
                    brace_count += 1
                elif char == "}":
                    brace_count -= 1
                    if brace_count == 0:
                        end_pos = i + 1
                        break

            # Remplace la section corrompue
            before = content[:start_pos]
            after = content[end_pos:]

            new_content = before + variants_dict_text + after

        else:
            print("❌ Section variants introuvable, insertion à la position safe_get_column")
            # Si on ne trouve pas variants, insérons après safe_get_column
            insert_pos = content.find("def safe_get_column")
            if insert_pos != -1:
                # Trouve la fin de la fonction
                lines = content.split("\n")
                for i, line in enumerate(lines):
                    if "def safe_get_column" in line:
                        # Insère le dictionnaire avant cette fonction
                        insertion_text = "\n" + variants_dict_text + "\n\n"
                        lines.insert(i, insertion_text)
                        break
                new_content = "\n".join(lines)
            else:
                print("❌ Impossible de localiser où insérer variants")
                return False

        # Sauvegarde
        with open("main_app.py", "w", encoding="utf-8", newline="\n") as f:
            f.write(new_content)

        print("✅ Dictionnaire variants reconstruit avec succès")
        print("📝 Noms français standardisés appliqués:")
        print("   • Quantité Prévue/Réceptionnée")
        print("   • État Réception")
        print("   • Commentaire Réception")
        print("   • Coût Transport")

        return True

    except Exception as e:
        print(f"❌ Erreur lors de la reconstruction: {e}")
        return False


if __name__ == "__main__":
    reconstruct_variants_dict()
