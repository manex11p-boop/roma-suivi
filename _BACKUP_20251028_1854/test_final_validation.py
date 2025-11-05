#!/usr/bin/env python3

"""

Test final avec la VRAIE fonction _calculate_official_status de main_app.py

"""

import sys


sys.path.append(".")

from datetime import datetime

import os


def test_avec_vraie_fonction():
    """Test utilisant directement la fonction de main_app.py"""

    print("🔧 Test FINAL avec vraie fonction _calculate_official_status")

    print("=" * 65)

    try:

        # Import direct de la vraie classe

        os.environ["ROMA_DATASTORE"] = "sqlite"

        from src.data.local_repository import LocalRepository

        # Créer repository pour les données

        repo = LocalRepository()

        # Mock MainWindow minimal pour accéder aux méthodes

        class TestMainWindow:

            def __init__(self):

                # Juste les méthodes nécessaires

                pass

            def _idx(self, headers):

                H = {h.lower(): i for i, h in enumerate(headers)}

                return {
                    "id": H.get("id", 0),
                    "statut": H.get("statut", 7),
                    "date_envoi": H.get("date d'envoi", 6),
                    "date_prev": H.get("date prévue", 8),
                    "ecart": H.get("écart", 12),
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

        # Créer instance test

        test_window = TestMainWindow()

        # Importer la VRAIE fonction depuis le module

        import importlib.util

        spec = importlib.util.spec_from_file_location("main_app_module", "main_app.py")

        main_app_module = importlib.util.module_from_spec(spec)

        spec.loader.exec_module(main_app_module)

        # Récupérer la vraie classe MainWindow

        real_main_window = main_app_module.MainWindow

        # Créer une instance temporaire pour accéder à _calculate_official_status

        temp_window = object.__new__(real_main_window)

        temp_window.__dict__.update(test_window.__dict__)

        # Test final avec quantités égales

        test_id = f"FINAL-TEST-{datetime.now().strftime('%Y%m%d-%H%M%S')}"

        envoi_data = {
            "id": test_id,
            "description": "Test Final avec Vraie Fonction",
            "expediteur": "Fournisseur Final",
            "destinataire": "Client Final",
            "reference": "REF-FINAL-001",
            "qte_prevue": 200,
            "date_envoi": datetime.now().strftime("%Y-%m-%d"),
            "date_prevue": datetime.now().strftime("%Y-%m-%d"),
            "statut": "",
        }

        # Créer et réceptionner

        repo.create_envoi(envoi_data)

        repo.mark_received(test_id, 200, "Test Final")  # 200 = 200 ✅

        # Récupérer et construire la row exactement comme l'app

        envoi = repo.get_envoi_by_id(test_id)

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

        envoi_row = [
            envoi.get("id", ""),
            envoi.get("description", ""),
            envoi.get("expediteur", ""),
            envoi.get("reference", ""),
            envoi.get("destinataire", ""),
            envoi.get("transporteur", ""),
            envoi.get("date_envoi", ""),
            envoi.get("statut", ""),
            envoi.get("date_prevue", ""),
            envoi.get("qte_prevue", 0),
            envoi.get("qte_recue", 0),
            "",  # délai calculé
            envoi.get("ecart", 0),
            envoi.get("date_reception", ""),
            envoi.get("remarques", ""),
            envoi.get("cout_transport", 0),
            envoi.get("poids_kg", 0),
            envoi.get("mode", ""),
        ]

        print(f"✅ Envoi créé et reçu: {test_id}")

        print(f"   - qte_prevue: {envoi_row[9]}")

        print(f"   - qte_recue: {envoi_row[10]}")

        print(f"   - date_reception: {envoi_row[13]}")

        # Utiliser la VRAIE fonction _calculate_official_status

        try:

            # Accéder à la méthode via l'instance

            status_final = temp_window._calculate_official_status(envoi_row, headers)

            print(f"[RESULT] Statut calculé par la VRAIE fonction: '{status_final}'")

            success = status_final == "Conforme"

        except Exception as e:

            print(f"❌ ERREUR avec vraie fonction: {e}")

            success = False

        # Nettoyage

        repo.delete_envoi(test_id)

        print("✅ Nettoyage effectué")

        return success

    except Exception as e:

        print(f"❌ ERREUR GÉNÉRALE: {e}")

        return False


if __name__ == "__main__":

    success = test_avec_vraie_fonction()

    print("=" * 65)

    if success:

        print("🏆 SUCCESS FINAL: Correction validée avec la vraie fonction !")

        print("✅ La condition qte_recue == qte_prevue fonctionne parfaitement")

        print("📧 Application prête pour les envois conformes")

    else:

        print("❌ FAILED: Problème avec la vraie fonction")

        print("🔧 Vérification manuelle requise")
