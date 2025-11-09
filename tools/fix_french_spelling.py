# fix_french_spelling.py

"""

Outil de correction automatique des fautes d'orthographe française dans l'interface utilisateur.

Corrige à la fois le mojibake et les fautes d'orthographe courantes.

"""

import os
import sys


sys.path.append(os.path.dirname(os.path.dirname(__file__)))


import re

from ui_text import fix_mojibake


# Dictionnaire de correction orthographique française spécifique au domaine logistique

FRENCH_CORRECTIONS = {
    # Correction des mots techniques logistiques
    "expéditeur": "expéditeur",
    "réceptionnaire": "réceptionnaire",
    "transporteur": "transporteur",
    "destinataire": "destinataire",
    # Correction des termes d'interface
    "connexion": "connexion",
    "se connecter": "se connecter",
    "identifiant": "identifiant",
    "mot de passe": "mot de passe",
    "se souvenir": "se souvenir",
    "sauvegarder": "sauvegarder",
    "modifier": "modifier",
    "supprimer": "supprimer",
    "rechercher": "rechercher",
    "filtrer": "filtrer",
    "exporter": "exporter",
    "importer": "importer",
    # Termes spécifiques envois
    "créer un envoi": "créer un envoi",
    "suivi des envois": "suivi des envois",
    "tableau de bord": "tableau de bord",
    "statistiques": "statistiques",
    "utilisateurs": "utilisateurs",
    "réception": "réception",
    "quantité prévue": "quantité prévue",
    "quantité reçue": "quantité reçue",
    "état réception": "état réception",
    "commentaire réception": "commentaire réception",
    "date prévue": "date prévue",
    "date réception": "date réception",
    "coût transport": "coût transport",
    # États et statuts
    "en attente": "en attente",
    "action requise": "action requise",
    "conforme": "conforme",
    "non-conforme": "non-conforme",
    "incomplet": "incomplet",
    "endommagé": "endommagé",
    "refusé": "refusé",
    "expédié": "expédié",
    "livré": "livré",
    "en cours": "en cours",
    "annulé": "annulé",
    # Termes généraux
    "activité": "activité",
    "référence": "référence",
    "description": "description",
    "adresse": "adresse",
    "délai": "délai",
    "écart": "écart",
    "poids": "poids",
    "mode": "mode",
    "route": "route",
    # Corrections mojibake les plus fréquentes (en plus de ui_text.py)
    "Expà©diteur": "Expéditeur",
    "Rà©ceptionnaire": "Réceptionnaire",
    "Destinataire": "Destinataire",
    "Crà©er": "Créer",
    "Quantità© prà©vue": "Quantité prévue",
    "Quantità© reà§ue": "Quantité reçue",
    "Qtà© prà©vue": "Qté prévue",
    "Qtà© reà§ue": "Qté reçue",
    "à‰cart": "Écart",
    "à‰tat rà©ception": "État réception",
    "Commentaire rà©ception": "Commentaire réception",
    "Date prà©vue": "Date prévue",
    "Date rà©ception": "Date réception",
    "Dà©lai": "Délai",
    "Coà»t transport": "Coût transport",
    "Endommagà©": "Endommagé",
    "Refusà©": "Refusé",
    "accà¨s": "accès",
    "sà©curisà©": "sécurisé",
    "oeil": "œil",
}


# Corrections UI spécifiques visibles dans les captures d'écran

UI_SPECIFIC_CORRECTIONS = {
    # Titre de l'application
    "Connexion E² Logistics": "Connexion E³ Logistics",
    "Gestion des Envois": "Gestion des Envois",
    # Champs de connexion
    "Identifiant": "Identifiant",
    "Mot de passe": "Mot de passe",
    "Se souvenir de moi": "Se souvenir de moi",
    "Se connecter": "Se connecter",
    # Navigation principale
    "Tableau de bord": "Tableau de bord",
    "Créer un envoi": "Créer un envoi",
    "Suivi des envois": "Suivi des envois",
    "Statistiques": "Statistiques",
    "Utilisateurs": "Utilisateurs",
    # Boutons d'action
    "Rechercher": "Rechercher",
    "Marquer reçu": "Marquer reçu",
    "Modifier": "Modifier",
    "Supprimer": "Supprimer",
    "Export CSV": "Export CSV",
    "Export PDF": "Export PDF",
    "Vérifier retards": "Vérifier retards",
    "Sauvegarder l'envoi": "Sauvegarder l'envoi",
    # Statistiques dashboard
    "Total": "Total",
    "En cours": "En cours",
    "Conforme": "Conforme",
    "En retard": "En retard",
    "Action requise": "Action requise",
    "Coût total": "Coût total",
    "USD $": "USD $",
    # Formulaire création envoi
    "Type de matériel": "Type de matériel",
    "Pièces": "Pièces",
    "Description": "Description",
    "Référence": "Référence",
    "Quantité prévue": "Quantité prévue",
    "Expéditeur": "Expéditeur",
    "Destinataire": "Destinataire",
    "Adresse": "Adresse",
    "Délai estimé": "Délai estimé",
    "Jours": "Jours",
    "Heures": "Heures",
    "Poids (kg)": "Poids (kg)",
    "Transporteur": "Transporteur",
    "Mode de transport": "Mode de transport",
    "Route": "Route",
    "Coût transport (USD $)": "Coût transport (USD $)",
}


def fix_string(text):
    """Corrige une chaîne de texte en appliquant mojibake fix + corrections orthographiques"""

    if not isinstance(text, str):

        return text

    # 1. Correction mojibake d'abord

    corrected = fix_mojibake(text)

    # 2. Corrections orthographiques spécifiques

    for incorrect, correct in FRENCH_CORRECTIONS.items():

        # Correction insensible à la casse mais préservant la casse originale

        pattern = re.compile(re.escape(incorrect), re.IGNORECASE)

        corrected = pattern.sub(correct, corrected)

    # 3. Corrections UI spécifiques (exactes)

    for incorrect, correct in UI_SPECIFIC_CORRECTIONS.items():

        corrected = corrected.replace(incorrect, correct)

    return corrected


def fix_file(filepath):
    """Corrige toutes les chaînes françaises dans un fichier Python"""

    try:

        with open(filepath, encoding="utf-8") as f:

            content = f.read()

        original_content = content

        # Patterns pour identifier les chaînes de texte françaises

        patterns = [
            # Chaînes entre guillemets simples/doubles avec accents français
            r'(["\'])([^"\']*[àâäáéèêëïîíóòôöúùûüç][^"\']*)\1',
            # setWindowTitle, setText, setPlaceholderText etc.
            r'(set(?:Window)?Title\s*\(\s*["\'])([^"\']+)(["\'])',
            r'(setText\s*\(\s*["\'])([^"\']+)(["\'])',
            r'(setPlaceholderText\s*\(\s*["\'])([^"\']+)(["\'])',
            # Commentaires français
            r'(#\s*)([^"\n]*[àâäáéèêëïîíóòôöúùûüç][^\n]*)',
            r'("""[^"]*[àâäáéèêëïîíóòôöúùûüç][^"]*""")',
            # Messages de logging
            r'(logging\.\w+\s*\(\s*[f]?["\'])([^"\']+)(["\'])',
        ]

        for pattern in patterns:

            def replace_match(match):

                if len(match.groups()) == 3:

                    return match.group(1) + fix_string(match.group(2)) + match.group(3)

                elif len(match.groups()) == 2:

                    return match.group(1) + fix_string(match.group(2))

                else:

                    return fix_string(match.group(0))

            content = re.sub(pattern, replace_match, content)

        # Sauvegarder seulement si des changements ont été faits

        if content != original_content:

            with open(filepath, "w", encoding="utf-8") as f:

                f.write(content)

            return True

        return False

    except Exception as e:

        print(f"Erreur correction {filepath}: {e}")

        return False


def main():
    """Corrige l'orthographe française dans les fichiers principaux"""

    files_to_fix = ["main_app.py", "gestion.py", "status_service.py", "ui_text.py"]

    corrected_files = []

    for filename in files_to_fix:

        if os.path.exists(filename):

            print(f"Correction orthographique: {filename}...")

            if fix_file(filename):

                corrected_files.append(filename)

                print(f"✅ {filename} corrigé")

            else:

                print(f"ℹ️ {filename} déjà correct")

        else:

            print(f"❌ {filename} non trouvé")

    if corrected_files:

        print(f"\n🎯 Correction terminée : {len(corrected_files)} fichier(s) mis à jour")

        print("Fichiers corrigés:", ", ".join(corrected_files))

    else:

        print("\n✅ Aucune correction nécessaire")


if __name__ == "__main__":

    main()
