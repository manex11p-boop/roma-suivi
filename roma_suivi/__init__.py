from __future__ import annotations

"""Package principal de l'application ROMA Suivi / Logistics."""

# ruff: noqa: E402
from importlib.metadata import version, PackageNotFoundError

__all__ = ["__version__"]

try:
    __version__ = version("roma_suivi")
except PackageNotFoundError:  # pragma: no cover - en mode dev
    __version__ = "0.1.0"
