# -*- coding: utf-8 -*-

import sys

import os


# Ajoute la racine du projet au sys.path pour permettre l'import de main_app

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

if project_root not in sys.path:

    sys.path.insert(0, project_root)


# Importe le module principal de l'application

# Il est attendu que ce fichier soit à la racine du projet

try:

    import main_app

except ImportError:

    print("ERREUR: Impossible de trouver main_app.py à la racine du projet.")

    print("Vérifiez que le fichier existe et que le chemin est correct.")

    sys.exit(1)


def main():
    """

    Point d'entrée qui délègue l'exécution à la fonction main

    de l'application principale.

    """

    main_app.main()


if __name__ == "__main__":

    main()
