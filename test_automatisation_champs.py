#!/usr/bin/env python3

# -*- coding: utf-8 -*-

"""

Test de Validation en Situation Réelle : Automatisation des Champs Utilisateur

Vérifie que l'automatisation des champs fonctionne dans l'interface PyQt5



Usage: python test_automatisation_champs.py

"""


import sys

import os


# Ajouter src au chemin pour les imports

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))


def test_field_automation():
    """Test d'automatisation des champs en conditions réelles"""

    print("🧪 TEST AUTOMATISATION DES CHAMPS")

    print("=" * 50)

    try:

        # Importer les dépendances nécessaires

        from PyQt5.QtWidgets import QApplication

        import main_app

        # Créer l'application Qt (nécessaire pour les widgets)

        app = QApplication.instance()

        if app is None:

            app = QApplication([])

        print("✅ Application Qt créée")

        # Mock des composants Firebase nécessaires

        class MockFirebaseManager:

            def get_all_envois(self):

                return ([], [])

            def get_users(self):

                return []

            def check_login(self, username, password):

                return True, 1

        fb = MockFirebaseManager()

        # Créer la MainWindow avec un utilisateur test

        test_username = "admin_test"

        test_level = 1

        print(f"🔄 Création MainWindow avec utilisateur: {test_username}")

        # Créer la fenêtre principale

        main_window = main_app.MainWindow(fb, test_level, test_username)

        print("✅ MainWindow créée")

        # Attendre que les événements Qt se terminent et que l'interception soit active

        app.processEvents()

        import time

        time.sleep(0.2)  # Attendre 200ms pour que QTimer et signaux soient actifs

        app.processEvents()  # Traiter encore les événements

        # VÉRIFICATION 1: Username correctement défini

        print("\n📋 VÉRIFICATION 1: Username")

        if hasattr(main_window, "username"):

            actual_username = main_window.username

            print(f"   Attendu: '{test_username}'")

            print(f"   Trouvé:  '{actual_username}'")

            if actual_username == test_username:

                print("   ✅ Username correctement défini")

            else:

                print("   ❌ Username mal défini")

                return False

        else:

            print("   ❌ Propriété username manquante")

            return False

        # VÉRIFICATION 2: Champ expéditeur existe et est automatisé

        print("\n📝 VÉRIFICATION 2: Champ Expéditeur")

        if hasattr(main_window, "in_exped"):

            exped_field = main_window.in_exped

            # Vérifier le contenu

            current_text = exped_field.text()

            print(f"   Contenu attendu: '{test_username}'")

            print(f"   Contenu trouvé:  '{current_text}'")

            if current_text == test_username:

                print("   ✅ Champ expéditeur pré-rempli correctement")

            else:

                print("   ❌ Champ expéditeur pas/mal pré-rempli")

                return False

            # Vérifier le verrouillage

            if exped_field.isReadOnly():

                print("   ✅ Champ expéditeur verrouillé (ReadOnly)")

            else:

                print("   ❌ Champ expéditeur NON verrouillé")

                return False

        else:

            print("   ❌ Champ expéditeur (in_exped) non trouvé")

            return False

        # VÉRIFICATION 3: Méthode utilitaire existe

        print("\n🔧 VÉRIFICATION 3: Méthode Utilitaire")

        if hasattr(main_window, "_ensure_expediteur_field"):

            print("   ✅ Méthode _ensure_expediteur_field trouvée")

            # Test de la méthode: vider le champ puis le restaurer

            print("   🧪 Test de restauration...")

            exped_field.setText("")

            exped_field.setReadOnly(False)

            print("   - Champ vidé et déverrouillé")

            # Appeler la méthode

            main_window._ensure_expediteur_field()

            # Vérifier la restauration

            if exped_field.text() == test_username and exped_field.isReadOnly():

                print("   ✅ Méthode fonctionne: champ restauré et verrouillé")

            else:

                print(
                    f"   ❌ Méthode défaillante: texte='{exped_field.text()}', readOnly={exped_field.isReadOnly()}"
                )

                return False

        else:

            print("   ❌ Méthode _ensure_expediteur_field manquante")

            return False

        # VÉRIFICATION 4: Code de réceptionnaire

        print("\n👤 VÉRIFICATION 4: Code Réceptionnaire")

        # Lire le code source pour vérifier l'automatisation du réceptionnaire

        try:

            with open("main_app.py", "r", encoding="utf-8") as f:

                source_code = f.read()

            # Chercher les patterns d'automatisation

            if '"receptionnaire": self.username' in source_code:

                print("   ✅ Automatisation réceptionnaire trouvée dans le code")

            else:

                print("   ❌ Automatisation réceptionnaire manquante dans le code")

                return False

        except FileNotFoundError:

            print("   ❌ Fichier main_app.py non trouvé")

            return False

        print("\n🎉 TOUS LES TESTS PASSÉS!")

        print("   ✅ Username défini correctement")

        print("   ✅ Champ expéditeur pré-rempli et verrouillé")

        print("   ✅ Méthode utilitaire fonctionnelle")

        print("   ✅ Code réceptionnaire présent")

        return True

    except ImportError as e:

        print(f"❌ Erreur d'import: {e}")

        return False

    except Exception as e:

        print(f"❌ Erreur lors du test: {e}")

        import traceback

        traceback.print_exc()

        return False


def test_code_analysis():
    """Analyse statique du code pour vérifier les implémentations"""

    print("\n🔍 ANALYSE STATIQUE DU CODE")

    print("=" * 50)

    try:

        with open("main_app.py", "r", encoding="utf-8") as f:

            content = f.read()

        # Vérifications spécifiques

        checks = [
            ("Méthode _ensure_expediteur_field", "_ensure_expediteur_field"),
            ("Auto-remplissage expéditeur", "self.in_exped.setText(self.username)"),
            ("Verrouillage expéditeur", "self.in_exped.setReadOnly(True)"),
            ("Auto-réceptionnaire", '"receptionnaire": self.username'),
        ]

        all_passed = True

        for check_name, pattern in checks:

            if pattern in content:

                print(f"   ✅ {check_name}")

            else:

                print(f"   ❌ {check_name}")

                all_passed = False

        return all_passed

    except FileNotFoundError:

        print("   ❌ Fichier main_app.py non trouvé")

        return False


def main():
    """Fonction principale"""

    print("🚀 TEST AUTOMATISATION EN SITUATION RÉELLE")

    print("=" * 60)

    # Vérifier l'environnement

    if not os.path.exists("main_app.py"):

        print("❌ Erreur: Exécutez ce test depuis le répertoire racine du projet")

        return False

    # Tests d'analyse statique

    static_ok = test_code_analysis()

    # Tests d'exécution

    runtime_ok = test_field_automation()

    # Résumé

    print("\n📊 RÉSULTATS FINAUX")

    print("=" * 60)

    if static_ok and runtime_ok:

        print("🎉 AUTOMATISATION PARFAITEMENT FONCTIONNELLE!")

        print("   ✅ Analyse statique: Toutes les implémentations présentes")

        print("   ✅ Test runtime: Automatisation active en conditions réelles")

        print("\n🎯 RÉSUMÉ DE L'AUTOMATISATION:")

        print("   📝 Expéditeur: Auto-rempli avec username + verrouillé")

        print("   👤 Réceptionnaire: Auto-rempli lors de la réception")

        print("   🔒 Audit: Champs non modifiables par l'utilisateur")

        print("\n✨ L'automatisation fonctionne correctement!")

    else:

        print("❌ PROBLÈMES DÉTECTÉS DANS L'AUTOMATISATION")

        if not static_ok:

            print("   ❌ Analyse statique: Code manquant ou incorrect")

        if not runtime_ok:

            print("   ❌ Test runtime: Automatisation ne fonctionne pas")

        print("\n⚠️  L'automatisation nécessite des corrections!")

    return static_ok and runtime_ok


if __name__ == "__main__":

    success = main()

    sys.exit(0 if success else 1)
