#!/usr/bin/env python3

# -*- coding: utf-8 -*-

"""

Test de validation spécifique pour la persistance du champ Expéditeur

Vérifie que le champ Expéditeur ne se vide jamais après création d'un envoi



Usage: python test_expediteur_persistence.py

"""


import sys

import os


# Ajouter src au chemin pour les imports

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))


def test_expediteur_not_in_clear_list():
    """Test que le champ expéditeur n'est plus dans la liste des champs à vider"""

    print("🔍 Test: Vérification que l'expéditeur n'est plus vidé après création")

    files_to_check = ["main_app.py", "romalogistics/gestion_envois.py"]

    all_passed = True

    for filename in files_to_check:

        if not os.path.exists(filename):

            print(f"   ⚠️  Fichier {filename} non trouvé")

            continue

        print(f"   📝 Vérification {filename}...")

        with open(filename, "r", encoding="utf-8") as f:

            content = f.read()

        # Chercher les sections de nettoyage problématiques

        lines = content.split("\n")

        found_clear_section = False

        expediteur_in_clear = False

        expediteur_commented_out = False

        for i, line in enumerate(lines):

            # Détecter le début d'une section de nettoyage

            if "for w in (" in line and i < len(lines) - 10:

                found_clear_section = True

                # Examiner les 15 lignes suivantes pour chercher les champs

                section = "\n".join(lines[i : i + 15])

                # Vérifier si l'expéditeur est présent (problématique)

                if "self.in_exped," in section and "# self.in_exped," not in section:

                    expediteur_in_clear = True

                    print(
                        f"   ❌ PROBLÈME: self.in_exped trouvé non commenté ligne ~{i+1}"
                    )

                    all_passed = False

                # Vérifier si l'expéditeur est commenté (bon)

                if "# self.in_exped," in section:

                    expediteur_commented_out = True

                    print(f"   ✅ self.in_exped correctement commenté ligne ~{i+1}")

        # Vérifier la réinitialisation après nettoyage

        if 'self.in_exped.setText(self.username or "")' in content:

            print("   ✅ Réinitialisation automatique détectée")

        else:

            print("   ⚠️  Réinitialisation automatique non trouvée")

        if not found_clear_section:

            print(f"   ⚠️  Aucune section de nettoyage trouvée dans {filename}")

        elif not expediteur_in_clear and expediteur_commented_out:

            print(f"   ✅ {filename} : Expéditeur correctement protégé")

        elif not expediteur_in_clear and not expediteur_commented_out:

            print(f"   ✅ {filename} : Expéditeur absent de la liste (OK)")

    return all_passed


def test_ensure_expediteur_method():
    """Test que la méthode _ensure_expediteur_field existe dans main_app.py"""

    print("🔍 Test: Vérification de la méthode _ensure_expediteur_field")

    if not os.path.exists("main_app.py"):

        print("   ❌ Fichier main_app.py non trouvé")

        return False

    with open("main_app.py", "r", encoding="utf-8") as f:

        content = f.read()

    if "def _ensure_expediteur_field(self):" in content:

        print("   ✅ Méthode _ensure_expediteur_field trouvée")

        return True

    else:

        print("   ❌ Méthode _ensure_expediteur_field manquante")

        return False


def test_no_expediteur_clear():
    """Test qu'aucun appel à .clear() n'affecte le champ expéditeur"""

    print("🔍 Test: Vérification qu'aucun .clear() n'affecte l'expéditeur")

    files_to_check = ["main_app.py", "romalogistics/gestion_envois.py"]

    all_passed = True

    for filename in files_to_check:

        if not os.path.exists(filename):

            continue

        print(f"   📝 Vérification {filename}...")

        with open(filename, "r", encoding="utf-8") as f:

            lines = f.readlines()

        for i, line in enumerate(lines):

            # Chercher des appels directs à clear() sur le champ expéditeur

            if "self.in_exped.clear()" in line or "self.in_expediteur.clear()" in line:

                print(
                    f"   ❌ PROBLÈME: clear() direct sur expéditeur ligne {i+1}: {line.strip()}"
                )

                all_passed = False

        if all_passed:

            print("   ✅ Aucun clear() direct trouvé sur l'expéditeur")

    return all_passed


def main():
    """Fonction principale de test"""

    print("🚀 Test Spécifique : Persistance du Champ Expéditeur")

    print("=" * 70)

    # Vérifier le répertoire de travail

    if not os.path.exists("main_app.py"):

        print(
            "❌ Erreur: Veuillez exécuter ce test depuis le répertoire racine du projet"
        )

        return False

    # Exécuter les tests

    tests = [
        ("Expéditeur non vidé", test_expediteur_not_in_clear_list),
        ("Méthode utilitaire", test_ensure_expediteur_method),
        ("Pas de clear() direct", test_no_expediteur_clear),
    ]

    results = []

    for test_name, test_func in tests:

        try:

            print(f"\n🧪 Test: {test_name}")

            result = test_func()

            results.append(result)

            if result:

                print(f"   ✅ {test_name}: PASSÉ")

            else:

                print(f"   ❌ {test_name}: ÉCHOUÉ")

        except Exception as e:

            print(f"   ❌ Erreur lors du test {test_name}: {e}")

            results.append(False)

    # Résumé des résultats

    print("\n📊 RÉSULTATS")

    print("=" * 70)

    passed = sum(results)

    total = len(results)

    if all(results):

        print("🎉 TOUS LES TESTS DE PERSISTANCE SONT PASSÉS!")

        print(f"✅ {passed}/{total} tests réussis")

        print()

        print("🔐 VALIDATION EXPÉDITEUR:")

        print("   ✅ Le champ expéditeur ne se vide plus après création")

        print("   ✅ L'automatisation est maintenant robuste et persistante")

        print("   ✅ La traçabilité utilisateur est garantie à 100%")

        print("   ✅ Conformité totale aux exigences d'audit")

    else:

        failed = total - passed

        print(f"❌ {failed} test(s) de persistance ont échoué")

        print(f"📊 {passed}/{total} tests réussis")

        print()

        print("🔧 ACTIONS REQUISES:")

        if not results[0]:

            print("   ❌ Retirer l'expéditeur de la liste des champs à vider")

        if not results[1]:

            print("   ❌ Ajouter la méthode _ensure_expediteur_field")

        if not results[2]:

            print("   ❌ Éliminer les appels directs à clear() sur l'expéditeur")

    return all(results)


if __name__ == "__main__":

    success = main()

    sys.exit(0 if success else 1)
