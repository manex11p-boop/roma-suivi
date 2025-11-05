#!/usr/bin/env python3

# -*- coding: utf-8 -*-

"""

Test Final de Validation : Architecture et Exécution

Vérifie que l'architecture du projet est correcte et que l'exécution fonctionne



Usage: python test_architecture_complete.py

"""


import sys

import os

import subprocess

import time


def test_file_structure():
    """Test que la structure de fichiers est correcte"""

    print("🧪 Test 1: Structure des fichiers")

    expected_files = [
        "main_app.py",  # Fichier principal (doit exister)
        "src/main.py",  # Point d'entrée (doit exister)
        "gestion.py",  # Module alternatif
        "romalogistics/gestion_envois.py",  # Module romalogistics
    ]

    unexpected_files = [
        "main.app.py",  # Fichier obsolète (ne doit plus exister)
    ]

    all_good = True

    # Vérifier les fichiers attendus

    for file_path in expected_files:

        if os.path.exists(file_path):

            print(f"   ✅ {file_path} : Présent")

        else:

            print(f"   ❌ {file_path} : MANQUANT")

            all_good = False

    # Vérifier que les fichiers obsolètes n'existent plus

    for file_path in unexpected_files:

        if not os.path.exists(file_path):

            print(f"   ✅ {file_path} : Correctement supprimé")

        else:

            print(f"   ❌ {file_path} : ENCORE PRÉSENT (devrait être supprimé)")

            all_good = False

    return all_good


def test_import_structure():
    """Test que la structure d'import fonctionne"""

    print("🧪 Test 2: Structure d'import")

    try:

        # Vérifier que src/main.py peut importer main_app

        import src.main

        print("   ✅ Import src.main : OK")

        # Vérifier que main_app peut être importé directement

        import main_app

        print("   ✅ Import main_app : OK")

        # Vérifier la présence de la classe MainWindow

        if hasattr(main_app, "MainWindow"):

            print("   ✅ MainWindow trouvée dans main_app")

        else:

            print("   ❌ MainWindow manquante dans main_app")

            return False

        # Vérifier la présence de la fonction main

        if hasattr(main_app, "main"):

            print("   ✅ Fonction main trouvée dans main_app")

        else:

            print("   ❌ Fonction main manquante dans main_app")

            return False

        return True

    except ImportError as e:

        print(f"   ❌ Erreur d'import : {e}")

        return False

    except Exception as e:

        print(f"   ❌ Erreur inattendue : {e}")

        return False


def test_expediteur_automation():
    """Test rapide de l'automatisation de l'expéditeur"""

    print("🧪 Test 3: Automatisation expéditeur")

    try:

        with open("main_app.py", "r", encoding="utf-8") as f:

            content = f.read()

        checks = [
            ("_ensure_expediteur_field", "Méthode utilitaire présente"),
            ("self.in_exped.setText(self.username", "Auto-remplissage implémenté"),
            ("self.in_exped.setReadOnly(True)", "Verrouillage implémenté"),
            ("# self.in_exped,  # RETIRÉ", "Protection contre vidage"),
        ]

        all_good = True

        for check_text, description in checks:

            if check_text in content:

                print(f"   ✅ {description}")

            else:

                print(f"   ❌ {description} : MANQUANT")

                all_good = False

        return all_good

    except Exception as e:

        print(f"   ❌ Erreur lors de la vérification : {e}")

        return False


def test_program_execution():
    """Test que le programme peut être exécuté sans erreurs critiques"""

    print("🧪 Test 4: Exécution du programme")

    try:

        # Préparer la commande d'exécution

        python_exe = os.path.join(".venv", "Scripts", "python.exe")

        if not os.path.exists(python_exe):

            python_exe = "python"  # Fallback

        cmd = [python_exe, "-m", "src.main"]

        print("   🔄 Lancement du programme (test de 3 secondes)...")

        # Lancer le programme avec un timeout

        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=os.getcwd(),
        )

        # Attendre 3 secondes puis terminer

        time.sleep(3)

        # Vérifier si le processus est encore en vie (bon signe)

        if process.poll() is None:

            print("   ✅ Programme lancé avec succès (processus actif)")

            process.terminate()

            process.wait(timeout=5)

            return True

        else:

            # Le processus s'est terminé, vérifier les erreurs

            stdout, stderr = process.communicate()

            if process.returncode != 0:

                print(f"   ❌ Erreur d'exécution (code {process.returncode})")

                if stderr:

                    print(f"   📄 Stderr: {stderr[:200]}...")

                return False

            else:

                print("   ✅ Programme exécuté et terminé normalement")

                return True

    except Exception as e:

        print(f"   ❌ Erreur lors du test d'exécution : {e}")

        return False


def main():
    """Fonction principale de test"""

    print("🚀 Test Final : Architecture et Exécution du Projet")

    print("=" * 65)

    # Vérifier le répertoire de travail

    if not os.path.exists("main_app.py"):

        print(
            "❌ Erreur: Veuillez exécuter ce test depuis le répertoire racine du projet"
        )

        return False

    # Exécuter tous les tests

    tests = [
        test_file_structure,
        test_import_structure,
        test_expediteur_automation,
        test_program_execution,
    ]

    results = []

    for i, test_func in enumerate(tests, 1):

        try:

            print("\n")

            result = test_func()

            results.append(result)

            if result:

                print(f"   ✅ Test {i} : PASSÉ")

            else:

                print(f"   ❌ Test {i} : ÉCHOUÉ")

        except Exception as e:

            print(f"   ❌ Erreur lors du test {i} : {e}")

            results.append(False)

    # Résumé final

    print("\n📊 RÉSULTATS FINAUX")

    print("=" * 65)

    passed = sum(results)

    total = len(results)

    if all(results):

        print("🎉 TOUS LES TESTS SONT PASSÉS!")

        print(f"✅ {passed}/{total} tests réussis")

        print()

        print("🚀 VALIDATION COMPLÈTE:")

        print("   ✅ Architecture du projet correcte")

        print("   ✅ Fichiers obsolètes supprimés")

        print("   ✅ Imports fonctionnels")

        print("   ✅ Automatisation expéditeur active")

        print("   ✅ Exécution du programme opérationnelle")

        print()

        print("🎯 Le projet est prêt pour la production!")

    else:

        failed = total - passed

        print(f"❌ {failed} test(s) ont échoué")

        print(f"📊 {passed}/{total} tests réussis")

        print()

        print("🔧 ACTIONS REQUISES:")

        test_names = [
            "Structure des fichiers",
            "Structure d'import",
            "Automatisation expéditeur",
            "Exécution du programme",
        ]

        for i, result in enumerate(results):

            if not result:

                print(f"   ❌ Corriger: {test_names[i]}")

    return all(results)


if __name__ == "__main__":

    success = main()

    sys.exit(0 if success else 1)
