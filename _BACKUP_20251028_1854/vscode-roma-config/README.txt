# Configuration VS Code – ROMA Suivi

## Installation rapide
1. Copiez le dossier `.vscode` à la racine de votre projet.
2. Renommez `.env.example` en `.env` et remplissez SUPABASE_URL / SUPABASE_ANON_KEY si besoin.
3. Ouvrez le dossier du projet dans VS Code.
4. `Ctrl+Shift+P` → **Tasks: Run Task** → **Installer dépendances**.
5. `F5` pour lancer (ou choisir la configuration *ROMA: Lancer l'app PyQt5*).

## Tches utiles
- **Créer venv (.venv)** : crée l'environnement virtuel.
- **Installer dépendances** : installe ce qu'il faut.
- **ROMA: Lancer (SQLite)** / **ROMA: Lancer (Supabase)** : choisit le backend.

## Remarques
- Les paramètres activent Copilot et le formatage Black.
- `ruff` est activé pour le linting rapide (installé via `requirements.txt`).

