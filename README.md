# ROMA Suivi / Logistics

Application de suivi logistique multi-postes avec synchronisation cloud Supabase et cache local SQLite.

## Fonctionnalités clés

- Client lourd PyQt5 compatible Windows (Python 3.11+).
- Mode hors-ligne : stockage SQLite local (`data/db/roma.db`) avec file de mutations.
- Synchronisation Supabase (Postgres) dès que la connectivité revient.
- Gestion des envois : création, modification, suppression, duplication (à compléter), import CSV, export Excel.
- Coloration conditionnelle des statuts, badge URGENT, calcul des retards.
- Journalisation rotative locale et audit cloud.
- Scripts PowerShell pour l'initialisation et la réparation.

## Pré-requis

- Python 3.11+
- Visual C++ Build Tools (pour PyInstaller sur Windows)
- Accès réseau vers Supabase (optionnel en mode hors-ligne)

## Installation (Windows)

```powershell
# cloner le dépôt
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# préparer la configuration
python -m roma_suivi.scripts.init  # optionnel si script python fourni
```

Créez un fichier `.env` à la racine :

```
SUPABASE_URL=https://xyz.supabase.co
SUPABASE_ANON_KEY=...
SUPABASE_SERVICE_ROLE=...
ROMA_DATASTORE=supabase  # ou sqlite
```

Personnalisez `config/config.yaml` pour les couleurs, seuils et gabarits d'impression.

## Lancement

```powershell
python main.py
```

## Tests

```powershell
pytest
```

## Packaging Windows

Un script `scripts/package_app.ps1` utilise PyInstaller pour produire un exécutable autonome dans `dist/`.

```powershell
./scripts/package_app.ps1
```

## Structure

- `roma_suivi/` : code source principal (config, stockage, UI, synchronisation).
- `config/config.yaml` : paramètres personnalisables.
- `samples/` : exemples de modèles d'import/export.
- `scripts/` : scripts PowerShell d'initialisation et réparation.
- `tests/` : tests unitaires (pytest).

## Fonctionnalités restantes

Certaines fonctionnalités (impression PDF, étiquettes, tableaux de bord avancés) sont esquissées et devront être complétées. Cette base fournit l'architecture, la gestion des données et les tests principaux.
