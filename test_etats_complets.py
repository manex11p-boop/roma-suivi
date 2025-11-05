#!/usr/bin/env python3

"""

Test complet : tous les états de réception

"""

import sys


sys.path.append(".")

from datetime import datetime

import os


def test_tous_etats_reception():
    """Test de tous les états possibles de réception"""

    print("🎯 Test COMPLET: Tous les États de Réception")

    print("=" * 65)

    os.environ["ROMA_DATASTORE"] = "sqlite"

    from src.data.local_repository import LocalRepository

    repo = LocalRepository()

    # Scénarios de test avec états et résultats attendus

    scenarios = [
        ("Conforme", "Conforme", "✅ Réception parfaite"),
        ("Incomplet", "Action requise", "⚠️ Problème: incomplet"),
        ("Endommagé", "Action requise", "⚠️ Problème: endommagé"),
        ("Non-conforme", "Action requise", "⚠️ Problème: non-conforme"),
        ("Refusé", "Action requise", "⚠️ Problème: refusé"),
    ]

    resultats = []

    for i, (etat_test, statut_attendu, description) in enumerate(scenarios):

        test_id = f"ETAT-TEST-{i}-{datetime.now().strftime('%H%M%S')}"

        print(f"\n📦 Test {i+1}: {description}")

        print(f"   État: '{etat_test}' → Attendu: '{statut_attendu}'")

        try:

            # Créer envoi

            envoi_data = {
                "id": test_id,
                "description": f"Test État {etat_test}",
                "expediteur": "Fournisseur Test",
                "destinataire": "Client Test",
                "reference": f"REF-ETAT-{i}",
                "qte_prevue": 100,
                "date_envoi": datetime.now().strftime("%Y-%m-%d"),
                "date_prevue": datetime.now().strftime("%Y-%m-%d"),
                "statut": "",
            }

            repo.create_envoi(envoi_data)

            # Marquer avec quantité exacte + état spécifique

            repo.mark_received(
                test_id,
                100.0,  # Quantité exacte pour isoler le test d'état
                receptionnaire="Testeur",
                commentaire=f"Test état {etat_test}",
                etat_reception=etat_test,
            )

            # Récupérer et calculer statut

            envoi = repo.get_envoi_by_id(test_id)

            # Simulation calcul statut

            qte_recue = float(envoi.get("qte_recue", 0))

            qte_prevue = float(envoi.get("qte_prevue", 0))

            ecart = float(envoi.get("ecart", 0))

            date_reception = envoi.get("date_reception", "")

            etat_reception = envoi.get("etat_reception", "")

            # Logique exacte de _calculate_official_status

            if qte_prevue <= 0:

                statut_calcule = "Action requise"

            elif ecart != 0 and qte_recue > 0:

                statut_calcule = "Action requise"

            elif etat_reception and etat_reception.lower() in [
                "endommagé",
                "incomplet",
                "non-conforme",
                "refusé",
            ]:

                statut_calcule = "Action requise"

            elif (
                date_reception
                and qte_recue > 0
                and qte_recue == qte_prevue
                and (not etat_reception or etat_reception.lower() == "conforme")
            ):

                statut_calcule = "Conforme"

            else:

                statut_calcule = "En attente"

            # Vérification

            ok = statut_calcule == statut_attendu

            statut_icon = "✅" if ok else "❌"

            print(f"   Résultat: '{statut_calcule}' {statut_icon}")

            if not ok:

                print(f"   ⚠️ Attendu '{statut_attendu}', obtenu '{statut_calcule}'")

            resultats.append(ok)

            # Nettoyage

            repo.delete_envoi(test_id)

        except Exception as e:

            print(f"   ❌ ERREUR: {e}")

            resultats.append(False)

    # Résumé final

    print("\n" + "=" * 65)

    print("📊 RÉSUMÉ DES TESTS:")

    for i, (etat, attendu, desc) in enumerate(scenarios):

        ok = resultats[i] if i < len(resultats) else False

        icon = "✅" if ok else "❌"

        print(f"   {icon} {desc} → {etat}")

    tous_ok = all(resultats)

    if tous_ok:

        print("\n🏆 TOUS LES TESTS RÉUSSIS!")

        print("✅ État 'Conforme' + quantités égales = Statut Conforme")

        print("✅ États problématiques = Action requise")

        print("📧 Logique des états de réception: PARFAITE")

    else:

        print(f"\n❌ {len(resultats) - sum(resultats)}/{len(resultats)} ÉCHECS")

        print("🔧 Certains états ne fonctionnent pas correctement")

    return tous_ok


if __name__ == "__main__":

    test_tous_etats_reception()
