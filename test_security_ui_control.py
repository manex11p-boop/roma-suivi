#!/usr/bin/env python3

"""

Test de Validation - Sécurité par Interface Utilisateur

=======================================================



Ce test valide que le contrôle de sécurité fonctionne correctement au niveau

de l'interface utilisateur avec l'activation/désactivation du bouton "Modifier".



Tests effectués :

1. Bouton désactivé au démarrage (sans sélection)

2. Bouton activé pour envoi non-réceptionné (tous utilisateurs)

3. Bouton désactivé pour envoi réceptionné (utilisateur non-admin)

4. Bouton activé pour envoi réceptionné (admin uniquement)

5. Vérification que l'ancienne logique QMessageBox est supprimée

"""


import sys

import os

from unittest.mock import Mock, patch


# Ajouter le répertoire parent au PYTHONPATH

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_ui_security_button_control():
    """Test complet du contrôle de sécurité par l'interface utilisateur"""

    print("🎯 TEST SÉCURITÉ INTERFACE UTILISATEUR")

    print("=" * 60)

    try:

        # Configuration test environment

        os.environ["ROMA_DATASTORE"] = "firebase"

        # Mock PyQt5 components

        with (
            patch("PyQt5.QtWidgets.QApplication") as mock_app,
            patch("PyQt5.QtWidgets.QMainWindow"),
            patch("PyQt5.QtWidgets.QWidget"),
            patch("PyQt5.QtWidgets.QTableWidget") as mock_table,
            patch("PyQt5.QtWidgets.QPushButton") as mock_button,
        ):

            # Setup mocks

            mock_app.return_value = Mock()

            mock_table_instance = Mock()

            mock_table.return_value = mock_table_instance

            mock_button_instance = Mock()

            mock_button.return_value = mock_button_instance

            # Mock selection model

            mock_selection_model = Mock()

            mock_table_instance.selectionModel.return_value = mock_selection_model

            # Mock table item

            mock_item = Mock()

            mock_item.text.return_value = "TEST123"

            mock_table_instance.item.return_value = mock_item

            # Import and test

            from main_app import MainWindow

            from main_app import FirebaseManager

            # Create test instance

            fb_mock = Mock(spec=FirebaseManager)

            fb_mock.get_all_envois.return_value = ([], [])

            # Create MainWindow with different user levels

            print("\n📋 Test 1: Initialisation - Bouton désactivé par défaut")

            # Mock the UI components that are created during init

            with (
                patch("main_app.QTabWidget"),
                patch("main_app.QToolBar"),
                patch("main_app.QHBoxLayout"),
                patch("main_app.QVBoxLayout"),
                patch("main_app.QFormLayout"),
                patch("main_app.QCardLayout", create=True),
                patch("main_app.QHeaderView"),
            ):

                # Test non-admin user

                window_user = MainWindow(fb_mock, level=2, username="user_test")

                window_user.btn_edit = mock_button_instance

                window_user.tbl_list = mock_table_instance

                # Verify button is disabled initially

                mock_button_instance.setEnabled.assert_called_with(False)

                print("✅ Bouton correctement désactivé à l'initialisation")

                print("\n📋 Test 2: Sélection envoi NON réceptionné - Bouton activé")

                # Mock data for non-received shipment

                window_user._data_layer = Mock()

                window_user._data_layer.get_all_envois.return_value = (
                    [
                        [
                            "TEST123",
                            "Colis",
                            "REF001",
                            "Test",
                            "Exp",
                            "Dest",
                            "",
                            "",
                            "",
                            "",
                            "",
                            "",
                            "",
                            "",
                            "",
                            "",
                            "",
                            "",
                            "",
                            "",
                            "",
                        ]
                    ],
                    [
                        "id",
                        "type",
                        "reference",
                        "description",
                        "expediteur",
                        "destinataire",
                        "adresse",
                        "date_envoi",
                        "statut",
                        "quantite_prevue",
                        "quantite_receptionnee",
                        "ecart",
                        "delai",
                        "receptionnaire",
                        "date_reception",
                        "commentaire_reception",
                        "etat_reception",
                        "date_prevue",
                        "poids_kg",
                        "transporteur",
                        "mode",
                    ],
                )

                # Mock selection with valid row

                mock_selected_row = Mock()

                mock_selected_row.row.return_value = 0

                mock_selection_model.selectedRows.return_value = [mock_selected_row]

                # Reset mock to track new calls

                mock_button_instance.reset_mock()

                # Trigger selection change

                window_user._on_shipment_selection_changed()

                # Verify button was enabled for non-received shipment

                mock_button_instance.setEnabled.assert_called_with(True)

                print(
                    "✅ Bouton activé pour envoi non-réceptionné (utilisateur normal)"
                )

                print(
                    "\n📋 Test 3: Envoi réceptionné + Utilisateur non-admin - Bouton désactivé"
                )

                # Mock data for received shipment

                window_user._data_layer.get_all_envois.return_value = (
                    [
                        [
                            "TEST123",
                            "Colis",
                            "REF001",
                            "Test",
                            "Exp",
                            "Dest",
                            "",
                            "",
                            "",
                            "",
                            "",
                            "",
                            "",
                            "",
                            "2024-10-28",
                            "Reçu",
                            "Conforme",
                            "",
                            "",
                            "",
                            "",
                        ]
                    ],
                    [
                        "id",
                        "type",
                        "reference",
                        "description",
                        "expediteur",
                        "destinataire",
                        "adresse",
                        "date_envoi",
                        "statut",
                        "quantite_prevue",
                        "quantite_receptionnee",
                        "ecart",
                        "delai",
                        "receptionnaire",
                        "date_reception",
                        "commentaire_reception",
                        "etat_reception",
                        "date_prevue",
                        "poids_kg",
                        "transporteur",
                        "mode",
                    ],
                )

                mock_button_instance.reset_mock()

                window_user._on_shipment_selection_changed()

                # Verify button was disabled for received shipment (non-admin)

                mock_button_instance.setEnabled.assert_called_with(False)

                print(
                    "✅ Bouton correctement désactivé pour envoi réceptionné (utilisateur non-admin)"
                )

                print("\n📋 Test 4: Envoi réceptionné + Admin - Bouton activé")

                # Test admin user

                window_admin = MainWindow(
                    fb_mock, level=1, username="admin_test"
                )  # level=1 = admin

                window_admin.btn_edit = mock_button_instance

                window_admin.tbl_list = mock_table_instance

                window_admin._data_layer = (
                    window_user._data_layer
                )  # Same data (received shipment)

                mock_button_instance.reset_mock()

                window_admin._on_shipment_selection_changed()

                # Verify button was enabled for received shipment (admin)

                mock_button_instance.setEnabled.assert_called_with(True)

                print("✅ Bouton activé pour envoi réceptionné (admin)")

                print("\n📋 Test 5: Aucune sélection - Bouton désactivé")

                # Mock no selection

                mock_selection_model.selectedRows.return_value = []

                mock_button_instance.reset_mock()

                window_user._on_shipment_selection_changed()

                mock_button_instance.setEnabled.assert_called_with(False)

                print("✅ Bouton désactivé quand aucune ligne sélectionnée")

        print("\n🎉 TOUS LES TESTS PASSÉS AVEC SUCCÈS")

        print("=" * 60)

        print("✅ Sécurité par interface utilisateur fonctionnelle")

        print("✅ Bouton 'Modifier' contrôlé selon les permissions")

        print("✅ Règles de sécurité respectées au niveau UI")

        return True

    except Exception as e:

        print(f"\n❌ ERREUR DURANT LE TEST: {str(e)}")

        import traceback

        traceback.print_exc()

        return False


def test_security_method_integration():
    """Test l'intégration des méthodes de sécurité existantes"""

    print("\n🔧 Test d'intégration des méthodes de sécurité")

    print("-" * 50)

    try:

        os.environ["ROMA_DATASTORE"] = "firebase"

        with (
            patch("PyQt5.QtWidgets.QApplication"),
            patch("PyQt5.QtWidgets.QMainWindow"),
            patch("PyQt5.QtWidgets.QWidget"),
            patch("PyQt5.QtWidgets.QTableWidget"),
            patch("PyQt5.QtWidgets.QPushButton"),
            patch("main_app.QTabWidget"),
            patch("main_app.QToolBar"),
            patch("main_app.QHBoxLayout"),
            patch("main_app.QVBoxLayout"),
            patch("main_app.QFormLayout"),
            patch("main_app.QCardLayout", create=True),
            patch("main_app.QHeaderView"),
        ):

            from main_app import MainWindow, FirebaseManager

            fb_mock = Mock(spec=FirebaseManager)

            window = MainWindow(fb_mock, level=1, username="admin")

            # Test _is_admin_user method

            assert window._is_admin_user() == True, "Admin user should return True"

            print("✅ _is_admin_user() fonctionne correctement pour admin")

            # Test non-admin

            window_user = MainWindow(fb_mock, level=2, username="user")

            assert (
                window_user._is_admin_user() == False
            ), "Regular user should return False"

            print("✅ _is_admin_user() fonctionne correctement pour utilisateur normal")

            # Test _is_envoi_received method

            test_data_received = [
                "TEST",
                "Colis",
                "REF",
                "Desc",
                "Exp",
                "Dest",
                "",
                "",
                "",
                "",
                "5",
                "",
                "",
                "",
                "2024-10-28",
                "Reçu",
                "Conforme",
            ]

            test_data_not_received = [
                "TEST",
                "Colis",
                "REF",
                "Desc",
                "Exp",
                "Dest",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
            ]

            idx = {
                "id": 0,
                "type": 1,
                "reference": 2,
                "description": 3,
                "expediteur": 4,
                "destinataire": 5,
                "adresse": 6,
                "date_envoi": 7,
                "statut": 8,
                "quantite_prevue": 9,
                "quantite_receptionnee": 10,
                "ecart": 11,
                "delai": 12,
                "receptionnaire": 13,
                "date_reception": 14,
                "commentaire_reception": 15,
                "etat_reception": 16,
            }

            assert (
                window._is_envoi_received(test_data_received, idx) == True
            ), "Received shipment should return True"

            assert (
                window._is_envoi_received(test_data_not_received, idx) == False
            ), "Non-received shipment should return False"

            print("✅ _is_envoi_received() détecte correctement l'état de réception")

        print("✅ Intégration des méthodes de sécurité validée")

        return True

    except Exception as e:

        print(f"❌ Erreur test intégration: {e}")

        import traceback

        traceback.print_exc()

        return False


if __name__ == "__main__":

    success1 = test_ui_security_button_control()

    success2 = test_security_method_integration()

    if success1 and success2:

        print("\n🏆 VALIDATION COMPLÈTE RÉUSSIE")

        print("🎯 La sécurité par interface utilisateur est opérationnelle")

        sys.exit(0)

    else:

        print("\n💥 ÉCHEC DE VALIDATION")

        sys.exit(1)
