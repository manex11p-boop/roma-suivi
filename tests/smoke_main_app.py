#!/usr/bin/env python3
"""
tests/smoke_main_app.py - Tests fumée pour main_app.py

Vérifie que l'application peut être importée et instanciée sans erreur.
"""

import os
import sys
from pathlib import Path

def test_import_main_app():
    """Test que main_app.py peut être importé sans erreur."""
    try:
        # Ajouter le répertoire racine au path
        root_dir = Path(__file__).parent.parent
        if str(root_dir) not in sys.path:
            sys.path.insert(0, str(root_dir))

        # Importer main_app
        import main_app
        print("✅ Import main_app.py réussi")
        return True
    except Exception as e:
        print(f"❌ Erreur import main_app.py: {e}")
        return False

def test_create_minimal_envoi():
    """Test création d'un envoi minimal via LocalRepository."""
    try:
        from src.data.local_repository import LocalRepository

        # Créer une instance
        repo = LocalRepository()

        # Payload minimal
        payload = {
            "type": "Pièces",
            "reference": "REF-OK-777",
            "quantite_prevue": 55,
        }

        # Créer l'envoi
        envoi_id = repo.create_envoi(payload)
        print(f"✅ Création envoi réussie: {envoi_id}")

        # Vérifier qu'il apparaît dans la liste
        envois = repo.get_all_envois()
        found = any(e.get("id") == envoi_id for e in envois)
        if found:
            print("✅ Envoi visible dans la liste")
        else:
            print("❌ Envoi non trouvé dans la liste")
            return False

        # Tester mark_received
        envoi = next((e for e in envois if e.get("id") == envoi_id), None)
        if envoi:
            success, error = repo.mark_received(envoi_id, 50, "Test User", "Test comment", "Conforme")
            if success:
                print("✅ Mark received réussi")
            else:
                print(f"❌ Mark received échoué: {error}")
                return False

        # Tester suppression
        success, error = repo.delete_envoi_safe(envoi_id)
        if success:
            print("✅ Suppression réussie")
        else:
            print(f"❌ Suppression échouée: {error}")
            return False

        return True

    except Exception as e:
        print(f"❌ Erreur test création envoi: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Fonction principale des tests."""
    print("🚀 Démarrage tests fumée main_app.py")
    print("=" * 50)

    results = []

    # Test 1: Import
    results.append(("Import main_app.py", test_import_main_app()))

    # Test 2: Création envoi
    results.append(("Création envoi minimal", test_create_minimal_envoi()))

    print("=" * 50)

    # Résumé
    passed = sum(1 for _, success in results if success)
    total = len(results)

    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")

    print("=" * 50)
    print(f"Résultat: {passed}/{total} tests réussis")

    if passed == total:
        print("🎉 Tous les tests fumée réussis !")
        return 0
    else:
        print("⚠️ Certains tests ont échoué")
        return 1

if __name__ == "__main__":
    sys.exit(main())
