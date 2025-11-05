# -*- coding: utf-8 -*-

# src/tools/auto_backup.py

import os

import sys

import time

import json

import subprocess

import pathlib


ROOT = pathlib.Path(__file__).resolve().parents[1]

BACKUPS_DIR = ROOT.parent / "_backups"

STAMP_FILE = BACKUPS_DIR / "_LAST_AUTOBACKUP.json"

MIN_INTERVAL_SEC = 30 * 60  # 30 minutes


def _python_exec() -> str:

    # Utilise l'interprà©teur courant (venv) pour lancer le sous-processus

    return sys.executable


def _recent_enough() -> bool:

    try:

        if not STAMP_FILE.exists():

            return False

        data = json.loads(STAMP_FILE.read_text(encoding="utf-8") or "{}")

        ts = float(data.get("ts", 0))

        return (time.time() - ts) < MIN_INTERVAL_SEC

    except Exception:

        return False


def _write_stamp() -> None:

    try:

        BACKUPS_DIR.mkdir(parents=True, exist_ok=True)

        STAMP_FILE.write_text(json.dumps({"ts": time.time()}), encoding="utf-8")

    except Exception:

        pass


def trigger_backup_async() -> bool:
    """

    Lance 'backup_project.py' en sous-processus non bloquant.

    Retourne True si dà©clenchà©, False si ignorà© (trop rà©cent).

    """

    try:

        if _recent_enough():

            print("[auto-backup] ignorà© (trop rà©cent)")

            return False

        py = _python_exec()

        script = str(ROOT.parent / "backup_project.py")

        # Dà©marre sans attendre la fin (detach)

        flags = {}

        if os.name == "nt":

            DETACHED_PROCESS = 0x00000008

            CREATE_NEW_PROCESS_GROUP = 0x00000200

            flags["creationflags"] = DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP

        subprocess.Popen([py, script], cwd=str(ROOT.parent), **flags)

        _write_stamp()

        print("[auto-backup] dà©clenchà©")

        return True

    except Exception as e:

        print("[auto-backup] erreur:", e)

        return False
