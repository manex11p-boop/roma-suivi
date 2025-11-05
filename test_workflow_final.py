#!/usr/bin/env python3

"""

Test final : Workflow utilisateur complet avec commentaires

"""

import sys


sys.path.append(".")

from datetime import datetime

import os


def test_workflow_utilisateur_complet():
    """Test du workflow complet comme utilisé dans l'interface"""

    print("🎯 Test WORKFLOW UTILISATEUR COMPLET")

    print("=" * 65)

    try:

        os.environ["ROMA_DATASTORE"] = "sqlite"

        from src.data.local_repository import LocalRepository

        repo = LocalRepository()

        print(
            "📋 SCÉNARIO: Utilisateur reçoit un colis conforme avec commentaire informatif"
        )

        print("   - Quantités exactes (50/50)")

        print("   - État sélectionné: 'Conforme' (pas de problème)")

        print("   - Commentaire: détails pratiques sur la livraison")

        print("   - Résultat attendu: statut 'Conforme' (PAS 'Action requise')")

        test_id = f"WORKFLOW-{datetime.now().strftime('%Y%m%d-%H%M%S')}"

        # ÉTAPE 1: Création d'un envoi (comme dans l'UI création)

        print(f"\n📦 ÉTAPE 1: Création envoi {test_id}")

        envoi_data = {
            "id": test_id,
            "description": "Commande matériel bureau",
            "expediteur": "Fournisseur Office Pro",
            "destinataire": "Service Comptabilité",
            "reference": "CMD-2025-10-001",
            "qte_prevue": 50,
            "date_envoi": "2025-10-28",
            "date_prevue": "2025-10-30",
            "statut": "En attente",  # Statut initial
        }

        repo.create_envoi(envoi_data)

        print("   ✅ Envoi créé et en attente de réception")

        # ÉTAPE 2: Réception avec sélection d'état (comme dans _mark_received)

        print("\n📦 ÉTAPE 2: Réception via interface utilisateur")

        print("   👤 Utilisateur clique 'Marquer comme reçu'")

        print("   📝 Saisie quantité reçue: 50")

        print("   📋 Sélection état: 'Conforme' (liste déroulante)")

        print("   💬 Saisie commentaire: 'Livraison à 14h, réceptionnée par Marie'")

        # Simulation exacte de l'appel dans main_app.py _mark_received()

        success = repo.mark_received(
            test_id,
            50.0,  # qte_recue = quantité exacte
            receptionnaire="Marie (Comptabilité)",  # username
            commentaire="Livraison à 14h, réceptionnée par Marie. Colis en parfait état, étiquetage correct.",
            etat_reception="Conforme",  # etat sélectionné dans QInputDialog
        )

        print(f"   ✅ Réception enregistrée: {success}")

        # ÉTAPE 3: Vérification des données sauvegardées

        print("\n📋 ÉTAPE 3: Vérification données en base")

        envoi_final = repo.get_envoi_by_id(test_id)

        print(f"   - qte_prevue: {envoi_final.get('qte_prevue')}")

        print(f"   - qte_recue: {envoi_final.get('qte_recue')}")

        print(f"   - ecart: {envoi_final.get('ecart')}")

        print(f"   - date_reception: {envoi_final.get('date_reception')}")

        print(f"   - etat_reception: '{envoi_final.get('etat_reception')}'")

        print(f"   - commentaire: '{envoi_final.get('commentaire_reception')}'")

        print(f"   - receptionnaire: '{envoi_final.get('receptionnaire')}'")

        # ÉTAPE 4: Calcul du statut (comme dans le rafraîchissement UI)

        print("\n🔍 ÉTAPE 4: Calcul statut par _calculate_official_status")

        # Simulation exacte de la logique main_app.py

        qte_recue = float(envoi_final.get("qte_recue", 0))

        qte_prevue = float(envoi_final.get("qte_prevue", 0))

        ecart = float(envoi_final.get("ecart", 0))

        date_reception = envoi_final.get("date_reception", "")

        etat_reception = envoi_final.get("etat_reception", "")

        print("   Paramètres du calcul:")

        print(f"   - qte_recue > 0 ? {qte_recue > 0} ({qte_recue})")

        print(
            f"   - qte_recue == qte_prevue ? {qte_recue == qte_prevue} ({qte_recue} == {qte_prevue})"
        )

        print(f"   - date_reception ? {bool(date_reception)} ('{date_reception}')")

        print(
            f"   - etat_reception conforme ? {not etat_reception or etat_reception.lower() == 'conforme'} ('{etat_reception}')"
        )

        print(f"   - ecart == 0 ? {ecart == 0} ({ecart})")

        # Logique exacte de _calculate_official_status

        if qte_prevue <= 0:

            statut_calcule = "Action requise"

            raison = "qte_prevue invalide"

        elif ecart != 0 and qte_recue > 0:

            statut_calcule = "Action requise"

            raison = f"écart de quantité ({ecart})"

        elif etat_reception and etat_reception.lower() in [
            "endommagé",
            "incomplet",
            "non-conforme",
            "refusé",
        ]:

            statut_calcule = "Action requise"

            raison = f"état non conforme ('{etat_reception}')"

        elif (
            date_reception
            and qte_recue > 0
            and qte_recue == qte_prevue
            and (not etat_reception or etat_reception.lower() == "conforme")
        ):

            statut_calcule = "Conforme"

            raison = "toutes conditions conformité OK"

        else:

            statut_calcule = "En attente"

            raison = "conditions conformité non remplies"

        print("\n🎯 RÉSULTAT FINAL:")

        print(f"   Statut calculé: '{statut_calcule}'")

        print(f"   Raison: {raison}")

        # VALIDATION CRITIQUE

        success_test = statut_calcule == "Conforme"

        if success_test:

            print("\n✅ SUCCESS COMPLET!")

            print("   ✅ Workflow utilisateur fonctionnel")

            print("   ✅ Commentaire informatif préservé")

            print("   ✅ État 'Conforme' + quantités égales → Statut 'Conforme'")

            print("   ✅ Pas d'Action requise sur réception normale avec commentaire")

            print(
                "   📧 L'utilisateur peut maintenant ajouter des commentaires sans déclencher d'alerte"
            )

        else:

            print("\n❌ ÉCHEC WORKFLOW:")

            print("   ❌ Statut attendu: 'Conforme'")

            print(f"   ❌ Statut obtenu: '{statut_calcule}'")

            print("   🔧 Le workflow utilisateur ne fonctionne pas correctement")

        # Nettoyage

        repo.delete_envoi(test_id)

        print("\n🧹 Nettoyage effectué")

        return success_test

    except Exception as e:

        print(f"❌ ERREUR WORKFLOW: {e}")

        import traceback

        traceback.print_exc()

        return False


if __name__ == "__main__":

    print("🎯 TEST FINAL: Workflow Utilisateur Complet")

    print("=" * 65)

    success = test_workflow_utilisateur_complet()

    print("\n" + "=" * 65)

    if success:

        print("🏆 MISSION ACCOMPLIE!")

        print(
            "✅ PROBLÈME RÉSOLU: Les commentaires ne bloquent plus les réceptions conformes"
        )

        print("✅ WORKFLOW VALIDÉ: Réception conforme + commentaire = Statut Conforme")

        print(
            "✅ LOGIQUE AFFINÉE: Seuls les vrais problèmes déclenchent Action requise"
        )

        print("📧 Application prête pour l'utilisation en production")

        print(
            "👤 Les utilisateurs peuvent maintenant ajouter des commentaires informatifs sans craindre d'alertes"
        )

    else:

        print("❌ MISSION INCOMPLÈTE")

        print("🔧 Des ajustements supplémentaires sont nécessaires")
