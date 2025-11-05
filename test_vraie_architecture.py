# -*- coding: utf-8 -*-

"""

Test avec la vraie architecture MainWindow (SQLiteAdapter via _data_layer)

"""


import os

import sys

import uuid


# Ajouter le répertoire principal au path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_vraie_architecture():
    """Test avec la vraie architecture MainWindow"""

    print("=" * 60)

    print("🎯 TEST: Vraie architecture MainWindow")

    print("=" * 60)

    try:

        from PyQt5.QtWidgets import QApplication

        from main_app import MainWindow, FirebaseManager

        # 1. Créer l'application Qt

        app = (
            QApplication(sys.argv)
            if not QApplication.instance()
            else QApplication.instance()
        )

        # 2. Initialiser MainWindow avec les bons paramètres

        fb = FirebaseManager()  # Requis même en mode SQLite

        main_window = MainWindow(fb, 1, "admin")  # niveau_acces=1 (admin)

        print("✅ MainWindow initialisé")

        # 3. Vérifier que _data_layer est SQLiteAdapter

        print(f"🔍 _data_layer type: {type(main_window._data_layer)}")

        if not hasattr(main_window, "_data_layer"):

            print("❌ _data_layer manquant")

            return

        adapter = main_window._data_layer

        # 4. Test création

        envoi_id = str(uuid.uuid4())

        print(f"🆔 ID de test: {envoi_id}")

        # Payload avec noms interface (comme dans l'interface)

        payload_interface = {
            "id": envoi_id,
            "type": "Pièces",
            "description": "Test vraie architecture",
            "reference": "ARCH-001",
            "quantite_prevue": 10.0,  # Nom interface
            "quantite_receptionnee": 0.0,  # Nom interface
            "ecart": 10.0,
            "expediteur": "Test Admin",
            "destinataire": "Test Client",
            "adresse": "Test Address",
            "date_envoi": "2025-10-29",
            "statut": "En attente",
            "receptionnaire": "",
            "date_reception": "",
            "etat_recep": "",  # Nom interface
            "commentaire_recep": "",  # Nom interface
            "date_prevue": "2025-11-05",
            "poids_kg": 5.0,
            "transporteur": "Test Transport",
            "mode": "Route",  # Nom interface
            "cout_transport": 50.0,
        }

        print("\n📦 ÉTAPE 1: Création via _data_layer")

        print("-" * 40)

        ok, err = adapter.create_envoi(payload_interface)

        if ok:

            print("✅ Création réussie")

        else:

            print(f"❌ Création échouée: {err}")

            return

        # 5. Test hydratation via _data_layer

        print("\n💧 ÉTAPE 2: Hydratation via _data_layer")

        print("-" * 40)

        envoi_data = adapter.get_envoi_by_id(envoi_id)

        if envoi_data:

            print("✅ Hydratation réussie")

            critical_fields = [
                "id",
                "type",
                "quantite_prevue",
                "expediteur",
                "destinataire",
                "mode",
            ]

            for field in critical_fields:

                value = envoi_data.get(field, "MANQUANT")

                print(f"   {field}: '{value}'")

        else:

            print("❌ Hydratation échouée")

            return

        # 6. Test modification via _data_layer (comme _update_envoi)

        print("\n🛠️  ÉTAPE 3: Modification via _data_layer")

        print("-" * 40)

        # Payload comme généré par _update_envoi (avec les corrections)

        updates_payload = {
            "type": "Documents",
            "description": "Test vraie architecture MODIFIÉ",
            "qte_prevue": 25.0,  # ✅ Nom DB corrigé
            "expediteur": "Admin MODIFIÉ",
            "mode_transport": "Mer",  # ✅ Nom DB corrigé
            "cout_transport": 75.0,
        }

        print("📝 Payload modification (noms DB):")

        for key, value in updates_payload.items():

            print(f"   {key}: {value}")

        ok, err = adapter.update_envoi(envoi_id, updates_payload)

        if ok:

            print("✅ Modification réussie")

        else:

            print(f"❌ Modification échouée: {err}")

            return

        # 7. Vérification finale

        print("\n🔍 ÉTAPE 4: Vérification finale")

        print("-" * 40)

        final_envoi = adapter.get_envoi_by_id(envoi_id)

        if final_envoi:

            print("✅ Vérification finale:")

            # Vérifier avec les noms interface attendus

            interface_checks = {
                "type": "Documents",
                "quantite_prevue": 25.0,  # Interface attend ce nom
                "mode": "Mer",  # Interface attend ce nom
                "cout_transport": 75.0,
            }

            for field, expected in interface_checks.items():

                actual = final_envoi.get(field)

                status = "✅" if str(actual) == str(expected) else "❌"

                print(f"   {status} {field}: {actual}")

            print("\n🎉 TEST VRAIE ARCHITECTURE: COMPLET")

        else:

            print("❌ Vérification finale échouée")

        app.quit()

    except Exception as e:

        print(f"❌ ERREUR: {e}")

        import traceback

        traceback.print_exc()


if __name__ == "__main__":

    test_vraie_architecture()
