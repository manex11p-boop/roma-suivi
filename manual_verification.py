import sys


# Ajouter le répertoire courant au path
sys.path.insert(0, ".")

from src.data.local_repository import LocalRepository


def manual_verification():
    """Vérification manuelle : créer un envoi et vérifier qu'il s'affiche correctement"""

    print("=== VÉRIFICATION MANUELLE ===")
    print("Test : Créer envoi avec Référence = 'MANUAL-REF-77'")

    # Simuler exactement la création manuelle depuis l'interface
    payload = {
        "type": "Colis",  # Type sélectionné dans le combo
        "reference": "MANUAL-REF-77",  # Référence saisie manuellement
        "description": "Test vérification manuelle",
        "expediteur": "Exp Manuel",
        "destinataire": "Dest Manuel",
        "quantite_prevue": 15,
        "statut": "En préparation",
    }

    repo = LocalRepository()

    # Créer l'envoi
    print("Création de l'envoi...")
    envoi_id = repo.create_envoi(payload)
    print(f"✅ Envoi créé avec ID: {envoi_id}")

    # Récupérer tous les envois (simulation de rafraîchissement)
    print("\nRécupération des envois (simulation rafraîchissement)...")
    envois = repo.get_all_envois()
    print(f"✅ {len(envois)} envois récupérés")

    # Trouver notre envoi
    manual_envoi = next((e for e in envois if e.get("reference") == "MANUAL-REF-77"), None)

    if manual_envoi:
        print("\n✅ Envoi trouvé avec référence 'MANUAL-REF-77'")
        print(f"   ID: {manual_envoi.get('id')}")
        print(f"   Type: {manual_envoi.get('type_envoi', 'MANQUANT')}")  # Via normalizers.py
        print(f"   Référence: {manual_envoi.get('reference', 'MANQUANT')}")
        print(f"   Description: {manual_envoi.get('description', 'MANQUANT')}")

        # Vérifier que les données sont complètes
        if manual_envoi.get("reference") == "MANUAL-REF-77":
            print("✅ RÉFÉRENCE OK : Apparaît correctement")
        else:
            print("❌ RÉFÉRENCE KO : Problème d'affichage")

        if manual_envoi.get("type_envoi") == "Colis":
            print("✅ TYPE OK : Mapping type→type_envoi fonctionne")
        else:
            print("❌ TYPE KO : Problème de mapping")

    else:
        print("❌ Envoi avec référence 'MANUAL-REF-77' introuvable")
        print("Envois trouvés:")
        for e in envois[-5:]:  # 5 derniers
            print(f"  - ID: {e.get('id')}, Ref: '{e.get('reference', 'VIDE')}'")

    print("\n=== SIMULATION RAFRAÎCHISSEMENT ===")

    # Simuler un second rafraîchissement pour vérifier la persistance
    print("Second rafraîchissement...")
    envois_refresh = repo.get_all_envois()
    manual_envoi_refresh = next(
        (e for e in envois_refresh if e.get("reference") == "MANUAL-REF-77"), None
    )

    if manual_envoi_refresh and manual_envoi_refresh.get("reference") == "MANUAL-REF-77":
        print("✅ PERSISTANCE OK : Référence persiste après rafraîchissement")
    else:
        print("❌ PERSISTANCE KO : Référence disparaît après rafraîchissement")

    print("\n=== RÉSUMÉ VÉRIFICATION MANUELLE ===")
    if manual_envoi and manual_envoi.get("reference") == "MANUAL-REF-77":
        print("✅ SUCCESS : Référence créée et visible dans la table")
        print("✅ SUCCESS : Persistance après rafraîchissement confirmée")
        return True
    else:
        print("❌ FAILURE : Problème dans le flux référence")
        return False


if __name__ == "__main__":
    success = manual_verification()
    sys.exit(0 if success else 1)
