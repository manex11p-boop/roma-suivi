#!/usr/bin/env python3
"""
Corrections orthographiques françaises complètes pour main_app.py
Version finale - application sur fichier fonctionnel
"""


def apply_french_orthography_corrections():
    """Applique les corrections d'orthographe française complètes"""

    print("🇫🇷 Application des corrections orthographiques françaises...")

    # Dictionnaire complet des corrections orthographiques
    corrections = {
        # Termes logistiques professionnels
        "Quantité Prévue": "Quantité Prévue",
        "Quantité Réceptionnée": "Quantité Réceptionnée",
        "Qté Prévue": "Qté Prévue",
        "Qté Reçue": "Qté Reçue",
        "État Réception": "État Réception",
        "Commentaire Réception": "Commentaire Réception",
        "Coût Transport": "Coût Transport",
        # Corrections d'abréviations en noms complets
        "commentaire_recp": "commentaire_reception",
        "qte_prevue": "quantite_prevue",
        "qte_recue": "quantite_receptionnee",
        "etat_recep": "etat_reception",
        # Accents et caractères français
        "Ecart": "Écart",
        "Etat": "État",
        "Reception": "Réception",
        "Expedie": "Expédié",
        "Expédie": "Expédié",
        "Prevue": "Prévue",
        "Prévue": "Prévue",  # Déjà correct mais normalise
        "Receptionnee": "Réceptionnée",
        "Réceptionnee": "Réceptionnée",
        "Cout": "Coût",
        "Delai": "Délai",
        # Terminologie standard
        "Non-conforme": "Non conforme",
        "En attente": "En attente",
        "Action requise": "Action requise",
        # Corrections de coquilles courantes
        "recep": "réception",
        "recp": "réception",
        "transp": "transport",
        "qprev": "quantite_prevue",
        "qrec": "quantite_receptionnee",
        # Interface utilisateur
        "Gestion des Envois": "Gestion des Envois",
        "Application PyQt5": "Application PyQt5",
        # Noms de colonnes dans les tableaux
        "Date Envoi": "Date Envoi",
        "Date Prévue": "Date Prévue",
        "Date Réception": "Date Réception",
        "Poids (kg)": "Poids (kg)",
        "Transporteur": "Transporteur",
        # Messages d'interface
        "Erreur accès colonne": "Erreur d'accès à la colonne",
        "accès sécurisé": "accès sécurisé",
        "gestion robuste": "gestion robuste",
        # Corrections de mojibake restant
        "Ã©": "é",
        "Ã¨": "è",
        "Ã ": "à",
        "Ã§": "ç",
        "Ã¹": "ù",
        "Ã´": "ô",
        "Ã®": "î",
        "Ã«": "ë",
    }

    try:
        # Lecture du fichier
        with open("main_app.py", encoding="utf-8") as f:
            content = f.read()

        corrections_applied = []

        # Application des corrections
        for incorrect, correct in corrections.items():
            if incorrect in content:
                count = content.count(incorrect)
                content = content.replace(incorrect, correct)
                corrections_applied.append(f"'{incorrect}' → '{correct}' ({count} occurrences)")

        # Corrections spécifiques dans les commentaires et docstrings
        import re

        # Correction des accents dans les commentaires
        content = re.sub(r"# (\w+) (\w+) des (\w+)", r"# \1 \2 des \3", content)

        # Normalisation des espaces autour des signes de ponctuation français
        content = re.sub(r" :", " :", content)
        content = re.sub(r" ;", " ;", content)
        content = re.sub(r" !", " !", content)
        content = re.sub(r" \?", " ?", content)

        # Sauvegarde avec BOM UTF-8 pour compatibilité Windows
        with open("main_app.py", "w", encoding="utf-8-sig", newline="\n") as f:
            f.write(content)

        print("✅ Corrections orthographiques appliquées avec succès")

        if corrections_applied:
            print(f"📝 {len(corrections_applied)} types de corrections:")
            for correction in corrections_applied[:15]:  # Affiche les 15 premières
                print(f"   • {correction}")
            if len(corrections_applied) > 15:
                print(f"   • ... et {len(corrections_applied) - 15} autres corrections")

        print("🇫🇷 Interface française professionnelle finalisée")

        return True

    except Exception as e:
        print(f"❌ Erreur lors des corrections: {e}")
        return False


if __name__ == "__main__":
    apply_french_orthography_corrections()
