#!/usr/bin/env python3
"""
Test fumée rapide: vérifier que l'app démarre sans crasher
et que les wrappers delete_envoi_safe existent.
"""

import sys
import os

# Ajouter le répertoire parent au PYTHONPATH
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_imports():
    """Vérifie que tous les imports critiques fonctionnent"""
    print("🔍 Test des imports...")

    try:
        from src.data.local_repository import LocalRepository
        print("  ✅ LocalRepository importé")
    except ImportError as e:
        print(f"  ❌ Erreur import LocalRepository: {e}")
        return False

    try:
        import main_app
        print("  ✅ main_app importé")
    except ImportError as e:
        print(f"  ❌ Erreur import main_app: {e}")
        return False

    return True


def test_delete_envoi_safe_exists():
    """Vérifie que delete_envoi_safe existe dans LocalRepository"""
    print("\n🔍 Test de l'existence de delete_envoi_safe...")

    from src.data.local_repository import LocalRepository

    # Vérifier que la méthode existe
    if hasattr(LocalRepository, "delete_envoi_safe"):
        print("  ✅ LocalRepository.delete_envoi_safe existe")
    else:
        print("  ❌ LocalRepository.delete_envoi_safe MANQUANT")
        return False

    if hasattr(LocalRepository, "delete_envoi"):
        print("  ✅ LocalRepository.delete_envoi existe")
    else:
        print("  ❌ LocalRepository.delete_envoi MANQUANT")
        return False

    return True


def test_adapter_wrappers():
    """Vérifie que les adaptateurs ont les wrappers"""
    print("\n🔍 Test des wrappers dans main_app...")

    with open("main_app.py", "r", encoding="utf-8") as f:
        content = f.read()

    # Compter les occurrences de delete_envoi_safe
    count = content.count("def delete_envoi_safe")

    if count >= 2:
        print(f"  ✅ {count} wrappers delete_envoi_safe trouvés (SQLite + Supabase)")
    else:
        print(f"  ❌ Seulement {count} wrapper(s) trouvé(s), attendu: >= 2")
        return False

    # Vérifier la protection try/except dans l'UI
    if "[DELETE-SAFE] exception absorbée" in content:
        print("  ✅ Protection UI avec [DELETE-SAFE] trouvée")
    else:
        print("  ⚠️  Protection UI [DELETE-SAFE] non trouvée")

    return True


def test_repository_wrapper():
    """Vérifie que le wrapper LocalRepository fonctionne"""
    print("\n🔍 Test du wrapper LocalRepository...")

    from src.data.local_repository import LocalRepository
    import tempfile
    import sqlite3

    # Créer une base temporaire
    with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".db") as f:
        db_path = f.name

    try:
        # Créer la table minimale
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE envois (
                id TEXT PRIMARY KEY,
                deleted_at REAL,
                synced INTEGER DEFAULT 0,
                updated_at REAL
            )
        """
        )
        conn.commit()
        conn.close()

        # Créer le repository
        repo = LocalRepository(db_path=db_path)

        # Tester delete_envoi_safe avec un ID invalide
        # NE DEVRAIT PAS crasher, juste retourner (False, message)
        try:
            ok, err = repo.delete_envoi_safe("env_inexistant", soft=True)

            if ok is False and err is not None:
                print(f"  ✅ Wrapper fonctionne: ok={ok}, err={err[:50]}...")
                return True
            else:
                print(f"  ❌ Résultat inattendu: ok={ok}, err={err}")
                return False

        except Exception as e:
            print(f"  ❌ Exception levée: {e}")
            return False

    finally:
        # Nettoyer
        if os.path.exists(db_path):
            os.remove(db_path)


def main():
    """Exécute tous les tests"""
    print("=" * 60)
    print("🧪 TEST FUMÉE: delete_envoi_safe")
    print("=" * 60)

    results = []

    results.append(("Imports", test_imports()))
    results.append(("Méthodes LocalRepository", test_delete_envoi_safe_exists()))
    results.append(("Wrappers Adapters", test_adapter_wrappers()))
    results.append(("Wrapper Repository", test_repository_wrapper()))

    print("\n" + "=" * 60)
    print("📊 RÉSULTATS")
    print("=" * 60)

    all_passed = True
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {name}")
        if not passed:
            all_passed = False

    print("=" * 60)

    if all_passed:
        print("\n🎉 TOUS LES TESTS PASSENT!")
        print("L'application peut démarrer sans crasher.")
        return 0
    else:
        print("\n❌ CERTAINS TESTS ONT ÉCHOUÉ")
        print("Vérifiez les erreurs ci-dessus.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
