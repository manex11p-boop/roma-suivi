# 🚀 ROMA Suivi - Runbook de Développement

Ce guide présente les tâches essentielles pour développer et maintenir l'application ROMA Suivi.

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

## 📋 Raccourcis VS Code

Ces tâches sont disponibles via:
1. **Command Palette:** `Ctrl+Shift+P` → "Tasks: Run Task"
2. **Terminal Menu:** Terminal → Run Task
3. **Keyboard Shortcut:** Configurez vos raccourcis personnalisés

## 🔗 Tâches Liées

- **Backup:** Snapshots automatiques du projet
- **Sync:** Synchronisation avec Supabase  
- **Archives:** Gestion des données archivées

## 📊 Workflow de Développement Recommandé

1. **Migration** → Migrate Reception (si nécessaire)
2. **Test** → Run Tests (validation)
3. **Launch** → Run App (test manuel)
4. **Commit** → Après validation complète