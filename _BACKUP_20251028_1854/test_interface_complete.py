#!/usr/bin/env python3

"""

Test complet de l'interface SQLiteAdapter mark_received

"""


import sys

import os


sys.path.append(os.path.abspath("."))


from src.data.local_repository import LocalRepository


def test_adapter_interface():
    """Test l'interface complète de l'adapter"""

    print("=== 🧪 TEST INTERFACE SQLITEADAPTER ===\n")

    # Test direct du repository

    repo = LocalRepository()

    # 1. Créer un nouvel envoi pour le test

    print("1️⃣ CRÉATION D'ENVOI")

    test_data = {
        "ref": "TEST-RECEPTION-001",
        "client": "Test Client Reception",
        "type": "Test Package",
        "description": "Test de la fonction marquer reçu",
        "expediteur": "Test Sender",
        "destinataire": "Test Recipient",
        "qte_prevue": 100,
        "statut": "En transit",
    }

    envoi_id = repo.create_envoi(test_data)

    print(f"   ✅ Envoi créé: {envoi_id}")

    # 2. Vérifier l'envoi créé

    envoi = repo.get_envoi_by_id(envoi_id)

    print(f"   📦 Qté prévue: {envoi['qte_prevue']}")

    print(f"   📍 Statut initial: {envoi['statut']}")

    print(f"   📊 Qté reçue initiale: {envoi.get('qte_recue', 'N/A')}")

    # 3. Test marquage réception partielle

    print("\n2️⃣ MARQUAGE RÉCEPTION PARTIELLE")

    success = repo.mark_received(
        envoi_id,
        qte_recue=75,  # Réception partielle
        receptionnaire="Réceptionnaire Test",
        commentaire="Réception partielle - 25 unités manquantes",
    )

    if success:

        print("   ✅ Marquage réception réussi")

        envoi_recu = repo.get_envoi_by_id(envoi_id)

        print(f"   📦 Qté reçue: {envoi_recu['qte_recue']}")

        print(f"   📊 Écart: {envoi_recu.get('ecart', 'N/A')}")

        print(f"   📍 Nouveau statut: {envoi_recu['statut']}")

        print(f"   👤 Réceptionnaire: {envoi_recu['receptionnaire']}")

        print(f"   📅 Date réception: {envoi_recu['date_reception']}")

        print(f"   💬 Commentaire: {envoi_recu['commentaire_reception']}")

    else:

        print("   ❌ Échec marquage réception")

        return False

    # 4. Test statistiques après réception

    print("\n3️⃣ STATISTIQUES APRÈS RÉCEPTION")

    stats = repo.get_statistics()

    print(f"   📊 Total envois: {stats['total_envois']}")

    print(f"   📈 Par statut: {stats['par_statut']}")

    print(f"   🎯 Livraisons récentes: {stats['livraisons_recent']}")

    print("\n🎉 TEST COMPLET RÉUSSI!")

    print(f"🔑 ID de l'envoi test: {envoi_id}")

    return True


if __name__ == "__main__":

    test_adapter_interface()
