import logging
import sys


# Configuration du logging DEBUG
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("reference_debug.log", mode="w"),
    ],
)

# Ajouter le répertoire courant au path
sys.path.insert(0, ".")

from src.data.local_repository import LocalRepository


def test_reference_flow():
    """Test le flux référence avec logging DEBUG"""

    print("=== TEST FLUX RÉFÉRENCE AVEC LOGGING ===")

    # Créer un envoi avec référence
    payload = {
        "type": "Palette",
        "reference": "MANUAL-REF-77",
        "description": "Test logging référence",
        "expediteur": "Test Exp",
        "destinataire": "Test Dest",
        "quantite_prevue": 42,
        "statut": "En cours",
    }

    print("1. Création d'envoi avec référence 'MANUAL-REF-77'...")
    repo = LocalRepository()
    envoi_id = repo.create_envoi(payload)
    print(f"   ✅ Envoi créé: {envoi_id}")

    print("2. Récupération de la liste (avec logging)...")
    envois = repo.get_all_envois()
    print(f"   ✅ {len(envois)} envois récupérés")

    # Chercher notre envoi
    found_envoi = None
    for envoi in envois:
        if envoi.get("reference") == "MANUAL-REF-77":
            found_envoi = envoi
            break

    if found_envoi:
        print(f"   ✅ Envoi trouvé avec référence: '{found_envoi.get('reference')}'")
        print(f"   ✅ Type mappé: '{found_envoi.get('type_envoi', 'MISSING')}'")
        return True
    else:
        print("   ❌ Envoi avec référence 'MANUAL-REF-77' non trouvé")
        return False


if __name__ == "__main__":
    success = test_reference_flow()
    print("\nConsultez 'reference_debug.log' pour les logs détaillés.")
    sys.exit(0 if success else 1)
