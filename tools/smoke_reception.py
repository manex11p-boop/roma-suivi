#!/usr/bin/env python3

"""

Test de marquage de réception via le LocalRepository

"""


import sys

import os


# Ajouter le répertoire parent au path pour importer src

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


from src.data.local_repository import LocalRepository


def test_mark_received():
    """Test le marquage de réception d'un envoi"""

    repo = LocalRepository()

    # Récupérer les envois existants

    envois = repo.get_all_envois()

    if not envois:

        print("❌ Aucun envoi trouvé pour tester")

        return False

    # Prendre le premier envoi

    envoi = envois[0]

    eid = envoi["id"]

    print("=== Test marquage réception ===")

    print(f"Envoi ID: {eid}")

    print(f"Avant - Statut: {envoi.get('statut')}")

    print(f"Avant - Qté prévue: {envoi.get('qte_prevue')}")

    print(f"Avant - Qté reçue: {envoi.get('qte_recue')}")

    print(f"Avant - Écart: {envoi.get('ecart')}")

    # Marquer comme reçu avec une quantité

    qte_recue = 5

    success = repo.mark_received(eid, qte_recue, "Test Operator", "Test de réception")

    if success:

        print("✅ Marquage réception réussi")

        # Vérifier les changements

        envoi_updated = repo.get_envoi_by_id(eid)

        if envoi_updated:

            print(f"Après - Statut: {envoi_updated.get('statut')}")

            print(f"Après - Qté reçue: {envoi_updated.get('qte_recue')}")

            print(f"Après - Écart: {envoi_updated.get('ecart')}")

            print(f"Après - Réceptionnaire: {envoi_updated.get('receptionnaire')}")

            print(f"Après - Date réception: {envoi_updated.get('date_reception')}")

            print(f"Après - Commentaire: {envoi_updated.get('commentaire_reception')}")

        return True

    else:

        print("❌ Échec du marquage réception")

        return False


if __name__ == "__main__":

    test_mark_received()
