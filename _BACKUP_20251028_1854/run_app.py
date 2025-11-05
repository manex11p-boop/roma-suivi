# -*- coding: utf-8 -*-

"""

Point d'entrée principal pour lancer l'application Suivi.

"""

import sys

import os


# Ajoute la racine du projet au sys.path pour permettre les importations de modules

project_root = os.path.dirname(os.path.abspath(__file__))

if project_root not in sys.path:

    sys.path.insert(0, project_root)


def run_application():
    """

    Charge et exécute l'application principale.

    """

    try:

        # Importe le module principal de l'application

        import main_app

        # Appelle la fonction main de l'application

        main_app.main()

    except ImportError as e:

        print(f"Erreur d'importation: {e}")

    except Exception as e:

        print(f"Erreur fatale au lancement: {e}")


if __name__ == "__main__":

    run_application()
