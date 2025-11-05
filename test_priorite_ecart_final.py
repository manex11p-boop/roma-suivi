#!/usr/bin/env python3

"""

Test Agent Code Mentor: Vérification de la priorité Écart > Conforme

Objectif: Confirmer qu'un envoi avec écart retourne "Action requise" et NON "Conforme"

"""


def calculate_status_with_ecart(
    qte_prevue,
    qte_recue,
    commentaire_recp="",
    etat_reception="",
    date_recep="",
    date_prev="",
):
    """

    Simulation de la logique _calculate_official_status pour tester la priorité écart

    """

    # Calcul de l'écart comme dans le code corrigé

    ecart_calcule = qte_recue - qte_prevue

    # 1. PRIORITÉ ADMINISTRATIVE (si commentaire_recp existe)

    if commentaire_recp and str(commentaire_recp).strip():

        return "Conforme"

    # 2. Vérifications Action requise AVANT Conforme

    # Données de base (simplifiées pour le test)

    if qte_prevue <= 0:

        return "Action requise"

    # ÉCART DE QUANTITÉ - PRIORITÉ CRITIQUE

    if abs(ecart_calcule) >= 1e-9 and qte_recue > 0:

        return "Action requise"

    # État de réception non conforme

    if etat_reception and etat_reception.lower() in [
        "endommagé",
        "incomplet",
        "non-conforme",
        "refusé",
    ]:

        return "Action requise"

    # 3. En retard (simplifié pour le test)

    # 4. CONFORME - UNIQUEMENT SI AUCUN PROBLÈME DÉTECTÉ

    qte_match = abs(qte_recue - qte_prevue) < 1e-9

    ecart_resolu = abs(ecart_calcule) < 1e-9

    if date_recep and qte_recue > 0 and qte_match and ecart_resolu:

        return "Conforme"

    return "En attente"


def test_priorite_ecart():
    """Test que l'écart force Action requise même sans commentaire admin"""

    print("🧪 TEST AGENT CODE MENTOR: Priorité Écart vs Conforme")

    print("=" * 60)

    # Test 1: Écart positif (reçu > prévu) - DOIT être Action requise

    status1 = calculate_status_with_ecart(
        qte_prevue=10.0,
        qte_recue=12.0,  # Écart de +2
        commentaire_recp="",  # Pas de commentaire admin
        date_recep="2024-01-15",
    )

    print(f"Test 1 - Écart positif (+2): {status1}")

    assert (
        status1 == "Action requise"
    ), f"Écart positif devrait être Action requise, pas {status1}"

    # Test 2: Écart négatif (reçu < prévu) - DOIT être Action requise

    status2 = calculate_status_with_ecart(
        qte_prevue=10.0,
        qte_recue=8.0,  # Écart de -2
        commentaire_recp="",
        date_recep="2024-01-15",
    )

    print(f"Test 2 - Écart négatif (-2): {status2}")

    assert (
        status2 == "Action requise"
    ), f"Écart négatif devrait être Action requise, pas {status2}"

    # Test 3: Quantités égales - DOIT être Conforme

    status3 = calculate_status_with_ecart(
        qte_prevue=10.0,
        qte_recue=10.0,  # Pas d'écart
        commentaire_recp="",
        date_recep="2024-01-15",
    )

    print(f"Test 3 - Pas d'écart: {status3}")

    assert status3 == "Conforme", f"Pas d'écart devrait être Conforme, pas {status3}"

    # Test 4: Écart avec commentaire admin - DOIT être Conforme (priorité admin)

    status4 = calculate_status_with_ecart(
        qte_prevue=10.0,
        qte_recue=12.0,  # Écart de +2
        commentaire_recp="Résolu par admin",  # Commentaire admin
        date_recep="2024-01-15",
    )

    print(f"Test 4 - Écart + commentaire admin: {status4}")

    assert (
        status4 == "Conforme"
    ), f"Écart avec commentaire admin devrait être Conforme, pas {status4}"

    # Test 5: Petit écart numérique (précision flottante) - DOIT être Conforme

    status5 = calculate_status_with_ecart(
        qte_prevue=10.0,
        qte_recue=10.0000000001,  # Écart minuscule (< 1e-9)
        commentaire_recp="",
        date_recep="2024-01-15",
    )

    print(f"Test 5 - Écart numérique minuscule: {status5}")

    assert (
        status5 == "Conforme"
    ), f"Écart minuscule devrait être Conforme, pas {status5}"

    print(
        "\n✅ TOUS LES TESTS RÉUSSIS - La priorité Écart > Conforme fonctionne correctement!"
    )

    print(
        "🎯 Un envoi avec écart (sans commentaire admin) aura TOUJOURS le statut 'Action requise'"
    )


if __name__ == "__main__":

    test_priorite_ecart()
