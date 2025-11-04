# 🚀 ROMA Suivi - Runbook de Développement

Ce guide présente les tâches essentielles pour développer et maintenir l'application ROMA Suivi.

## 🚨 Rollback Rapide

### Rollback d'Urgence (3 commandes)

En cas de problème critique avec l'application, utilisez cette procédure d'urgence pour revenir à un état stable connu :

```bash
# 1. Sauvegarder les modifications en cours (si importantes)
git stash -u

# 2. Revenir au dernier état stable confirmé  
git reset --hard pre-self-healing

# 3. Redémarrer l'application pour vérifier
python -m src.main
```

### 📋 Procédure Détaillée

#### Étape 1: Sauvegarde des Modifications
```bash
git stash -u
```
**But :** Sauvegarde toutes les modifications en cours (tracked + untracked) dans le stash Git.

**⚠️ Important :** Cette commande sauvegarde vos changements mais les retire de l'arbre de travail.

#### Étape 2: Reset vers État Stable
```bash
git reset --hard pre-self-healing
```
**But :** Remet le repository exactement dans l'état du tag `pre-self-healing`.

**⚠️ Attention :** Cette commande est destructive pour l'arbre de travail actuel.

#### Étape 3: Vérification
```bash
python -m src.main
```
**But :** Confirme que l'application démarre correctement après le rollback.

### 🔄 Restauration des Modifications (après rollback)

Si vous voulez récupérer vos modifications après le rollback :

```bash
# Voir la liste des stash disponibles
git stash list

# Restaurer le dernier stash (ATTENTION: peut causer des conflits)
git stash pop

# Alternative plus sûre : appliquer sans supprimer du stash
git stash apply stash@{0}
```

### 🎯 Point de Rollback Actuel

- **Tag :** `pre-self-healing`
- **Commit :** `75634f0a`
- **Date :** 2025-11-04
- **Description :** Dernier état confirmé fonctionnel avec flux de réception robuste
- **Validation :** ✅ App démarre, ✅ Tests passent, ✅ Migrations OK

### 📊 Diagnostic Post-Rollback

Après un rollback, vérifiez ces éléments :

```bash
# Vérifier l'état du repository
git status
git log --oneline -5

# Tester les fonctionnalités critiques
python -m src.main  # Démarrage principal
python test_reception_robuste.py  # Tests flux réception

# Vérifier la base de données
python scripts/migrate_reception_fields.py  # Migrations
```

---

## 🔧 Migrations

### Migrate Reception
Exécute la migration des champs de réception dans la base de données.

**VS Code Task:** `Migrate Reception`
```bash
python scripts/migrate_reception_fields.py
```

**Utilisation:**
- Lance cette tâche après avoir modifié le schéma de réception
- Vérifie les logs pour s'assurer que la migration s'est bien passée
- Nécessaire avant de tester les nouvelles fonctionnalités de réception

---

## 🚀 Lancement de l'Application

### Run App
Lance l'application principale ROMA Suivi.

**VS Code Task:** `Run App`
```bash
python -m src.main
```

**Utilisation:**
- Démarre l'interface utilisateur PyQt5
- Charge automatiquement la configuration et la base de données
- Affiche les logs de démarrage dans le terminal
- Interface accessible une fois les logs "SQLite datastore schema checked/created successfully" affichés

---

## 🧪 Tests

### Run Tests
Exécute tous les tests unitaires avec pytest en mode silencieux.

**VS Code Task:** `Run Tests`
```bash
pytest -q
```

**Utilisation:**
- Lance tous les tests dans le répertoire `tests/`
- Mode quiet (`-q`) pour un affichage concis
- Affiche uniquement les échecs et le résumé
- Utile pour validation rapide avant commit

---

## 📋 Configuration VS Code

### Tâches Disponibles
Ces tâches sont disponibles via:
1. **Command Palette:** `Ctrl+Shift+P` → "Tasks: Run Task"
2. **Terminal Menu:** Terminal → Run Task
3. **Keyboard Shortcut:** Configurez vos raccourcis personnalisés

### Configuration `.vscode/tasks.json`
Ajoutez ces tâches à votre fichier `.vscode/tasks.json` :

```json
{
  "version": "2.0.0",
  "tasks": [
    {
      "label": "Migrate Reception",
      "type": "shell",
      "command": "${config:python.defaultInterpreterPath}",
      "args": ["scripts/migrate_reception_fields.py"],
      "group": "build",
      "detail": "Migrate reception fields in the database schema"
    },
    {
      "label": "Run App",
      "type": "shell",
      "command": "${config:python.defaultInterpreterPath}",
      "args": ["-m", "src.main"],
      "group": "build",
      "detail": "Run the main ROMA Suivi application"
    },
    {
      "label": "Run Tests",
      "type": "shell",
      "command": "${config:python.defaultInterpreterPath}",
      "args": ["-m", "pytest", "-q"],
      "group": "test",
      "detail": "Run all tests with pytest in quiet mode"
    }
  ]
}
```

## 🔗 Tâches Liées

- **Backup:** Snapshots automatiques du projet
- **Sync:** Synchronisation avec Supabase
- **Archives:** Gestion des données archivées

## 📊 Workflow de Développement Recommandé

1. **Migration** → Migrate Reception (si nécessaire)
2. **Test** → Run Tests (validation)
3. **Launch** → Run App (test manuel)
4. **Commit** → Après validation complète
