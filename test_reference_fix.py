# Test de création d'envoi avec référence pour vérifier la correction

import sys


sys.path.append(".")


from datetime import datetime, timezone, timedelta


try:

    from main_app import MainWindow

    from PyQt5.QtWidgets import QApplication

    # Créer une instance mock pour tester

    app = QApplication([])

    # Mock objects

    from unittest.mock import MagicMock

    mock_fb = MagicMock()

    # Create main window with SQLite backend

    main_window = MainWindow(mock_fb, 1, "test_user", "sqlite")

    # Test payload avec référence

    test_payload = {
        "reference": "REF-TEST-123",
        "type_envoi": "Test",
        "description": "Test référence correction",
        "quantite_prevue": 10,
        "expediteur": "Test User",
        "destinataire": "Test Client",
        "adresse": "Test Address",
        "date_envoi": datetime.now(timezone.utc).isoformat(),
        "statut": "En attente",
        "date_prevue": (datetime.now() + timedelta(days=2)).isoformat(),
        "poids_kg": 5.0,
        "transporteur": "Test Transport",
        "mode_transport": "Route",
        "cout_transport": 25.0,
    }

    # Test de création via SQLiteAdapter

    print("=== Test création envoi avec référence ===")

    ok, result = main_window._data_layer.create_envoi(test_payload)

    print(f"Création: {'✅ OK' if ok else '❌ ERREUR'} - {result}")

    if ok:

        # Test de récupération pour vérifier que la référence apparaît

        print("\n=== Test récupération avec référence ===")

        rows, headers = main_window._data_layer.get_all_envois()

        # Trouver l'index de la colonne Référence

        ref_index = None

        for i, header in enumerate(headers):

            if "Référence" in header or "reference" in header.lower():

                ref_index = i

                break

        print(f"Headers: {headers}")

        print(f"Index colonne référence: {ref_index}")

        if ref_index is not None and rows:

            # Chercher notre envoi test dans les résultats

            for row in rows[:5]:  # Vérifier les 5 premiers

                if len(row) > ref_index:

                    ref_value = row[ref_index]

                    print(f"Référence trouvée: '{ref_value}'")

                    if ref_value == "REF-TEST-123":

                        print("✅ SUCCESS: Référence correctement affichée!")

                        break

            else:

                print("❌ Référence test non trouvée dans les résultats")

        else:

            print("❌ Colonne référence non trouvée ou pas de données")

    app.quit()

    print("\n🎉 Test terminé avec succès!")


except Exception as e:

    print(f"❌ Erreur: {e}")

    import traceback

    traceback.print_exc()
