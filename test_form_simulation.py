import sys


# Ajouter le répertoire courant au path
sys.path.insert(0, ".")

from src.data.local_repository import LocalRepository


# Simuler exactement ce que fait le formulaire dans main_app.py ligne 11439
def simulate_form_creation():
    """Simule la création d'envoi comme dans le vrai formulaire"""

    # Valeurs comme dans le formulaire réel
    type_envoi = "Palette"  # Sélection combo
    reference = "REF-FORM-456"  # Champ référence
    description = "Envoi créé via formulaire simulé"
    exp = "Expéditeur Test"
    dest = "Destinataire Test"
    qprev_text = "25"  # Quantité prévue

    # Construction du payload EXACTEMENT comme dans main_app.py
    payload = {
        "type": type_envoi,  # Ligne 11439: "type": type_envoi
        "reference": reference,
        "description": description,
        "expediteur": exp,
        "destinataire": dest,
        "quantite_prevue": float(qprev_text),
        "statut": "En préparation",  # Statut par défaut
    }

    print("=== SIMULATION FORMULAIRE ===")
    print("Payload envoyé:")
    for key, value in payload.items():
        print(f"  {key}: {value}")

    # Créer le repository et l'envoi
    repo = LocalRepository()
    envoi_id = repo.create_envoi(payload)

    print(f"\n✅ Envoi créé avec ID: {envoi_id}")

    # Récupérer et afficher comme dans la table
    envois = repo.get_all_envois()
    if envois:
        last_envoi = envois[0]  # Le plus récent
        print("\n=== AFFICHAGE TABLE (comme dans main_app.py) ===")

        # Simulation exacte des lignes 2759-2762 de main_app.py
        table_row = [
            last_envoi.get("id", ""),
            last_envoi.get("type_envoi", ""),  # ← Ce qui était cassé
            last_envoi.get("reference", ""),
            last_envoi.get("description", ""),
            last_envoi.get("expediteur", ""),
        ]

        headers = ["ID", "Type", "Référence", "Description", "Expéditeur"]

        print("Headers:", headers)
        print("Data   :", table_row)
        print()

        # Vérification
        if table_row[1]:  # Type non vide
            print("✅ SUCCÈS: Le champ 'Type' s'affiche correctement!")
        else:
            print("❌ ÉCHEC: Le champ 'Type' est encore vide")

        if table_row[2]:  # Référence non vide
            print("✅ SUCCÈS: Le champ 'Référence' s'affiche correctement!")
        else:
            print("❌ ÉCHEC: Le champ 'Référence' est vide")


if __name__ == "__main__":
    simulate_form_creation()
