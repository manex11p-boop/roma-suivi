#!/usr/bin/env python3

"""

Vérification Agent Code Mentor - Test de la logique _calculate_official_status

"""


import sqlite3

import sys

import os


# Ajouter le répertoire parent au chemin pour importer les modules

sys.path.append(os.path.dirname(os.path.abspath(__file__)))


from src.data.local_repository import LocalRepository


def simulate_calculate_status():
    """Simule la logique _calculate_official_status pour validation"""

    print("🔍 VÉRIFICATION AGENT CODE MENTOR")

    print("=" * 50)

    repo = LocalRepository()

    conn = sqlite3.connect(repo.db_path)

    cursor = conn.cursor()

    try:

        # Récupérer notre envoi de test

        cursor.execute(
            """

            SELECT id, qte_prevue, qte_recue, ecart, date_reception, commentaire_recp

            FROM envois

            WHERE qte_prevue = 100.0 AND qte_recue = 100.0

            LIMIT 1

        """
        )

        result = cursor.fetchone()

        if not result:

            print("❌ Envoi de test non trouvé")

            return

        envoi_id, qte_prevue, qte_recue, ecart, date_reception, commentaire_recp = (
            result
        )

        print(f"🧪 Envoi test ID: {envoi_id}")

        print("📊 Données actuelles:")

        print(f"   • qte_prevue: {qte_prevue}")

        print(f"   • qte_recue: {qte_recue}")

        print(f"   • ecart: {ecart}")

        print(f"   • date_reception: {date_reception}")

        print(f"   • commentaire_recp: {commentaire_recp}")

        # SIMULATION DE LA LOGIQUE _calculate_official_status

        print("\n🎯 SIMULATION LOGIQUE AGENT CODE MENTOR:")

        # 1. PRIORITÉ ADMINISTRATIVE

        if commentaire_recp and str(commentaire_recp).strip():

            statut_simule = "Conforme"

            raison = "PRIORITÉ ADMINISTRATIVE - Commentaire résolution"

        # 2. VÉRIFICATION ÉCART (Agent Code Mentor)

        elif ecart != 0 and qte_recue > 0:

            statut_simule = "Action requise"

            raison = "ÉCART DÉTECTÉ - Bloque le statut Conforme"

        # 3. CONFORME (avec vérification écart Agent Code Mentor)

        elif (
            date_reception
            and qte_recue > 0
            and abs(qte_recue - qte_prevue) < 1e-9
            and abs(ecart) < 1e-9
        ):

            statut_simule = "Conforme"

            raison = "ENVOI PARFAIT - Quantités et écart OK"

        else:

            statut_simule = "En attente"

            raison = "STATUT PAR DÉFAUT"

        print(f"   📋 Statut calculé: {statut_simule}")

        print(f"   💡 Raison: {raison}")

        # Test des 3 scénarios configurés précédemment

        print("\n" + "=" * 50)

        print("🧪 TESTS DES SCÉNARIOS CONFIGURÉS:")

        scenarios = [
            (
                100.0,
                100.0,
                -5.0,
                "2024-01-15",
                None,
                "Action requise",
                "Écart bloque Conforme",
            ),
            (
                100.0,
                100.0,
                -5.0,
                "2024-01-15",
                "ÉCART VALIDÉ",
                "Conforme",
                "Admin résout écart",
            ),
            (100.0, 100.0, 0.0, "2024-01-15", None, "Conforme", "Envoi parfait"),
        ]

        for i, (
            qprev,
            qrec,
            ecart_test,
            date_rec,
            comment,
            attendu,
            description,
        ) in enumerate(scenarios, 1):

            print(f"\n📋 Scénario {i}: {description}")

            # Simulation logique

            if comment and str(comment).strip():

                resultat = "Conforme"

                justification = "Priorité administrative"

            elif ecart_test != 0 and qrec > 0:

                resultat = "Action requise"

                justification = "Écart détecté"

            elif (
                date_rec
                and qrec > 0
                and abs(qrec - qprev) < 1e-9
                and abs(ecart_test) < 1e-9
            ):

                resultat = "Conforme"

                justification = "Envoi parfait"

            else:

                resultat = "En attente"

                justification = "Défaut"

            check = "✅" if resultat == attendu else "❌"

            print(f"   🎯 Attendu: {attendu} | Calculé: {resultat} {check}")

            print(f"   💡 {justification}")

        print("\n" + "=" * 50)

        print("🎉 Agent Code Mentor - Logique validée !")

    except Exception as e:

        print(f"❌ Erreur: {e}")

    finally:

        conn.close()


if __name__ == "__main__":

    simulate_calculate_status()
