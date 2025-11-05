#!/usr/bin/env python3

"""

Test end-to-end du workflow : créer envoi → affichage → réception

"""


import sys

import os


sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


from src.data.local_repository import LocalRepository


def test_workflow_complet():
    """Test complet du workflow création → réception"""

    print("=== Test workflow complet ===")

    repo = LocalRepository("roma.db")  # Utiliser la base à la racine

    # 1. Créer un envoi de test

    envoi_data = {
        "ref": "TEST_WORKFLOW",
        "client": "Client Workflow",
        "type": "Test",
        "description": "Test workflow complet",
        "expediteur": "Test Sender",
        "destinataire": "Client Workflow",
        "adresse": "Test Address",
        "date_envoi": "2025-10-27",
        "qte_prevue": 100,
        "date_prevue": "2025-10-30",
        "poids_kg": 10,
        "transporteur": "Test Transport",
        "mode_transport": "Route",
        "cout_transport": 50,
    }

    try:

        print("📦 1. Création d'envoi...")

        envoi_id = repo.create_envoi(envoi_data)

        print(f"   ✅ Envoi créé avec ID: {envoi_id}")

        print("📋 2. Vérification affichage...")

        envois = repo.get_all_envois()

        found = False

        for e in envois:

            if (
                e["ref"] == "TEST_WORKFLOW"
            ):  # Chercher dans la colonne 'ref', pas 'reference'

                found = True

                print(
                    f"   ✅ Envoi trouvé: qte_prevue={e['qte_prevue']}, qte_recue={e['qte_recue']}, statut='{e.get('statut', 'N/A')}'"
                )

                break

        if not found:

            print("   ❌ Envoi non trouvé dans la liste")

            return False

        print("🚚 3. Test marquage réception...")

        success = repo.mark_received(envoi_id, 75, "Test Operator", "Test reception")

        if success:

            print("   ✅ Marquage réception réussi")

            # Vérifier l'état après réception

            envoi_updated = repo.get_envoi_by_id(envoi_id)

            if envoi_updated:

                print(
                    f"   📊 Après réception: qte_recue={envoi_updated.get('qte_recue')}, ecart={envoi_updated.get('ecart')}"
                )

                print(f"   📋 Statut calculé: {envoi_updated.get('statut', 'N/A')}")

            else:

                print("   ⚠️  Impossible de récupérer l'envoi après réception")

        else:

            print("   ❌ Échec du marquage réception")

            return False

        print("🗑️  4. Nettoyage...")

        # Optionnel : supprimer l'envoi de test

        # repo.delete_envoi(envoi_id)

        print("\n🎉 Test workflow complet : SUCCÈS")

        return True

    except Exception as e:

        print(f"❌ Erreur dans le test: {e}")

        return False


if __name__ == "__main__":

    test_workflow_complet()
