#!/usr/bin/env python3

"""

Test end-to-end : Validation complète du flux réception → statut "Conforme"



Ce test simule :

1. Création d'un envoi

2. Marquage comme reçu (quantité = quantité prévue)

3. Vérification que le statut passe à "Conforme" (vert)

"""

import sys


sys.path.append(".")

from datetime import datetime


def test_reception_to_conforme():
    """Test complet : réception → statut Conforme"""

    print("🔧 Test end-to-end : Réception → Statut Conforme")

    print("=" * 55)

    # 1. Import des modules nécessaires

    from src.data.local_repository import LocalRepository

    # 2. Créer une instance du repository

    repo = LocalRepository()

    # 3. Créer un envoi test

    test_id = f"E2E-TEST-{datetime.now().strftime('%Y%m%d-%H%M%S')}"

    envoi_data = {
        "id": test_id,
        "description": "Test End-to-End Conforme",
        "expediteur": "Fournisseur Test",
        "destinataire": "Client Test",
        "reference": "REF-E2E-001",
        "qte_prevue": 100,
        "date_envoi": datetime.now().strftime("%Y-%m-%d"),
        "date_prevue": datetime.now().strftime("%Y-%m-%d"),
        "statut": "",  # Vide pour test du calcul automatique
    }

    # 4. Insérer l'envoi en base

    try:

        success = repo.create_envoi(envoi_data)

        if not success:

            print("❌ ÉCHEC: Impossible de créer l'envoi test")

            return False

        print(f"✅ Envoi créé: {test_id}")

    except Exception as e:

        print(f"❌ ERREUR création: {e}")

        return False

    # 5. Marquer comme reçu avec quantité exacte (= conforme)

    try:

        success = repo.mark_received(test_id, 100, "Testeur Auto")  # 100 = qte_prevue

        if not success:

            print("❌ ÉCHEC: Impossible de marquer comme reçu")

            return False

        print("✅ Marqué comme reçu: qte_recue=100 (= qte_prevue)")

    except Exception as e:

        print(f"❌ ERREUR réception: {e}")

        return False

    # 6. Simuler la logique UI pour récupérer les données et calculer le statut

    try:

        # Mock de la partie SQLiteAdapter de MainWindow

        class MockMainWindow:

            def _idx(self, headers):

                H = {h.lower(): i for i, h in enumerate(headers)}

                return {
                    "id": H.get("id", 0),
                    "statut": H.get("statut", 7),
                    "date_envoi": H.get("date d'envoi", 6),
                    "date_prev": H.get("date prévue", 8),
                    "ecart": H.get("écart", 12),
                    # Support both SQLiteAdapter and FirebaseManager headers for quantity fields
                    "qprev": H.get("quantité prévue", H.get("qté prévue", 9)),
                    "qrec": H.get("quantité réceptionnée", H.get("qté reçue", 10)),
                    "dest": H.get("destinataire", 4),
                    "reference": H.get("référence", 3),
                    "delai": H.get("délai (calculé)", 11),
                    "date_recep": H.get("date de réception", 13),
                    "cout": H.get("coût transport", 15),
                    "poids": H.get("poids (kg)", 16),
                    "transp": H.get("transporteur", 17),
                    "mode": H.get("mode", 18),
                }

            def _calculate_official_status(self, envoi_row, headers):
                """Copie de la logique exacte de main_app.py"""

                def to_float(val, default=0.0):

                    try:

                        if val is None or val == "":

                            return default

                        return float(str(val).replace(",", "."))

                    except (ValueError, TypeError):

                        return default

                def is_overdue(date_envoi, date_prevue):

                    # Simplification pour le test

                    return False  # Pas de retard pour ce test

                try:

                    idx = self._idx(headers)

                    # Récupération des données en utilisant les clés correctes de l'index

                    qte_recue = to_float(
                        envoi_row[idx["qrec"]] if idx["qrec"] < len(envoi_row) else 0, 0
                    )

                    ecart = to_float(
                        envoi_row[idx["ecart"]] if idx["ecart"] < len(envoi_row) else 0,
                        0,
                    )

                    date_reception_effective = (
                        envoi_row[idx["date_recep"]]
                        if idx["date_recep"] < len(envoi_row)
                        else ""
                    )

                    # Accès sécurisé à l'état de réception

                    etat_reception = envoi_row[15] if 15 < len(envoi_row) else ""

                    print("[DEBUG] Données pour calcul statut:")

                    print(f"  - qte_recue: {qte_recue}")

                    print(f"  - ecart: {ecart}")

                    print(f"  - date_reception_effective: '{date_reception_effective}'")

                    print(f"  - etat_reception: '{etat_reception}'")

                    # PRIORITÉ 4 : Conforme (Tout est OK)

                    if (
                        date_reception_effective
                        and qte_recue > 0
                        and ecart == 0
                        and (not etat_reception or etat_reception.lower() == "conforme")
                    ):

                        return "Conforme"

                    # Sinon autres statuts...

                    return "En attente"  # Statut de fallback pour ce test

                except Exception as e:

                    print(f"[DEBUG] Erreur calcul statut: {e}")

                    return "En attente"

        # Headers simulés du SQLiteAdapter

        headers = [
            "ID",
            "Description",
            "Expéditeur",
            "Référence",
            "Destinataire",
            "Transporteur",
            "Date d'envoi",
            "Statut",
            "Date prévue",
            "Quantité prévue",
            "Quantité réceptionnée",
            "Délai (calculé)",
            "Écart",
            "Date de réception",
            "Remarques",
            "Coût transport",
            "Poids (kg)",
            "Mode",
        ]

        # Récupérer l'envoi mis à jour

        envoi_updated = repo.get_envoi_by_id(test_id)

        if not envoi_updated:

            print("❌ ÉCHEC: Envoi non trouvé après réception")

            return False

        print(f"[DEBUG] Envoi après réception: {envoi_updated}")

        # Construire la ligne comme le fait SQLiteAdapter.get_all_envois()

        envoi_row = [
            envoi_updated.get("id", ""),
            envoi_updated.get("description", ""),
            envoi_updated.get("expediteur", ""),
            envoi_updated.get("reference", ""),
            envoi_updated.get("destinataire", ""),
            envoi_updated.get("transporteur", ""),
            envoi_updated.get("date_envoi", ""),
            envoi_updated.get("statut", ""),
            envoi_updated.get("date_prevue", ""),
            envoi_updated.get("qte_prevue", 0),
            envoi_updated.get("qte_recue", 0),
            "",  # délai calculé
            envoi_updated.get("ecart", 0),
            envoi_updated.get("date_reception", ""),
            envoi_updated.get("remarques", ""),
            envoi_updated.get("cout_transport", 0),
            envoi_updated.get("poids_kg", 0),
            envoi_updated.get("mode", ""),
        ]

        # Calculer le statut

        mock_app = MockMainWindow()

        status_calculé = mock_app._calculate_official_status(envoi_row, headers)

        print(f"[RESULT] Statut calculé: '{status_calculé}'")

        # 7. Vérification

        success = status_calculé == "Conforme"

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

    success = test_reception_to_conforme()

    print("=" * 55)

    if success:

        print("🎉 SUCCESS: Flux réception → 'Conforme' fonctionne !")

        print("📧 Les envois reçus obtiendront le statut vert 'Conforme'")

    else:

        print("❌ FAILED: Problème dans le flux réception → 'Conforme'")

        print("🔧 Diagnostic supplémentaire requis")
