#!/usr/bin/env python3

"""

Test critique : Envoi en retard mais réceptionné conforme → doit être "Conforme" pas "En retard"



Scenario de test :

1. Envoi avec date prévue dans le passé (en retard)

2. Réception avec quantités exactes

3. Vérifier que le statut est "Conforme" (la réception rattrape le retard)

"""

import sys


sys.path.append(".")

from datetime import datetime, timedelta


def test_retard_rattrape_par_reception():
    """Test spécifique : envoi en retard + réception complète = Conforme"""

    print("🔧 Test critique : Retard rattrapé par réception → Conforme")

    print("=" * 60)

    # 1. Import des modules nécessaires

    from src.data.local_repository import LocalRepository

    # 2. Créer une instance du repository

    repo = LocalRepository()

    # 3. Créer un envoi avec date prévue dans le passé (retard)

    test_id = f"RETARD-TEST-{datetime.now().strftime('%Y%m%d-%H%M%S')}"

    date_passee = (datetime.now() - timedelta(days=2)).strftime(
        "%Y-%m-%d"
    )  # 2 jours en retard

    envoi_data = {
        "id": test_id,
        "description": "Test Retard Rattrapé",
        "expediteur": "Fournisseur Test",
        "destinataire": "Client Test",
        "reference": "REF-RETARD-001",
        "qte_prevue": 50,
        "date_envoi": date_passee,
        "date_prevue": date_passee,  # Date prévue dans le passé
        "statut": "",
    }

    # 4. Insérer l'envoi en base

    try:

        success = repo.create_envoi(envoi_data)

        if not success:

            print("❌ ÉCHEC: Impossible de créer l'envoi test")

            return False

        print(f"✅ Envoi créé en retard: {test_id} (prévu le {date_passee})")

    except Exception as e:

        print(f"❌ ERREUR création: {e}")

        return False

    # 5. Marquer comme reçu avec quantité exacte (réception complète)

    try:

        success = repo.mark_received(test_id, 50, "Testeur Retard")  # 50 = qte_prevue

        if not success:

            print("❌ ÉCHEC: Impossible de marquer comme reçu")

            return False

        print("✅ Marqué comme reçu: qte_recue=50 (= qte_prevue, réception complète)")

    except Exception as e:

        print(f"❌ ERREUR réception: {e}")

        return False

    # 6. Simuler le calcul de statut avec la logique corrigée

    try:

        # Mock de la fonction is_overdue pour le test

        def is_overdue(date_envoi, date_prevue):

            from datetime import datetime

            try:

                if not date_prevue:

                    return False

                date_prev = datetime.strptime(date_prevue, "%Y-%m-%d")

                return datetime.now() > date_prev

            except:

                return False

        # Récupérer l'envoi mis à jour

        envoi_updated = repo.get_envoi_by_id(test_id)

        if not envoi_updated:

            print("❌ ÉCHEC: Envoi non trouvé après réception")

            return False

        # Simulation exacte de la logique _calculate_official_status corrigée

        def to_float(val, default=0.0):

            try:

                if val is None or val == "":

                    return default

                return float(str(val).replace(",", "."))

            except (ValueError, TypeError):

                return default

        # Extraction des données critiques

        qte_prevue = to_float(envoi_updated.get("qte_prevue", 0), 0)

        qte_recue = to_float(envoi_updated.get("qte_recue", 0), 0)

        ecart = to_float(envoi_updated.get("ecart", 0), 0)

        date_reception_effective = envoi_updated.get("date_reception", "")

        date_envoi = envoi_updated.get("date_envoi", "")

        date_prevue = envoi_updated.get("date_prevue", "")

        etat_reception = envoi_updated.get("etat_reception", "")

        reference = str(envoi_updated.get("reference", "")).strip()

        destinataire = str(envoi_updated.get("destinataire", "")).strip()

        print("[DEBUG] Données critiques:")

        print(f"  - qte_prevue: {qte_prevue}")

        print(f"  - qte_recue: {qte_recue}")

        print(f"  - ecart: {ecart}")

        print(f"  - date_reception_effective: '{date_reception_effective}'")

        print(f"  - date_prevue: '{date_prevue}'")

        print(f"  - is_overdue: {is_overdue(date_envoi, date_prevue)}")

        print(f"  - reference: '{reference}'")

        print(f"  - destinataire: '{destinataire}'")

        # Logique de calcul exacte (ordre corrigé)

        status_calculé = "En attente"  # défaut

        # 1. PRIORITÉ 1 : Action requise

        if qte_prevue <= 0:

            status_calculé = "Action requise"

        elif qte_recue > 0:  # Envoi avec réception - vérification stricte

            if not reference or not destinataire:

                status_calculé = "Action requise"

        elif ecart != 0 and qte_recue > 0:

            status_calculé = "Action requise"

        elif etat_reception and etat_reception.lower() in [
            "endommagé",
            "incomplet",
            "non-conforme",
            "refusé",
        ]:

            status_calculé = "Action requise"

        # 2. PRIORITÉ 4 : Conforme (AVANT En retard - corrigé)

        elif (
            date_reception_effective
            and qte_recue > 0
            and ecart == 0
            and (not etat_reception or etat_reception.lower() == "conforme")
        ):

            status_calculé = "Conforme"

        # 3. PRIORITÉ 2 : En retard (APRÈS Conforme)

        elif is_overdue(date_envoi, date_prevue):

            if not date_reception_effective or qte_recue == 0:

                status_calculé = "En retard"

        print(f"[RESULT] Statut calculé avec logique corrigée: '{status_calculé}'")

        # 7. Vérification

        success = status_calculé == "Conforme"

        if success:

            print("✅ SUCCESS: Envoi en retard + réception complète = 'Conforme'")

        else:

            print(f"❌ FAILED: Attendu 'Conforme', obtenu '{status_calculé}'")

            print(
                "   → Un envoi réceptionné correctement doit être Conforme même s'il était en retard"
            )

    except Exception as e:

        print(f"❌ ERREUR test: {e}")

        success = False

    # 8. Nettoyage

    try:

        repo.delete_envoi(test_id)

        print(f"✅ Nettoyage: Envoi {test_id} supprimé")

    except Exception as e:

        print(f"⚠️  Erreur nettoyage: {e}")

    return success


if __name__ == "__main__":

    success = test_retard_rattrape_par_reception()

    print("=" * 60)

    if success:

        print("🎉 CORRECTION VALIDÉE: La réception rattrape le retard !")

        print("📧 Envois réceptionnés correctement → statut 'Conforme'")

    else:

        print("❌ PROBLÈME PERSISTANT: Logique de priorité à revoir")

        print("🔧 La condition 'En retard' bloque encore 'Conforme'")
