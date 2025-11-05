#!/usr/bin/env python3

"""

Test du rafraîchissement de la liste après correction des colonnes

"""


import sys

import os


sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


from src.data.local_repository import LocalRepository


def test_refresh():
    """Test rafraîchissement liste"""

    # Simuler l'appel de main_app._populate_list()

    print("=== Test rafraîchissement liste ===")

    try:

        # Créer l'adapter comme dans main_app

        class MockSQLiteAdapter:

            def __init__(self):

                self.repo = LocalRepository("roma.db")

            def get_all_envois(self):

                headers = [
                    "ID",
                    "Type",
                    "Référence",
                    "Description",
                    "Expéditeur",
                    "Destinataire",
                    "Adresse",
                    "Date d'envoi",
                    "Statut",
                    "Qté prévue",
                    "Qté reçue",
                    "Écart",
                    "Délai (calculé)",
                    "Réceptionnaire",
                    "Date de réception",
                    "Commentaire réception",
                    "État réception",
                    "Date prévue",
                    "Poids (kg)",
                    "Transporteur",
                    "Mode",
                    "Coût transport",
                ]

                rows = []

                envois = self.repo.get_all_envois()

                for envoi in envois:

                    ui_row = [
                        envoi.get("id", ""),
                        envoi.get("type", ""),
                        envoi.get("reference", ""),
                        envoi.get("description", ""),
                        envoi.get("expediteur", ""),
                        envoi.get("destinataire", ""),
                        envoi.get("adresse", ""),
                        envoi.get("date_envoi", ""),
                        envoi.get("statut", ""),
                        envoi.get("qte_prevue", 0),
                        envoi.get("qte_recue", 0),
                        envoi.get("ecart", 0),
                        "",  # délai calculé
                        envoi.get("receptionnaire", ""),
                        envoi.get("date_reception", ""),
                        envoi.get("commentaire_reception", ""),
                        envoi.get("etat_reception", ""),
                        envoi.get("date_prevue", ""),
                        envoi.get("poids_kg", 0.0),
                        envoi.get("transporteur", ""),
                        envoi.get("mode_transport", ""),
                        envoi.get("cout_transport", 0.0),
                    ]

                    rows.append(ui_row)

                return rows, headers

        adapter = MockSQLiteAdapter()

        rows, headers = adapter.get_all_envois()

        print(f"✅ Rafraîchissement réussi: {len(rows)} envois récupérés")

        print(f"Headers: {headers}")

        if rows:

            print("\nPremier envoi:")

            for i, header in enumerate(headers):

                if i < len(rows[0]):

                    print(f"  {header}: {rows[0][i]}")

            # Test du calcul des statistiques comme dans _populate_list

            def _idx(headers):

                return {h: i for i, h in enumerate(headers)}

            def to_float(val, default=0.0):

                try:

                    return float(val) if val not in [None, ""] else default

                except:

                    return default

            def safe_int(val, default=0):

                try:

                    return int(float(val)) if val not in [None, ""] else default

                except:

                    return default

            idx = _idx(headers)

            # Test calcul statistiques

            en_attente = conforme = en_retard = action_requise = 0

            for r in rows[:3]:  # Tester seulement les 3 premiers

                try:

                    qte_prevue = to_float(r[idx["Qté prévue"]], 0)

                    qte_recue = to_float(r[idx["Qté reçue"]], 0)

                    ecart = safe_int(r[idx["Écart"]], 0)

                    print(
                        f"✅ Stats calculées: qte_prevue={qte_prevue}, qte_recue={qte_recue}, ecart={ecart}"
                    )

                except KeyError as e:

                    print(f"❌ Erreur colonne: {e}")

                    return False

                except Exception as e:

                    print(f"❌ Erreur calcul: {e}")

                    return False

        print("\n🎉 Test rafraîchissement: SUCCÈS")

        return True

    except Exception as e:

        print(f"❌ Erreur test: {e}")

        import traceback

        traceback.print_exc()

        return False


if __name__ == "__main__":

    test_refresh()
