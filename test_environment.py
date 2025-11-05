#!/usr/bin/env python3

"""Test simple pour vérifier l'environnement Python."""


import sys

import os

from pathlib import Path


print("=== Test Environment Python ===")

print(f"✅ Version Python: {sys.version}")

print(f"✅ Exécutable: {sys.executable}")

print(f"✅ Répertoire de travail: {os.getcwd()}")

print(f"✅ PATH Python: {sys.path[0]}")


# Test d'import de dépendances du projet

try:

    from PyQt5 import QtCore

    print(f"✅ PyQt5 version: {QtCore.QT_VERSION_STR}")

except ImportError as e:

    print(f"❌ Erreur PyQt5: {e}")


try:

    import src.config

    print("✅ Import src.config: OK")

except ImportError as e:

    print(f"❌ Erreur src.config: {e}")


# Vérifier si on est dans un venv

in_venv = hasattr(sys, "real_prefix") or (
    hasattr(sys, "base_prefix") and sys.base_prefix != sys.prefix
)

print(f"✅ Dans venv: {in_venv}")


if Path(".venv").exists():

    print("✅ Dossier .venv détecté")

else:

    print("❌ Dossier .venv non trouvé")


print("=== Test terminé ===")
