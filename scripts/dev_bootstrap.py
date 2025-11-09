#!/usr/bin/env python3
"""
Script de bootstrap de développement pour ROMA Suivi
Automatise: migration → tests → lancement de l'application
"""

import importlib.util
import subprocess
import sys
from datetime import datetime
from pathlib import Path


def print_section(title, char="=", width=60):
    """Affiche une section formatée"""
    print(f"\n{char * width}")
    print(f" {title} ".center(width, char))
    print(f"{char * width}")


def print_step(step_num, description):
    """Affiche une étape numérotée"""
    print(f"\n🔹 [{step_num}] {description}")


def run_migration():
    """Étape 1: Exécute la migration des champs de réception"""
    print_step(1, "Migration des champs de réception")

    try:
        # Importer et exécuter la migration
        migration_path = Path(__file__).parent / "migrate_reception_fields.py"

        if not migration_path.exists():
            print(f"❌ Fichier de migration non trouvé: {migration_path}")
            return False

        # Charger le module dynamiquement
        spec = importlib.util.spec_from_file_location("migrate_reception_fields", migration_path)
        migration_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(migration_module)

        # Exécuter la fonction main si elle existe
        if hasattr(migration_module, "main"):
            print("   ▶️  Exécution de la migration...")
            migration_module.main()
            print("   ✅ Migration terminée avec succès")
            return True
        else:
            print("   ⚠️  Aucune fonction main() trouvée dans le script de migration")
            print("   ▶️  Exécution directe du script...")

            # Fallback: exécution en subprocess
            result = subprocess.run(
                [sys.executable, str(migration_path)],
                capture_output=True,
                text=True,
                cwd=Path(__file__).parent.parent,
            )

            if result.returncode == 0:
                print("   ✅ Migration exécutée avec succès")
                if result.stdout:
                    print(f"   📄 Sortie: {result.stdout.strip()}")
                return True
            else:
                print(f"   ❌ Échec de la migration (code {result.returncode})")
                if result.stderr:
                    print(f"   ❌ Erreur: {result.stderr.strip()}")
                return False

    except Exception as e:
        print(f"   ❌ Erreur lors de l'exécution de la migration: {e}")
        return False


def run_tests():
    """Étape 2: Exécute les tests avec pytest"""
    print_step(2, "Exécution des tests")

    try:
        print("   ▶️  Lancement de pytest...")

        # Exécuter pytest avec options optimisées
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                "-q",  # Mode silencieux
                "--tb=short",  # Traceback court
                "--maxfail=5",  # Arrêt après 5 échecs
                "tests/",  # Répertoire de tests
                "--ignore=snapshots",  # Ignorer les snapshots
                "--ignore=_backups",  # Ignorer les backups
            ],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent.parent,
        )

        if result.returncode == 0:
            print("   ✅ Tests passés avec succès")
            if result.stdout:
                # Extraire les statistiques de réussite
                lines = result.stdout.strip().split("\n")
                summary_line = [
                    line
                    for line in lines
                    if "passed" in line
                    and ("error" in line or "failed" in line or line.endswith("passed"))
                ]
                if summary_line:
                    print(f"   📊 Résultat: {summary_line[-1]}")
            return True
        else:
            print(f"   ❌ Tests échoués (code {result.returncode})")

            # Afficher les erreurs principales
            if result.stdout:
                print("   📄 Sortie des tests:")
                # Limiter l'affichage aux lignes importantes
                lines = result.stdout.split("\n")
                error_lines = []
                for line in lines:
                    if any(
                        keyword in line.lower()
                        for keyword in ["failed", "error", "traceback", "assert"]
                    ):
                        error_lines.append(line)

                if error_lines:
                    for line in error_lines[:10]:  # Limiter à 10 lignes
                        print(f"      {line}")
                    if len(error_lines) > 10:
                        print(f"      ... et {len(error_lines) - 10} autres erreurs")

            if result.stderr:
                print(f"   ❌ Erreur stderr: {result.stderr.strip()}")

            return False

    except Exception as e:
        print(f"   ❌ Erreur lors de l'exécution des tests: {e}")
        return False


def launch_app():
    """Étape 3: Lance l'application principale"""
    print_step(3, "Lancement de l'application")

    try:
        print("   ▶️  Démarrage de ROMA Suivi...")

        # Lancer l'application en arrière-plan
        result = subprocess.Popen(
            [sys.executable, "-m", "src.main"], cwd=Path(__file__).parent.parent
        )

        print(f"   ✅ Application lancée (PID: {result.pid})")
        print("   📱 Interface utilisateur en cours de chargement...")
        print("   💡 Vérifiez que l'application se lance correctement")

        return True

    except Exception as e:
        print(f"   ❌ Erreur lors du lancement de l'application: {e}")
        return False


def main():
    """Point d'entrée principal du bootstrap"""

    print_section("🚀 ROMA Suivi - Bootstrap de Développement")
    print(f"📅 Démarré le: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"📁 Répertoire: {Path(__file__).parent.parent}")

    # Vérifier que nous sommes dans le bon répertoire
    project_root = Path(__file__).parent.parent
    if not (project_root / "src").exists():
        print("❌ Erreur: Le répertoire src/ n'existe pas. Êtes-vous dans le bon projet ?")
        sys.exit(1)

    success_steps = []

    # Étape 1: Migration
    if run_migration():
        success_steps.append("Migration")
    else:
        print("\n❌ ÉCHEC: La migration a échoué")
        print("💡 Vérifiez les logs ci-dessus et corrigez les erreurs")
        sys.exit(1)

    # Étape 2: Tests
    if run_tests():
        success_steps.append("Tests")
    else:
        print("\n⚠️  ATTENTION: Les tests ont échoué")
        print(
            "💡 Vous pouvez continuer le développement mais il est recommandé de corriger les tests"
        )

        # Demander confirmation pour continuer malgré les tests en échec
        try:
            response = input(
                "\n❓ Voulez-vous lancer l'application malgré les tests en échec ? (y/N): "
            )
            if response.lower() not in ["y", "yes", "oui"]:
                print("🛑 Bootstrap interrompu par l'utilisateur")
                sys.exit(1)
        except KeyboardInterrupt:
            print("\n🛑 Bootstrap interrompu par l'utilisateur")
            sys.exit(1)

    # Étape 3: Lancement application
    if launch_app():
        success_steps.append("Lancement")
    else:
        print("\n❌ ÉCHEC: Impossible de lancer l'application")
        print("💡 Vérifiez les dépendances et la configuration")
        sys.exit(1)

    # Résumé final
    print_section("✅ Bootstrap Terminé avec Succès", "🎉")
    print(f"📊 Étapes réussies: {', '.join(success_steps)}")
    print("🎯 L'application ROMA Suivi est prête pour le développement !")
    print("\n💡 Prochaines étapes:")
    print("   - Vérifiez que l'interface se charge correctement")
    print("   - Testez les fonctionnalités de réception")
    print("   - Consultez les logs si nécessaire")


if __name__ == "__main__":
    main()
