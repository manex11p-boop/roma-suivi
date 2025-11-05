#!/usr/bin/env python3

# -*- coding: utf-8 -*-

"""

Test de débogage direct : vérifier le comportement du champ expéditeur pas-à-pas

"""


import sys

import os


sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))


def test_immediate_field_state():
    """Test immédiat de l'état du champ après chaque étape"""

    print("🔧 TEST DE DÉBOGAGE DIRECT")

    print("=" * 50)

    try:

        from PyQt5.QtWidgets import QApplication

        import main_app

        # Créer l'application Qt

        app = QApplication.instance()

        if app is None:

            app = QApplication([])

        print("✅ Application Qt créée")

        # Mock Firebase simple

        class MockFirebaseManager:

            def get_all_envois(self):

                return ([], [])

            def get_users(self):

                return []

            def check_login(self, username, password):

                return True, 1

        fb = MockFirebaseManager()

        test_username = "debug_user"

        print(f"🔄 Création MainWindow avec utilisateur: {test_username}")

        # Créer la MainWindow

        main_window = main_app.MainWindow(fb, 1, test_username)

        print("✅ MainWindow créée")

        # Test direct de l'état du champ

        print("\n🔍 ÉTAT IMMÉDIAT DU CHAMP:")

        if hasattr(main_window, "in_exped"):

            field = main_window.in_exped

            print(f"   Texte: '{field.text()}'")

            print(f"   ReadOnly: {field.isReadOnly()}")

            print(f"   Enabled: {field.isEnabled()}")

            print(f"   Username attendu: '{test_username}'")

            # Tester manuellement le verrouillage

            print("\n🧪 TEST MANUEL DE VERROUILLAGE:")

            print("   1. État initial:")

            print(f"      - ReadOnly: {field.isReadOnly()}")

            print("   2. Forcer setReadOnly(True):")

            field.setReadOnly(True)

            print(f"      - ReadOnly après force: {field.isReadOnly()}")

            print("   3. Vérifier que setText fonctionne:")

            field.setText("TEST_VALUE")

            print(f"      - Texte après setText: '{field.text()}'")

            print("   4. Re-forcer l'utilisateur:")

            field.setText(test_username)

            print(f"      - Texte final: '{field.text()}'")

            print(f"      - ReadOnly final: {field.isReadOnly()}")

            # Tester la méthode _ensure_expediteur_field directement

            print("\n🔧 TEST DIRECT DE _ensure_expediteur_field:")

            # Vider le champ et déverrouiller

            field.setText("")

            field.setReadOnly(False)

            print(
                f"   - Avant appel: Texte='{field.text()}', ReadOnly={field.isReadOnly()}"
            )

            # Appeler la méthode

            main_window._ensure_expediteur_field()

            print(
                f"   - Après appel: Texte='{field.text()}', ReadOnly={field.isReadOnly()}"
            )

            # Résumé

            if field.text() == test_username and field.isReadOnly():

                print("\n🎉 AUTOMATISATION FONCTIONNE CORRECTEMENT!")

                return True

            else:

                print("\n❌ AUTOMATISATION DÉFAILLANTE!")

                print(f"   - Attendu: Texte='{test_username}', ReadOnly=True")

                print(
                    f"   - Trouvé:  Texte='{field.text()}', ReadOnly={field.isReadOnly()}"
                )

                return False

        else:

            print("❌ Champ in_exped non trouvé")

            return False

    except Exception as e:

        print(f"❌ Erreur: {e}")

        import traceback

        traceback.print_exc()

        return False


if __name__ == "__main__":

    success = test_immediate_field_state()

    print(f"\n📊 Résultat: {'✅ SUCCÈS' if success else '❌ ÉCHEC'}")

    sys.exit(0 if success else 1)
