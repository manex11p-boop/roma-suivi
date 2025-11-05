# -*- coding: utf-8 -*-

"""

Compile proprement tous les .py du projet (cross-platform).

Affiche un récapitulatif clair des erreurs si présentes.

"""

import sys

import compileall

import pathlib


ROOT = pathlib.Path(__file__).resolve().parents[1]  # racine projet

exclude_dirs = {".venv", "venv", "__pycache__", ".git", "snapshots", "_restore_backups"}


def _rx(path: pathlib.Path) -> bool:

    parts = set(p.name for p in path.parents) | {path.name}

    return not (parts & exclude_dirs)


ok = compileall.compile_dir(
    str(ROOT),
    maxlevels=20,
    quiet=1,  # moins verbeux, erreurs seulement
    rx=None,  # pas de regex d'exclusion ici
    force=False,
)


print("✅ compileall: OK" if ok else "❌ compileall: erreurs détectées")

sys.exit(0 if ok else 1)
