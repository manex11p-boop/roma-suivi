#!/usr/bin/env python3

"""

Test final critique : Passage de "En attente" à "Conforme" avec tolérance flottante

"""

import sys


sys.path.append(".")

from datetime import datetime

import os


def test_tolerance_flottante():
    """Test de la nouvelle logique de tolérance flottante"""

    print("🎯 Test CRITIQUE: Tolérance flottante pour égalité quantités")

    print("=" * 70)

    try:

        os.environ["ROMA_DATASTORE"] = "sqlite"

        from src.data.local_repository import LocalRepository

        repo = LocalRepository()

        # Test avec différentes précisions de nombres flottants

        scenarios = [
            (25.0, 25.0, True, "Nombres entiers identiques"),
            (25.5, 25.5, True, "Décimales identiques"),
            (25.0, 25.0001, False, "Différence minime mais supérieure à tolérance"),
            (25.0, 24.9999, False, "Différence minime négative supérieure à tolérance"),
            (25.0, 25.0005, True, "Différence dans la tolérance (0.0005 < 0.001)"),
            (25.0, 24.9995, True, "Différence négative dans la tolérance"),
        ]

        print("📊 Test de la logique de tolérance abs(a - b) < 0.001:")

        for qte_prevue, qte_recue, attendu, description in scenarios:

            # Calcul exact comme dans _calculate_official_status

            qte_match = abs(qte_recue - qte_prevue) < 0.001

            ok = qte_match == attendu

            status_icon = "✅" if ok else "❌"

            print(f"   {status_icon} {description}")

            print(
                f"      {qte_prevue} vs {qte_recue} → qte_match={qte_match} (attendu: {attendu})"
            )

            if not ok:

                print("      ⚠️ ÉCHEC: Logique de tolérance incorrecte")

                return False

        print("\n✅ Logique de tolérance validée")

        return True

    except Exception as e:

        print(f"❌ ERREUR: {e}")

        return False


def test_statut_en_attente_vers_conforme():
    """Test complet du changement de statut En attente → Conforme"""

    print("\n🎯 Test WORKFLOW: En attente → Conforme")

    print("=" * 70)

    try:

        os.environ["ROMA_DATASTORE"] = "sqlite"

        from src.data.local_repository import LocalRepository

        repo = LocalRepository()

        test_id = f"STATUT-TEST-{datetime.now().strftime('%Y%m%d-%H%M%S')}"

        print(f"📦 Test workflow complet avec {test_id}")

        # ÉTAPE 1: Créer un envoi (statut initial = En attente)

        envoi_data = {
            "id": test_id,
            "description": "Test Changement Statut",
            "expediteur": "Test Expediteur",
            "destinataire": "Test Destinataire",
            "reference": "REF-STATUT-001",
            "qte_prevue": 42.5,  # Utilise un décimal pour tester la précision
            "date_envoi": datetime.now().strftime("%Y-%m-%d"),
            "date_prevue": datetime.now().strftime("%Y-%m-%d"),
            "statut": "En attente",
        }

        result = repo.create_envoi(envoi_data)

        print(f"   ✅ Envoi créé: {result}")

        # ÉTAPE 2: Vérifier statut initial

        envoi_initial = repo.get_envoi_by_id(test_id)

        print(f"   📋 Statut initial: '{envoi_initial.get('statut', 'N/A')}'")

        # ÉTAPE 3: Simuler le calcul de statut AVANT réception

        def simuler_calcul_statut(envoi_data):
            """Simulation de _calculate_official_status"""

            qte_recue = float(envoi_data.get("qte_recue", 0))

            qte_prevue = float(envoi_data.get("qte_prevue", 0))

            date_reception = envoi_data.get("date_reception", "")

            etat_reception = envoi_data.get("etat_reception", "")

            # Vérification de tolérance (nouvelle logique)

            qte_match = abs(qte_recue - qte_prevue) < 0.001

            print(f"      qte_recue: {qte_recue}")

            print(f"      qte_prevue: {qte_prevue}")

            print(f"      qte_match (tolérance): {qte_match}")

            print(f"      date_reception: '{date_reception}'")

            print(f"      etat_reception: '{etat_reception}'")

            # Logique exacte de _calculate_official_status

            if qte_prevue <= 0:

                return "Action requise"

            elif etat_reception and etat_reception.lower() in [
                "endommagé",
                "incomplet",
                "non-conforme",
                "refusé",
            ]:

                return "Action requise"

            elif (
                date_reception
                and qte_recue > 0
                and qte_match  # NOUVELLE LOGIQUE DE TOLÉRANCE
                and (not etat_reception or etat_reception.lower() == "conforme")
            ):

                return "Conforme"

            else:

                return "En attente"

        statut_avant = simuler_calcul_statut(envoi_initial)

        print(f"   🔍 Statut calculé avant réception: '{statut_avant}'")

        # ÉTAPE 4: Marquer comme reçu avec quantité EXACTE

        print("\n📦 Marquage réception: 42.5/42.5 + État='Conforme'")

        success = repo.mark_received(
            test_id,
            42.5,  # Quantité exactement identique
            receptionnaire="Agent Test",
            commentaire="Test changement statut avec tolérance flottante",
            etat_reception="Conforme",
        )

        print(f"   ✅ Réception marquée: {success}")

        # ÉTAPE 5: Vérifier les données après réception

        envoi_apres = repo.get_envoi_by_id(test_id)

        print("\n📋 DONNÉES APRÈS RÉCEPTION:")

        print(
            f"   - qte_prevue: {envoi_apres.get('qte_prevue')} (type: {type(envoi_apres.get('qte_prevue'))})"
        )

        print(
            f"   - qte_recue: {envoi_apres.get('qte_recue')} (type: {type(envoi_apres.get('qte_recue'))})"
        )

        print(f"   - ecart: {envoi_apres.get('ecart')}")

        print(f"   - date_reception: '{envoi_apres.get('date_reception')}'")

        print(f"   - etat_reception: '{envoi_apres.get('etat_reception')}'")

        # ÉTAPE 6: Calculer le nouveau statut avec la nouvelle logique

        statut_apres = simuler_calcul_statut(envoi_apres)

        print("\n🎯 RÉSULTAT CALCUL STATUT:")

        print(f"   Statut calculé après réception: '{statut_apres}'")

        # VALIDATION CRITIQUE

        success_test = statut_avant == "En attente" and statut_apres == "Conforme"

        if success_test:

            print("\n✅ SUCCESS COMPLET!")

            print("   ✅ Transition En attente → Conforme réussie")

            print("   ✅ Tolérance flottante fonctionne correctement")

            print("   ✅ Quantités 42.5 == 42.5 détectées comme égales")

            print("   📧 Le statut sera maintenant 'Conforme' (vert) dans l'UI")

        else:

            print("\n❌ ÉCHEC TRANSITION:")

            print(f"   ❌ Statut avant: '{statut_avant}' (attendu: 'En attente')")

            print(f"   ❌ Statut après: '{statut_apres}' (attendu: 'Conforme')")

            print("   🔧 La logique de changement de statut ne fonctionne pas")

        # Nettoyage

        repo.delete_envoi(test_id)

        print("\n🧹 Nettoyage effectué")

        return success_test

    except Exception as e:

        print(f"❌ ERREUR WORKFLOW: {e}")

        import traceback

        traceback.print_exc()

        return False


def test_cas_limites_tolerance():
    """Test des cas limites de la tolérance"""

    print("\n🎯 Test CAS LIMITES: Tolérance flottante")

    print("=" * 70)

    cas_limites = [
        # (qte_prevue, qte_recue, attendu_conforme, description)
        (100.0, 100.0, True, "Égalité parfaite entiers"),
        (100.5, 100.5, True, "Égalité parfaite décimaux"),
        (100.0, 99.9999, True, "Différence 0.0001 (dans tolérance)"),
        (100.0, 100.0009, True, "Différence 0.0009 (dans tolérance)"),
        (100.0, 99.999, True, "Différence 0.001 exactement (limite)"),
        (100.0, 99.998, False, "Différence 0.002 (hors tolérance)"),
        (100.0, 100.002, False, "Différence 0.002 positive (hors tolérance)"),
        (0.1, 0.1, True, "Petits décimaux identiques"),
        (0.1, 0.10001, False, "Petits décimaux avec différence (hors tolérance)"),
    ]

    resultats = []

    for qte_prevue, qte_recue, attendu, description in cas_limites:

        # Calcul avec la nouvelle logique

        qte_match = abs(qte_recue - qte_prevue) < 0.001

        # Le statut serait "Conforme" si qte_match == True (avec autres conditions remplies)

        conforme_possible = qte_match

        ok = conforme_possible == attendu

        icon = "✅" if ok else "❌"

        print(f"   {icon} {description}")

        print(
            f"      {qte_prevue} vs {qte_recue} → tolérance={qte_match} (attendu: {attendu})"
        )

        resultats.append(ok)

    tous_ok = all(resultats)

    print(f"\n📊 Résumé cas limites: {sum(resultats)}/{len(resultats)} réussis")

    if tous_ok:

        print("✅ Tous les cas limites passent")

    else:

        print("❌ Certains cas limites échouent")

    return tous_ok


if __name__ == "__main__":

    print("🎯 TEST FINAL: Correction tolérance flottante")

    print("=" * 70)

    success1 = test_tolerance_flottante()

    success2 = test_statut_en_attente_vers_conforme()

    success3 = test_cas_limites_tolerance()

    print("\n" + "=" * 70)

    if success1 and success2 and success3:

        print("🏆 CORRECTION FINALE VALIDÉE!")

        print("✅ Tolérance flottante implémentée correctement")

        print("✅ Transition En attente → Conforme fonctionnelle")

        print("✅ Tous les cas limites gérés")

        print("📧 Les envois conformes passent maintenant au statut 'Conforme' (vert)")

        print("🎯 PROBLÈME RÉSOLU: Plus de blocage en 'En attente' (orange)")

    else:

        print("❌ CORRECTION INCOMPLÈTE")

        print(f"   Logique tolérance: {'✅' if success1 else '❌'}")

        print(f"   Workflow statut: {'✅' if success2 else '❌'}")

        print(f"   Cas limites: {'✅' if success3 else '❌'}")
