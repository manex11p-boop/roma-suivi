#!/usr/bin/env python3

"""

Test Agent Code Mentor: Diagnostic réel avec données d'application

Objectif: Tester le calcul de statut avec des données réelles de l'application

"""


import sys

import os


sys.path.insert(0, os.path.dirname(__file__))


from datastore_sqlite import DataStore

from main_app import safe_get_column, to_float


def test_statut_ecart_reel():
    """Test avec des données réelles de la base SQLite"""

    print("🔍 DIAGNOSTIC AGENT CODE MENTOR: Test avec données réelles")

    print("=" * 60)

    # Connexion à la base de données

    db_path = os.path.join(os.path.dirname(__file__), "suivi.db")

    if not os.path.exists(db_path):

        print("❌ Base de données non trouvée")

        return

    datastore = DataStore(db_path)

    # Récupérer directement les envois de la base pour éviter les problèmes de mapping

    try:

        with datastore._lock:

            cur = datastore._conn.execute(
                """

                SELECT id, reference, qte_prevue, qte_recue, date_reception, etat_reception, commentaire_recp

                FROM envois

                ORDER BY date_envoi DESC

                LIMIT 10

            """
            )

            rows_data = cur.fetchall()

    except Exception as e:

        print(f"❌ Erreur récupération directe: {e}")

        return

    print(f"📊 {len(rows_data)} envois récupérés directement")

    # Fonction de calcul de statut (copie de main_app.py)

    def calculate_official_status(envoi_row, idx):

        try:

            # Récupération sécurisée des données

            qte_recue = to_float(safe_get_column(envoi_row, idx, "qrec", 0), 0)

            date_reception_effective = safe_get_column(envoi_row, idx, "date_recep", "")

            etat_reception = safe_get_column(envoi_row, idx, "etat_reception", "")

            # CALCUL CONSISTANT DE L'ÉCART

            qte_prevue = to_float(safe_get_column(envoi_row, idx, "qprev", 0), 0)

            ecart_calcule = qte_recue - qte_prevue

            # 1. PRIORITÉ ADMINISTRATIVE

            envoi_id = safe_get_column(envoi_row, idx, "id", "")

            if envoi_id and datastore:

                commentaire_recp = datastore.get_commentaire_recp_by_id(envoi_id)

                if commentaire_recp and str(commentaire_recp).strip():

                    return "Conforme"

            # 2. Vérifications Action requise

            if qte_prevue <= 0:

                return "Action requise"

            # ÉCART DE QUANTITÉ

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

            # 3. En retard (simplifié)

            # 4. Conforme

            qte_match = abs(qte_recue - qte_prevue) < 1e-9

            ecart_resolu = abs(ecart_calcule) < 1e-9

            if (
                date_reception_effective
                and qte_recue > 0
                and qte_match
                and ecart_resolu
            ):

                return "Conforme"

            return "En attente"

        except Exception as e:

            print(f"Erreur calcul statut: {e}")

            return "En attente"

    # Analyser les envois avec écart

    envois_avec_ecart = []

    for row in rows_data:

        qte_prevue = row[2] or 0  # qte_prevue

        qte_recue = row[3] or 0  # qte_recue

        ecart = qte_recue - qte_prevue

        if abs(ecart) >= 1e-9 and qte_recue > 0:  # Écart significatif

            envois_avec_ecart.append((row, ecart, qte_prevue, qte_recue))

    print(f"\n🎯 {len(envois_avec_ecart)} envois avec écart détectés")

    # Créer un mapping simplifié pour le test

    idx = {"id": 0, "qprev": 2, "qrec": 3, "date_recep": 4, "etat_reception": 5}

    for i, (row, ecart, qte_prevue, qte_recue) in enumerate(
        envois_avec_ecart[:5]
    ):  # Limiter à 5 pour le debug

        envoi_id = row[0]  # id

        # Convertir la row en format attendu par calculate_official_status

        envoi_row = [
            row[0],
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            row[2],
            row[3],
            None,
            None,
            row[4],
            None,
            row[5],
            None,
            None,
            None,
            None,
            None,
        ]

        statut_calcule = calculate_official_status(envoi_row, idx)

        print(f"\n📦 Envoi {envoi_id}:")

        print(f"   Quantité prévue: {qte_prevue}")

        print(f"   Quantité reçue: {qte_recue}")

        print(f"   Écart: {ecart}")

        print(f"   Statut calculé: {statut_calcule}")

        # Vérification

        if statut_calcule != "Action requise":

            print(
                f"   ❌ PROBLÈME: Devrait être 'Action requise' mais est '{statut_calcule}'"
            )

        else:

            print("   ✅ Correct: Action requise")

    if envois_avec_ecart:

        print("\n🎯 CONCLUSION: Si des envois avec écart ne sont pas 'Action requise',")

        print(
            "   le problème est probablement dans la logique de priorité ou les données."
        )

    else:

        print("\nℹ️ Aucun envoi avec écart trouvé dans la base.")


if __name__ == "__main__":

    test_statut_ecart_reel()
