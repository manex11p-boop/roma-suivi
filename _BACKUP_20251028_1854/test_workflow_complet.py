#!/usr/bin/env python3

"""

Test complet de l'intégration SQLite + UI

"""


from src.data.local_repository import LocalRepository


def test_complete_workflow():
    """Test le workflow complet : création → lecture → mise à jour → réception"""

    repo = LocalRepository()

    print("=== 🚀 TEST WORKFLOW COMPLET ===\n")

    # 1. CRÉATION

    print("1️⃣ CRÉATION D'ENVOI")

    test_data = {
        "ref": "WORKFLOW-TEST-001",
        "client": "ACME Corp",
        "type": "Palette",
        "description": "Test workflow complet",
        "expediteur": "ROMA Warehouse",
        "destinataire": "ACME Corp Reception",
        "adresse": "456 Boulevard du Commerce, Lyon",
        "date_envoi": "2025-01-20",
        "qte_prevue": 50,
        "transporteur": "Chronopost",
        "mode_transport": "Routier Express",
        "poids_kg": 75.0,
        "cout_transport": 245.50,
    }

    envoi_id = repo.create_envoi(test_data)

    print(f"   ✅ Envoi créé: {envoi_id}")

    # 2. LECTURE

    print("\n2️⃣ LECTURE DES ENVOIS")

    envois = repo.get_all_envois()

    workflow_envoi = None

    for envoi in envois:

        if envoi["id"] == envoi_id:

            workflow_envoi = envoi

            break

    if workflow_envoi:

        print(f"   ✅ Envoi trouvé: {workflow_envoi['ref']}")

        print(f"   📦 Description: {workflow_envoi['description']}")

        print(f"   📍 Statut: {workflow_envoi['statut']}")

        print(f"   📊 Qté prévue: {workflow_envoi['qte_prevue']}")

    else:

        print("   ❌ Envoi non trouvé")

        return False

    # 3. MISE À JOUR

    print("\n3️⃣ MISE À JOUR")

    updates = {
        "statut": "En transit",
        "transporteur": "Chronopost Express",
        "date_prevue": "2025-01-22",
    }

    success = repo.update_envoi(envoi_id, updates)

    if success:

        print("   ✅ Mise à jour réussie")

        # Vérifier la mise à jour

        envoi_updated = repo.get_envoi_by_id(envoi_id)

        if envoi_updated:

            print(f"   📍 Nouveau statut: {envoi_updated['statut']}")

            print(f"   🚛 Nouveau transporteur: {envoi_updated['transporteur']}")

    else:

        print("   ❌ Échec mise à jour")

    # 4. MARQUAGE RÉCEPTION

    print("\n4️⃣ MARQUAGE RÉCEPTION")

    success = repo.mark_received(
        envoi_id,
        qte_recue=48,  # 2 unités manquantes
        receptionnaire="Jean Dupont",
        commentaire="2 cartons endommagés",
    )

    if success:

        print("   ✅ Réception marquée")

        # Vérifier la réception

        envoi_received = repo.get_envoi_by_id(envoi_id)

        if envoi_received:

            print(f"   📦 Qté reçue: {envoi_received['qte_recue']}")

            print(f"   📊 Écart: {envoi_received['ecart']}")

            print(f"   👤 Réceptionnaire: {envoi_received['receptionnaire']}")

            print(f"   📝 Commentaire: {envoi_received['commentaire_reception']}")

            print(f"   📍 Statut final: {envoi_received['statut']}")

    else:

        print("   ❌ Échec marquage réception")

    # 5. STATISTIQUES FINALES

    print("\n5️⃣ STATISTIQUES FINALES")

    stats = repo.get_statistics()

    print(f"   📊 Total envois: {stats['total_envois']}")

    print(f"   📈 Par statut: {stats['par_statut']}")

    print(f"   ⏳ En attente: {stats['en_attente']}")

    print(f"   🎯 Livrés récents: {stats['livraisons_recent']}")

    print("\n🎉 WORKFLOW TERMINÉ AVEC SUCCÈS!")

    print(f"🔑 ID de l'envoi test: {envoi_id}")

    return True


if __name__ == "__main__":

    test_complete_workflow()
