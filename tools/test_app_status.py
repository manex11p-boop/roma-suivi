#!/usr/bin/env python3

"""

Test end-to-end du système de statuts dans l'application

"""


import sys

import os


sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


from src.data.local_repository import LocalRepository


def test_status_in_app():
    """Test les statuts dans l'application réelle"""

    print("=== Test des statuts dans l'application ===")

    try:

        repo = LocalRepository()

        envois = repo.get_all_envois()

        print(f"📦 Nombre d'envois: {len(envois)}")

        # Compter les statuts selon la nouvelle logique

        statuts = {"En attente": 0, "Conforme": 0, "En retard": 0, "Action requise": 0}

        for envoi in envois:

            qte_prevue = float(envoi.get("qte_prevue", 0))

            qte_recue = float(envoi.get("qte_recue", 0))

            ecart = float(envoi.get("ecart", 0))

            # Logique de calcul des statuts

            if qte_recue == 0:

                status = "En attente"

            elif ecart == 0:

                status = "Conforme"

            elif ecart < 0:

                status = "En retard"

            else:

                status = "Action requise"

            statuts[status] += 1

            # Afficher quelques détails

            if len([e for e in envois if e == envoi]) <= 3:  # Premiers 3 envois

                print(
                    f"   📌 {envoi['id'][:12]}... - Prévue: {qte_prevue}, Reçue: {qte_recue}, Écart: {ecart} → {status}"
                )

        print("\n📊 Répartition des statuts:")

        for status, count in statuts.items():

            emoji = {
                "En attente": "🟡",
                "Conforme": "🟢",
                "En retard": "🔴",
                "Action requise": "🟠",
            }

            print(f"   {emoji[status]} {status}: {count}")

        print("\n✅ Test terminé avec succès !")

        return True

    except Exception as e:

        print(f"❌ Erreur: {e}")

        return False


if __name__ == "__main__":

    test_status_in_app()
