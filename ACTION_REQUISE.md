# 🚨 ACTION IMMÉDIATE REQUISE

## Problème
UPDATE sur Supabase échoue avec erreur `22P02` (trigger incompatible)

## Solution
Appliquer le fichier SQL de migration

---

## ⚡ ÉTAPES RAPIDES (5 minutes)

### 1️⃣ Ouvrir Supabase Dashboard
```
https://supabase.com/dashboard/project/xsixsiibpixezqgxhmax/sql
```

### 2️⃣ Copier le fichier SQL
Ouvrir et copier tout le contenu de:
```
supabase/migrations/001_fix_updated_at_trigger.sql
```

### 3️⃣ Coller et exécuter
- Coller dans SQL Editor
- Cliquer "RUN"
- Vérifier messages "SUCCESS"

### 4️⃣ Tester
```powershell
python verify_migration.py
```

Devrait afficher:
```
✅ MIGRATION APPLIQUÉE AVEC SUCCÈS
```

---

## 📂 Fichiers créés

| Fichier | Description |
|---------|-------------|
| `supabase/migrations/001_fix_updated_at_trigger.sql` | **Script SQL principal** - Corrige trigger + optimisations |
| `supabase/migrations/README_MIGRATION.md` | Guide détaillé avec 3 méthodes d'application |
| `apply_migration.py` | Script Python helper (affiche instructions) |
| `verify_migration.py` | Test post-migration (vérifie que ça fonctionne) |
| `diagnostics/PROBLEME_TRIGGER_SUPABASE.md` | Diagnostic du problème |

---

## ✅ Ce que la migration corrige

1. **Trigger `updated_at`** → Utilise EPOCH (float) au lieu de NOW() (timestamp)
2. **Types de colonnes** → `qte_*` en double precision, `delai_calcule` en int, dates en date
3. **Index** → Performance optimisée pour recherches/sync
4. **Trigger auto-calcul** → Calcule `ecart` et `statut` automatiquement
5. **RLS** → Policies pour sécurité

---

## 🎯 Après application

- ✅ `test_sync_quick.py` devrait réussir complètement
- ✅ Plus d'erreur 22P02
- ✅ UPDATE et mark_received() fonctionnels
- ➡️ Continuer avec intégration dans `main.app.py`

---

## 💡 Aide

- **Guide complet**: `supabase/migrations/README_MIGRATION.md`
- **Diagnostic**: `diagnostics/PROBLEME_TRIGGER_SUPABASE.md`
- **Support**: Vérifier les NOTICE dans SQL Editor après exécution
