# fix_orthography_complete.py
"""
Agent de Codage Principal - Correction complète de l'orthographe française
"""
import re


def fix_dictionary_syntax(content):
    """Corrige la syntaxe du dictionnaire variants malformé"""

    # Pattern pour trouver le dictionnaire variants

    # Dictionnaire correct avec orthographe française standardisée
    correct_variants = """        variants = {
            "Quantité Prévue": [
                "Quantité prévue", "Quantité Prévue", "Qté prévue", "Qté Prévue",
                "quantite_prevue", "qte_prevue", "qprev"
            ],
            "Quantité Réceptionnée": [
                "Quantité réceptionnée", "Quantité Réceptionnée", "Qté reçue", "Qté Reçue",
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
                "Commentaire Réception", "comment_receipt"
            ],
            "Admin Override": [
                "admin_override", "Admin Override", "override admin", "override_admin"
            ]
        }

        """

    # Recherche du début et fin du dictionnaire
    import re

    # Pattern pour matcher tout le dictionnaire corrompu
    dict_pattern = r"(\s+variants\s*=\s*{.*?}\s*)(\s+if\s+column_name\s+in\s+variants:)"

    match = re.search(dict_pattern, content, re.DOTALL)
    if match:
        content = content[: match.start(1)] + correct_variants + content[match.start(2) :]

    return content


def fix_ui_labels(content):
    """Corrige les libellés d'interface utilisateur"""

    ui_corrections = {
        # En-têtes de tableau (ajout de majuscules pour professionnalisme)
        '"Qté prévue"': '"Qté Prévue"',
        '"Qté reçue"': '"Qté Reçue"',
        '"quantité prévue"': '"Quantité Prévue"',
        '"quantité reçue"': '"Quantité Reçue"',
        '"état réception"': '"État Réception"',
        '"commentaire réception"': '"Commentaire Réception"',
        '"coût transport"': '"Coût Transport"',
        '"date prévue"': '"Date Prévue"',
        '"date réception"': '"Date Réception"',
        '"expéditeur"': '"Expéditeur"',
        '"destinataire"': '"Destinataire"',
        '"réceptionnaire"': '"Réceptionnaire"',
        '"transporteur"': '"Transporteur"',
        # Textes d'interface
        '"Créer un envoi"': '"Créer un Envoi"',
        '"Sauvegarder l\'envoi"': '"Sauvegarder l\'Envoi"',
        '"Modifier l\'envoi"': '"Modifier l\'Envoi"',
        '"Marquer reçu"': '"Marquer Reçu"',
        '"Vérifier retards"': '"Vérifier Retards"',
        # Placeholders
        'setPlaceholderText("quantité prévue")': 'setPlaceholderText("Quantité prévue")',
        'setPlaceholderText("quantité reçue")': 'setPlaceholderText("Quantité reçue")',
    }

    for incorrect, correct in ui_corrections.items():
        content = content.replace(incorrect, correct)

    return content


def fix_syntax_errors(content):
    """Corrige les erreurs de syntaxe communes"""

    # Guillemets dupliqués
    content = re.sub(r'""([",}])', r'"\1', content)
    content = re.sub(r'"([^"]*),\s*([^)]+)\)', r'"\1", \2)', content)

    # Autres erreurs communes
    corrections = [
        (r'{"en attente""', '{"en attente"'),
        (r'{"conforme""', '{"conforme"'),
        (r'{"action requise""', '{"action requise"'),
        (
            r'PROBLEM_ETATS_RECEPTION = {"Non-conforme"".*?"}',
            'PROBLEM_ETATS_RECEPTION = {"Non-conforme", "Incomplet", "Endommagé", "Refusé"}',
        ),
    ]

    for pattern, replacement in corrections:
        content = re.sub(pattern, replacement, content)

    return content


def main():
    """Fonction principale de correction"""
    filename = "main_app.py"

    try:
        with open(filename, encoding="utf-8") as f:
            content = f.read()

        print("🔧 Correction de la syntaxe du dictionnaire...")
        content = fix_dictionary_syntax(content)

        print("🔧 Correction des erreurs de syntaxe...")
        content = fix_syntax_errors(content)

        print("🔧 Correction des libellés UI...")
        content = fix_ui_labels(content)

        # Sauvegarde
        with open(filename, "w", encoding="utf-8") as f:
            f.write(content)

        print("✅ Correction orthographique terminée")
        return True

    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False


if __name__ == "__main__":
    main()
