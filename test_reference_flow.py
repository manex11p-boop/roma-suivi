import sys


# Ajouter le répertoire courant au path
sys.path.insert(0, ".")

from src.data.local_repository import LocalRepository


# Créer une instance du repository local
repo = LocalRepository()

# Tester la création d'un envoi avec référence
test_payload = {
    "type_envoi": "Colis",
    "reference": "TEST-REF-123",
    "description": "Test envoi avec référence",
    "expediteur": "Test Exp",
    "destinataire": "Test Dest",
    "statut": "En cours",
}

print("Création d'un envoi de test...")
result = repo.create_envoi(test_payload)
print(f"Résultat création: {result}")

# Récupérer tous les envois pour voir le résultat
print("\nRécupération des envois...")
envois = repo.get_all_envois()
print(f"Nombre d'envois: {len(envois)}")

if envois:
    print("\nDernier envoi créé:")
    last_envoi = envois[0]  # Le plus récent
    print(f"ID: {last_envoi.get('id', 'VIDE')}")
    print(f"Type: {last_envoi.get('type_envoi', 'VIDE')}")
    print(f"Reference: {last_envoi.get('reference', 'VIDE')}")
    print(f"Description: {last_envoi.get('description', 'VIDE')}")
    print(f"Statut: {last_envoi.get('statut', 'VIDE')}")
else:
    print("Aucun envoi trouvé")
