# -*- coding: utf-8 -*-
"""
Agent Code Mentor - Point d'entrée robuste pour l'application Suivi
Remplacement de l'interpréteur par défaut avec configuration forcée VS Code
"""

# Agent Code Mentor - Remplacement de l'interpréteur par défaut
import sys
import os
from pathlib import Path

# Ajoute la racine du projet au sys.path pour permettre les importations de modules
project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Ajoute le chemin du venv au PATH si l'activation échoue dans VS Code (Windows)
# Assurez-vous que le chemin est correct. Si le venv est dans le dossier principal du projet
venv_path = Path(project_root) / "venv" / "Scripts"
if venv_path.exists():
    sys.path.insert(0, str(venv_path))

# Configuration d'environnement pour éviter les blocages VS Code
os.environ["PYTHONPATH"] = project_root
os.environ["PYTHONUNBUFFERED"] = "1"


def run_application():
    """
    Agent Code Mentor - Charge et exécute l'application principale avec gestion d'erreurs robuste.
    """
    try:
        print("🚀 Agent Code Mentor - Initialisation de l'application...")

        # Importe le module principal de l'application
        import main_app

        print("✅ Module main_app importé avec succès")

        # Appelle la fonction main de l'application
        main_app.main()
        print("✅ Application lancée avec succès")

    except ImportError as e:
        print(f"❌ Erreur d'importation: {e}")
        print(
            "💡 Suggestion: Vérifier l'installation des dépendances (pip install -r requirements.txt)"
        )
    except Exception as e:
        print(f"Erreur fatale au lancement: {e}")


if __name__ == "__main__":
    run_application()
