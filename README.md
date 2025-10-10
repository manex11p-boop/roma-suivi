# ROMA Logistics (Local + Supabase)

Simple PyQt5 application to manage shipments (envois) and receptions. This
repo supports local JSON persistence and an optional Supabase backend.

Prerequisites
- Python 3.11
- pip install -r requirements.txt

Environment
Copy `.env.example` to `.env` and fill values (do NOT commit `.env`). Required:

- SUPABASE_URL
- SUPABASE_ANON_KEY
- (optional) SUPABASE_SERVICE_ROLE
- ENV=dev|prod
- ROMA_DATASTORE=json|supabase|sqlite

Run
- Local JSON mode (default):
  ROMA_DATASTORE=json .venv\Scripts\python main_app.py

- Supabase mode:
  set ROMA_DATASTORE=supabase
  .venv\Scripts\python main_app.py

Migration
- To create Supabase tables, run the SQL in `supabase/migrations/001_create_shipments_receipts_users.sql`
  (use Supabase CLI or psql against your DB).
- To migrate local JSON to Supabase:
  python scripts/migrate_json_to_supabase.py

Git
- This project includes a `.gitignore`. By default the repository should be
  private and must not contain `.env` or `data/*.json`.
\# ROMA Suivi / Logistics



Application de suivi logistique multi-postes avec synchronisation cloud Supabase et cache local SQLite.



\## Fonctionnalités clés



\- Client lourd PyQt5 compatible Windows (Python 3.11+).

\- Mode hors-ligne : stockage SQLite local (`data/db/roma.db`) avec file de mutations.

\- Synchronisation Supabase (Postgres) dès que la connectivité revient.

\- Gestion des envois : création, modification, suppression, duplication (à compléter), import CSV, export Excel.

\- Coloration conditionnelle des statuts, badge URGENT, calcul des retards.

\- Journalisation rotative locale et audit cloud.

\- Scripts PowerShell pour l'initialisation et la réparation.



\## Pré-requis



\- Python 3.11+

\- Visual C++ Build Tools (pour PyInstaller sur Windows)

\- Accès réseau vers Supabase (optionnel en mode hors-ligne)



\## Installation (Windows)



```powershell

\# cloner le dépôt

python -m venv .venv

.\\.venv\\Scripts\\Activate.ps1

pip install -r requirements.txt



\# préparer la configuration

python -m roma\_suivi.scripts.init  # optionnel si script python fourni

```



Créez un fichier `.env` à la racine :



```

SUPABASE\_URL=https://xyz.supabase.co

SUPABASE\_ANON\_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InhzaXhzaWlicGl4ZXpxZ3hobWF4Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTkxNTMwMTksImV4cCI6MjA3NDcyOTAxOX0.PbPhnt_AmY6-Zzk2cs3K4tWA1CRGLeZm9ox7WD4yHoo

SUPABASE\_SERVICE\_ROLE=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InhzaXhzaWlicGl4ZXpxZ3hobWF4Iiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc1OTE1MzAxOSwiZXhwIjoyMDc0NzI5MDE5fQ.0bEhQ6AzDMLmEZHW5MN8MwDHxUJgrVyWKlw0lTq2pKw

ROMA\_DATASTORE=supabase  # ou sqlite

```



Personnalisez `config/config.yaml` pour les couleurs, seuils et gabarits d'impression.



\## Lancement



```powershell

python main.py

```



\## Tests



```powershell

pytest

```



\## Packaging Windows



Un script `scripts/package\_app.ps1` utilise PyInstaller pour produire un exécutable autonome dans `dist/`.



```powershell

./scripts/package\_app.ps1

```



\## Structure



\- `roma\_suivi/` : code source principal (config, stockage, UI, synchronisation).

\- `config/config.yaml` : paramètres personnalisables.

\- `samples/` : exemples de modèles d'import/export.

\- `scripts/` : scripts PowerShell d'initialisation et réparation.

\- `tests/` : tests unitaires (pytest).



\## Fonctionnalités restantes

