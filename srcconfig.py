# -*- coding: utf-8 -*-


# ---------------------------------------------------------------------------
# Chargement .env
# ---------------------------------------------------------------------------
if load_dotenv and find_dotenv:
load_dotenv(find_dotenv(), override=True)




def _env_bool(name: str, default: bool = False) -> bool:
v = os.getenv(name)
if v is None:
return default
return str(v).strip().lower() in ("1", "true", "yes", "on")




def _resolve_to_root(p: str | os.PathLike[str]) -> Path:
"""Résout un chemin relatif vers la racine du projet; accepte aussi un chemin absolu."""
p = Path(p)
if not p.is_absolute():
p = ROOT_DIR / p
return p.resolve()




# ---------------------------------------------------------------------------
# Variables principales
# ---------------------------------------------------------------------------
# IMPORTANT: ROMA_DATASTORE reste en 'sqlite' pour toute la phase locale
ROMA_DATASTORE: str = os.getenv("ROMA_DATASTORE", "sqlite").strip().lower()


# Fichier SQLite local (par défaut: <racine>/roma.db)
DB_PATH: Path = _resolve_to_root(os.getenv("DB_PATH", "roma.db"))


# Dossiers utiles
LOG_DIR: Path = _resolve_to_root(os.getenv("LOG_DIR", ROOT_DIR / "logs"))
EXPORT_DIR: Path = _resolve_to_root(os.getenv("EXPORT_DIR", ROOT_DIR / "dist" / "exports"))


# Debug
APP_DEBUG: bool = _env_bool("APP_DEBUG", False)


# Paramètres métiers de base (optionnel, utile pour homogénéiser l'app)
DATE_FORMAT: str = os.getenv("DATE_FORMAT", "%Y-%m-%d")
ALLOWED_STATUSES: tuple[str, ...] = (
"Nouveau", "En attente", "Action requise", "Conforme"
)




# ---------------------------------------------------------------------------
# Initialisation: création des dossiers
# ---------------------------------------------------------------------------
for _d in (LOG_DIR, EXPORT_DIR):
_d.mkdir(parents=True, exist_ok=True)




# ---------------------------------------------------------------------------
# Utilitaires
# ---------------------------------------------------------------------------


def project_root() -> Path:
"""Retourne la racine du projet."""
return ROOT_DIR




def db_file() -> Path:
"""Retourne le chemin absolu du fichier SQLite local."""
return DB_PATH




if __name__ == "__main__":
# Petit test manuel: py -m src.config ou python -m src.config
print("[config] ROOT_DIR =", ROOT_DIR)
print("[config] ROMA_DATASTORE=", ROMA_DATASTORE)
print("[config] DB_PATH =", DB_PATH)
print("[config] LOG_DIR =", LOG_DIR, "exists=", LOG_DIR.exists())
print("[config] EXPORT_DIR =", EXPORT_DIR, "exists=", EXPORT_DIR.exists())
print("[config] APP_DEBUG =", APP_DEBUG)
print("[config] DATE_FORMAT =", DATE_FORMAT)
print("[config] STATUSES =", ALLOWED_STATUSES)