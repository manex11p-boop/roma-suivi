#!/usr/bin/env python3

"""

Créer des envois de test pour tous les statuts

"""


import sys

import os


sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


from src.data.local_repository import LocalRepository


def create_test_envois():
    """Créer des envois pour tester tous les statuts"""

    print("=== Création d'envois de test ===")

    repo = LocalRepository()

    # Envoi "En attente" (aucune réception)

    envoi1 = {
        "ref": "TEST_ATTENTE",
        "client": "Client Test",
        "type": "Test",
        "description": "Test statut En attente",
        "expediteur": "Test Sender",
        "destinataire": "Client Test",
        "adresse": "Test Address",
        "date_envoi": "2025-10-27",
        "qte_prevue": 100,
        "date_prevue": "2025-10-30",
        "poids_kg": 10,
        "transporteur": "Test Transport",
        "mode_transport": "Route",
        "cout_transport": 50,
    }

    # Envoi "Conforme" (écart = 0)

    envoi2 = {
        "ref": "TEST_CONFORME",
        "client": "Client Test",
        "type": "Test",
        "description": "Test statut Conforme",
        "expediteur": "Test Sender",
        "destinataire": "Client Test",
        "adresse": "Test Address",
        "date_envoi": "2025-10-27",
        "qte_prevue": 50,
        "date_prevue": "2025-10-30",
        "poids_kg": 5,
        "transporteur": "Test Transport",
        "mode_transport": "Route",
        "cout_transport": 25,
    }

    try:

        # Créer les envois

        id1 = repo.create_envoi(envoi1)

        print(f"✅ Envoi 'En attente' créé: {id1}")

        id2 = repo.create_envoi(envoi2)

        print(f"✅ Envoi 'Conforme candidat' créé: {id2}")

        # Marquer le second comme parfaitement reçu (conforme)

        success = repo.mark_received(id2, 50, "Test Operator", "Réception conforme")

        if success:

            print(f"✅ Envoi {id2} marqué conforme (50/50)")

        print("\n🎯 Vérification des nouveaux statuts...")

        # Vérifier les statuts

        envois = repo.get_all_envois()

        for envoi in envois:

            if envoi["reference"] in ["TEST_ATTENTE", "TEST_CONFORME"]:

                qte_prev = float(envoi.get("qte_prevue", 0))

                qte_rec = float(envoi.get("qte_recue", 0))

                ecart = float(envoi.get("ecart", 0))

                if qte_rec == 0:

                    status = "En attente"

                elif ecart == 0:

                    status = "Conforme"

                elif ecart < 0:

                    status = "En retard"

                else:

                    status = "Action requise"

                emoji = {
                    "En attente": "🟡",
                    "Conforme": "🟢",
                    "En retard": "🔴",
                    "Action requise": "🟠",
                }

                print(
                    f"   {emoji[status]} {envoi['reference']}: {status} (Prév: {qte_prev}, Reç: {qte_rec}, Écart: {ecart})"
                )

        return True

    except Exception as e:

        print(f"❌ Erreur: {e}")

        return False


if __name__ == "__main__":

    create_test_envois()
