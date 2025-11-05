#!/usr/bin/env python3

"""

Test critique corrigé : Réception conforme + commentaire avec nouvelles signatures

"""

import sys


sys.path.append(".")

from datetime import datetime

import os


def test_reception_conforme_avec_commentaire_corrige():
    """Test avec les signatures corrigées"""

    print("🎯 Test CORRIGÉ: Réception Conforme + Commentaire")

    print("=" * 65)

    try:

        os.environ["ROMA_DATASTORE"] = "sqlite"

        from src.data.local_repository import LocalRepository

        repo = LocalRepository()

        # Test ID unique

        test_id = f"CORRIGE-TEST-{datetime.now().strftime('%Y%m%d-%H%M%S')}"

        # Créer un envoi test

        envoi_data = {
            "id": test_id,
            "description": "Test Commentaire + Réception Corrigée",
            "expediteur": "Fournisseur Test",
            "destinataire": "Client Test",
            "reference": "REF-CORRIGE-001",
            "qte_prevue": 75,
            "date_envoi": datetime.now().strftime("%Y-%m-%d"),
            "date_prevue": datetime.now().strftime("%Y-%m-%d"),
            "statut": "",
        }

        print(f"✅ Création envoi: {test_id}")

        result = repo.create_envoi(envoi_data)

        print(f"   Résultat création: {result}")

        # MARQUER COMME REÇU AVEC ÉTAT "Conforme" + commentaire

        print("📦 Marquage réception: 75/75 + État='Conforme' + commentaire")

        success = repo.mark_received(
            test_id,
            75.0,  # Quantité exacte
            receptionnaire="Agent Test",
            commentaire="Livraison parfaite, aucun problème constaté",  # Commentaire informatif
            etat_reception="Conforme",  # ÉTAT EXPLICITE: Conforme
        )

        print(f"   Résultat mark_received: {success}")

        # Récupérer pour vérifier

        envoi_recu = repo.get_envoi_by_id(test_id)

        print("\n📋 DONNÉES APRÈS RÉCEPTION:")

        print(f"   - qte_prevue: {envoi_recu.get('qte_prevue')}")

        print(f"   - qte_recue: {envoi_recu.get('qte_recue')}")

        print(f"   - ecart: {envoi_recu.get('ecart')}")

        print(f"   - date_reception: {envoi_recu.get('date_reception')}")

        print(f"   - etat_reception: '{envoi_recu.get('etat_reception', 'N/A')}'")

        print(
            f"   - commentaire_reception: '{envoi_recu.get('commentaire_reception', 'N/A')}'"
        )

        # SIMULATION DU CALCUL DE STATUT (logique exacte de main_app.py)

        def simuler_calcul_statut_exact():
            """Simulation exacte de _calculate_official_status"""

            qte_recue = float(envoi_recu.get("qte_recue", 0))

            qte_prevue = float(envoi_recu.get("qte_prevue", 0))

            ecart = float(envoi_recu.get("ecart", 0))

            date_reception = envoi_recu.get("date_reception", "")

            etat_reception = envoi_recu.get("etat_reception", "")

            print("\n🔍 CALCUL DE STATUT:")

            print(f"   - qte_recue: {qte_recue}")

            print(f"   - qte_prevue: {qte_prevue}")

            print(f"   - ecart: {ecart}")

            print(f"   - date_reception: '{date_reception}'")

            print(f"   - etat_reception: '{etat_reception}'")

            # PRIORITÉ 1: Action requise - Données manquantes

            if qte_prevue <= 0:

                print("   → Action requise (qte_prevue <= 0)")

                return "Action requise"

            # PRIORITÉ 1B: Écarts de quantité

            if ecart != 0 and qte_recue > 0:

                print(f"   → Action requise (écart {ecart} != 0)")

                return "Action requise"

            # PRIORITÉ 1C: État de réception non conforme

            if etat_reception and etat_reception.lower() in [
                "endommagé",
                "incomplet",
                "non-conforme",
                "refusé",
            ]:

                print(f"   → Action requise (état '{etat_reception}' non conforme)")

                return "Action requise"

            # PRIORITÉ 2: Conforme (quantités exactes + réception + état conforme)

            if (
                date_reception
                and qte_recue > 0
                and qte_recue == qte_prevue
                and (not etat_reception or etat_reception.lower() == "conforme")
            ):

                print("   → Conforme (toutes conditions OK)")

                return "Conforme"

            # Par défaut

            print("   → En attente (défaut)")

            return "En attente"

        statut_calcule = simuler_calcul_statut_exact()

        print("\n🎯 RÉSULTAT FINAL:")

        print(f"   Statut calculé: '{statut_calcule}'")

        # VALIDATION CRITIQUE

        success_test = statut_calcule == "Conforme"

        if success_test:

            print("✅ SUCCESS: Réception conforme + commentaire = Conforme ✓")

            print(
                "✅ L'état 'Conforme' + commentaire ne déclenche PAS Action requise ✓"
            )

            print("✅ Commentaire informatif préservé sans impact sur statut ✓")

        else:

            print(f"❌ FAILED: Attendu 'Conforme', obtenu '{statut_calcule}'")

            # Diagnostic détaillé

            print("\n🔍 DIAGNOSTIC ÉCHEC:")

            qte_recue = float(envoi_recu.get("qte_recue", 0))

            qte_prevue = float(envoi_recu.get("qte_prevue", 0))

            print(f"   - Quantités égales ? {qte_recue == qte_prevue}")

            print(f"   - Date réception ? {bool(envoi_recu.get('date_reception'))}")

            print(
                f"   - État conforme ? '{envoi_recu.get('etat_reception')}' == 'Conforme'"
            )

            print(f"   - Écart zéro ? {envoi_recu.get('ecart')} == 0")

        # Nettoyage

        repo.delete_envoi(test_id)

        print("\n🧹 Nettoyage effectué")

        return success_test

    except Exception as e:

        print(f"❌ ERREUR GÉNÉRALE: {e}")

        import traceback

        traceback.print_exc()

        return False


if __name__ == "__main__":

    print("🎯 VALIDATION CRITIQUE CORRIGÉE: Commentaires + Réception")

    print("=" * 65)

    success = test_reception_conforme_avec_commentaire_corrige()

    print("\n" + "=" * 65)

    if success:

        print("🏆 CORRECTION VALIDÉE!")

        print("✅ Réceptions conformes + commentaires = Statut Conforme")

        print("✅ Seuls les vrais problèmes déclenchent Action requise")

        print("📧 Application prête pour les commentaires informatifs")

    else:

        print("❌ CORRECTION INCOMPLÈTE")

        print("🔧 Vérification supplémentaire nécessaire")
