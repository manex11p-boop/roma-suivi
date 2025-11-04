# 🚨 Guide de Rollback Rapide - ROMA SUIVI

## Situation d'Urgence

Si l'application ne démarre plus ou présente des dysfonctionnements critiques, suivez cette procédure de rollback d'urgence.

## 🎯 Méthode Rapide (VS Code)

**Utilisez la tâche VS Code automatisée :**

1. Ouvrez le menu `Terminal` → `Run Task`
2. Sélectionnez `"Rollback to last good"`
3. La tâche exécute automatiquement les 3 étapes critiques

## 🔧 Méthode Manuelle (3 Commandes)

```bash
# 1. Sauvegarder les modifications en cours
git stash -u

# 2. Revenir à l'état stable confirmé
git reset --hard pre-self-healing  

# 3. Tester le démarrage
python -m src.main
```

## 📊 Point de Rollback

- **Tag :** `pre-self-healing`
- **Commit :** `75634f0a` 
- **État :** ✅ Fonctionnel confirmé (2025-11-04)
- **Fonctionnalités :** Flux de réception robuste + DataLayer sécurisée

## 🔄 Après le Rollback

### Restaurer vos modifications

```bash
# Voir ce qui a été sauvegardé
git stash list

# Restaurer (supprime du stash)
git stash pop

# Ou appliquer sans supprimer (plus sûr)
git stash apply stash@{0}
```

### Vérifier l'état

```bash
# État du repository
git status
git log --oneline -5

# Fonctionnalités critiques  
python test_reception_robuste.py
```

## ⚠️ Attention

- Le rollback **efface les modifications non commitées**
- Les modifications sont sauvegardées dans le stash Git
- Testez toujours après un rollback
- En cas de doute, contactez l'équipe de développement

---

**Dernière mise à jour :** 2025-11-04