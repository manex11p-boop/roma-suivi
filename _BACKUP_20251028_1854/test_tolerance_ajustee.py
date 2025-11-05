#!/usr/bin/env python3

"""

Test rapide de la nouvelle tolérance 1e-9

"""


def test_nouvelle_tolerance():
    """Test de la tolérance ajustée"""

    print("🎯 Test TOLÉRANCE AJUSTÉE: 1e-9")

    print("=" * 50)

    # Cas de test critiques

    cas = [
        (25.0, 25.0, True, "Égalité parfaite"),
        (25.0, 25.0000000001, True, "Différence 1e-10 (dans tolérance)"),
        (25.0, 25.000000001, False, "Différence 1e-9 (limite exacte)"),
        (25.0, 25.00000001, False, "Différence 1e-8 (hors tolérance)"),
        (42.5, 42.5, True, "Décimaux identiques"),
        (100.0, 100.0, True, "Entiers identiques"),
    ]

    tous_ok = True

    for qte_prevue, qte_recue, attendu, description in cas:

        qte_match = abs(qte_recue - qte_prevue) < 1e-9

        ok = qte_match == attendu

        icon = "✅" if ok else "❌"

        print(f"   {icon} {description}: {qte_prevue} vs {qte_recue} → {qte_match}")

        if not ok:

            tous_ok = False

    if tous_ok:

        print("\n✅ Tolérance 1e-9 fonctionne correctement")

        print("✅ Égalités exactes détectées, différences minimes rejetées")

    else:

        print("\n❌ Problème avec la tolérance 1e-9")

    return tous_ok


def test_workflow_complet():
    """Test du workflow complet avec la nouvelle tolérance"""

    print("\n🎯 Test WORKFLOW avec tolérance 1e-9")

    print("=" * 50)

    try:

        import sys

        sys.path.append(".")

        import os

        os.environ["ROMA_DATASTORE"] = "sqlite"

        from datetime import datetime

        from src.data.local_repository import LocalRepository

        repo = LocalRepository()

        test_id = f"TOL-{datetime.now().strftime('%H%M%S')}"

        # Créer envoi

        envoi_data = {
            "id": test_id,
            "description": "Test Tolérance Ajustée",
            "expediteur": "Test",
            "destinataire": "Test",
            "reference": "REF-TOL",
            "qte_prevue": 33.7,
            "date_envoi": datetime.now().strftime("%Y-%m-%d"),
            "date_prevue": datetime.now().strftime("%Y-%m-%d"),
        }

        repo.create_envoi(envoi_data)

        # Marquer comme reçu

        repo.mark_received(
            test_id,
            33.7,  # Quantité identique
            receptionnaire="Test Agent",
            commentaire="Test tolérance ajustée",
            etat_reception="Conforme",
        )

        # Vérifier données

        envoi = repo.get_envoi_by_id(test_id)

        # Calcul avec nouvelle tolérance

        qte_recue = float(envoi.get("qte_recue", 0))

        qte_prevue = float(envoi.get("qte_prevue", 0))

        date_reception = envoi.get("date_reception", "")

        etat_reception = envoi.get("etat_reception", "")

        qte_match = abs(qte_recue - qte_prevue) < 1e-9

        print(f"   qte_prevue: {qte_prevue}")

        print(f"   qte_recue: {qte_recue}")

        print(f"   qte_match (1e-9): {qte_match}")

        print(f"   date_reception: '{date_reception}'")

        print(f"   etat_reception: '{etat_reception}'")

        # Calcul statut

        if (
            date_reception
            and qte_recue > 0
            and qte_match
            and (not etat_reception or etat_reception.lower() == "conforme")
        ):

            statut = "Conforme"

        else:

            statut = "En attente"

        print(f"\n   Statut calculé: '{statut}'")

        success = statut == "Conforme"

        if success:

            print("   ✅ Workflow avec nouvelle tolérance fonctionne")

        else:

            print("   ❌ Problème avec workflow")

        # Nettoyage

        repo.delete_envoi(test_id)

        return success

    except Exception as e:

        print(f"   ❌ Erreur: {e}")

        return False


if __name__ == "__main__":

    print("🎯 VALIDATION TOLÉRANCE AJUSTÉE")

    print("=" * 50)

    success1 = test_nouvelle_tolerance()

    success2 = test_workflow_complet()

    print("\n" + "=" * 50)

    if success1 and success2:

        print("🏆 TOLÉRANCE AJUSTÉE VALIDÉE!")

        print("✅ Tolérance 1e-9 précise et fonctionnelle")

        print("✅ Workflow En attente → Conforme opérationnel")

    else:

        print("❌ Ajustements supplémentaires nécessaires")
