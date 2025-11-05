#!/usr/bin/env python3

"""

Test de création d'envoi via le LocalRepository

"""


from src.data.local_repository import LocalRepository


def test_create_envoi():
    """Test la création d'un envoi"""

    repo = LocalRepository()

    # Données de test

    test_data = {
        "ref": "TEST-2025-001",
        "client": "Client Test ROMA",
        "type": "Colis Express",
        "description": "Test de création via Repository",
        "expediteur": "ROMA Logistics",
        "destinataire": "Client Test",
        "adresse": "123 Rue du Test, Paris",
        "date_envoi": "2025-01-15",
        "qte_prevue": 10,
        "transporteur": "DHL",
        "mode_transport": "Routier",
        "poids_kg": 25.5,
        "cout_transport": 150.0,
    }

    # Créer l'envoi

    print("=== Test création d'envoi ===")

    envoi_id = repo.create_envoi(test_data)

    print(f"Envoi créé avec l'ID: {envoi_id}")

    # Récupérer tous les envois

    print("\n=== Liste des envois ===")

    envois = repo.get_all_envois()

    for i, envoi in enumerate(envois, 1):

        print(f"{i}. {envoi['id']} - {envoi['description']} - {envoi['statut']}")

    # Test de statistiques

    print("\n=== Statistiques ===")

    stats = repo.get_statistics()

    print(f"Total envois: {stats['total_envois']}")

    print(f"Par statut: {stats['par_statut']}")

    return envoi_id


if __name__ == "__main__":

    test_create_envoi()
