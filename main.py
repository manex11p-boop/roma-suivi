from __future__ import annotations
import sys
import pathlib
import importlib
import glob
from PyQt5.QtWidgets import QApplication

ROOT = pathlib.Path(__file__).resolve().parent
SRC = ROOT / "src"
for p in (ROOT, SRC):
    if p.exists() and str(p) not in sys.path:
        sys.path.insert(0, str(p))

CANDIDATES = [
    ("src.main_app", "main"),  # notre squelette standard
    ("main_app", "main"),
    ("src.roma_suivimain_window", None),  # ton projet actuel probable
    ("roma_suivimain_window", None),
]


def launch_from_module(modname: str, entry: str | None):
    m = importlib.import_module(modname)
    if entry and hasattr(m, entry):
        return getattr(m, entry)()
    # Si le module expose une MainWindow, on la lance
    if hasattr(m, "MainWindow"):
        app = QApplication(sys.argv)
        win = m.MainWindow()
        win.show()
        return app.exec_()
    # Sinon, on tente des entrées usuelles
    for name in ("run", "start", "bootstrap"):
        if hasattr(m, name) and callable(getattr(m, name)):
            return getattr(m, name)()
    raise ImportError(f"Aucun point d'entrée utilisable dans {modname}")


if __name__ == "__main__":
    last_err = None
    for mod, entry in CANDIDATES:
        try:
            raise SystemExit(launch_from_module(mod, entry))
        except Exception as e:
            last_err = e

    # Dernier recours : scanner tout fichier *main*.py sous le dossier
    for path in glob.glob(str(ROOT / "**/*main*.py"), recursive=True):
        mod = pathlib.Path(path).relative_to(ROOT).with_suffix("")
        modname = ".".join(mod.parts)
        try:
            raise SystemExit(launch_from_module(modname, None))
        except Exception as e:
            last_err = e

    raise SystemExit(
        f"Impossible de trouver un point d'entrée. Dernière erreur: {last_err}"
    )
