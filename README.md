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





SUPABASE\_ANON\_KEY=...





SUPABASE\_SERVICE\_ROLE=...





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





ROMA Suivi — Cleaned snapshot





This is a cleaned copy of the ROMA Suivi project intended for sharing and GitHub.


It excludes virtual environments, compiled Python files and local database dumps.





How to run (quick):


- Create a virtualenv: python -m venv .venv


- Activate: .venv\\Scripts\\activate


- Install: pip install -r requirements.txt


- Run: .venv\\Scripts\\python main_app.py





Files removed from this snapshot:


- virtual environments (.venv, venv)


- __pycache__ folders and .pyc files


- roma.db and local backups





If you'd like me to initialize a git repository for this cleaned copy and create a branch ready to push to GitHub, tell me and I'll proceed.





## Diagnostic Supabase





Commandes (au choix):





- Direct: `python supabase_diagnose.py`


- Entrypoint: `diagnose-supabase` (après installation editable ou build)





PowerShell (test GET direct, via curl.exe):





```powershell


pwsh ./scripts/test_supabase.ps1


```





Le diagnostic charge `.env`, vérifie l'URL et teste l'API REST:





- 200 → Connexion OK (lecture)


- 401 → KEY invalide ou manquante


- 403 → RLS bloque (créer des policies)


- 404 → URL ou table/schéma incorrect





En cas de 403, un bloc SQL minimal de policies est proposé pour `public.envois`.


L'outil tente aussi un INSERT minimal (réversible) puis un DELETE du même enregistrement


afin de valider les droits d'écriture.





Rapport final: URL_OK / KEY_OK / RLS_OK / TABLE_OK / INSERT_OK / DELETE_OK





Important: la clé n'est jamais affichée en clair (masquée dans les logs).

# UI Chat Configuration
- Carré rouge : Indicateur de statut dans MainWindow
- Trois rectangles : Indicateurs de compilation dans la barre de statut
- Bannière d'agent automatique : Affichée dans l'interface principale

Ces éléments sont chargés automatiquement au lancement de main_app.py.

## Démarrage de l'Application
Pour lancer l'application :
1. Activer l'environnement virtuel : `& .\.venv\Scripts\Activate.ps1`
2. Installer les dépendances : `pip install -r requirements.txt`
3. Lancer : `python main_app.py`

L'application inclut l'UI de chat avec indicateurs visuels.

## Relance Complète - Novembre 2025
Application restaurée avec :
- Normalisation du code (Black, Ruff, isort)
- Validation des imports PyQt5
- Compilation réussie de tous les modules
- Tests d'intégration passés
- Lancement stable confirmé





