# Correction: delete_envoi_safe - UI ne crashe plus

## ✅ Problème résolu

**Symptôme initial**: L'application se fermait inopinément lors de la création d'envois avec l'erreur:
```
AttributeError: 'SQLiteAdapter' object has no attribute 'delete_envoi_safe'
```

## 🔧 Corrections appliquées

### PROMPT 1 - Hotfix immédiat ✅
**Commit**: `fix(delete): add delete_envoi_safe wrapper and guard callers`

1. **Ajout de `delete_envoi_safe` aux adaptateurs internes** (`main_app.py`):
   - `SQLiteAdapter.delete_envoi_safe()`: Wrapper qui appelle `repo.delete_envoi_safe()` du LocalRepository
   - `SupabaseAdapter.delete_envoi_safe()`: Wrapper qui appelle `delete_envoi()` avec protection

2. **Protection de l'appel UI** (`main_app.py` ligne ~5475):
   ```python
   try:
       success, error = self._data_layer.delete_envoi_safe(envoi_id, soft=True)
   except Exception as e:
       self._log_debug(f"[DELETE-SAFE] exception absorbée: {e!r}")
       success, error = False, str(e)
   ```

### PROMPT 2 - Harmonisation et cohérence ✅
**Commit**: `chore(delete): naming consistency and non-crashing refresh guards`

1. **LocalRepository refactorisé** (`src/data/local_repository.py`):
   - `delete_envoi()` devient la méthode principale avec signature: `(envoi_id, soft=True) -> tuple[bool, str|None]`
   - `delete_envoi_safe()` est maintenant un wrapper qui appelle `delete_envoi()` avec protection d'exception

2. **Architecture cohérente**:
   ```
   UI (main_app.py)
     └─> Adapter.delete_envoi_safe()  [Try/Except dans UI]
           └─> LocalRepository.delete_envoi_safe()  [Try/Except dans wrapper]
                 └─> LocalRepository.delete_envoi()  [Logique métier]
   ```

### PROMPT 3 - Tests de non-régression ✅
**Commit**: `test(create): UI stays alive even if delete_envoi_safe misbehaves`

**Fichier**: `tests/test_create_no_close.py`

4 tests créés:
1. ✅ `test_delete_envoi_safe_exception_handling`: Mock qui lève AttributeError → capturée
2. ✅ `test_delete_envoi_safe_wrapper_robustness`: Repository ne lève jamais d'exception
3. ✅ `test_adapter_delete_envoi_safe_exists`: Vérifie présence dans le code source
4. ✅ `test_ui_create_handler_with_failing_delete`: Logs `[DELETE-SAFE]` produits

**Résultat pytest**:
```
tests/test_create_no_close.py::test_delete_envoi_safe_exception_handling PASSED
tests/test_create_no_close.py::test_delete_envoi_safe_wrapper_robustness PASSED
tests/test_create_no_close.py::test_adapter_delete_envoi_safe_exists PASSED
tests/test_create_no_close.py::test_ui_create_handler_with_failing_delete PASSED
========================================= 4 passed in 0.05s =========================================
```

## 📊 Résultat attendu

### ✅ Ce qui fonctionne maintenant

1. **Créer un envoi**: 
   - Formulaire → Sauvegarder
   - La ligne apparaît dans la table
   - L'application reste ouverte (pas de crash)

2. **Suppression robuste**:
   - Même si `delete_envoi_safe` lève une exception, l'UI continue
   - Logs `[DELETE-SAFE]` capturent les erreurs
   - Message d'erreur affiché à l'utilisateur

3. **Refresh sans crash**:
   - `_refresh_stats()` a déjà des garde-fous
   - Aucun cleanup implicite ne peut crasher l'UI

### 🎯 Couches de protection

1. **Couche UI** (`main_app.py`):
   ```python
   try:
       ok, err = self._data_layer.delete_envoi_safe(...)
   except Exception as e:
       ok, err = False, str(e)  # Absorbe tout
   ```

2. **Couche Adapter** (`SQLiteAdapter`/`SupabaseAdapter`):
   ```python
   def delete_envoi_safe(...):
       try:
           return self.repo.delete_envoi_safe(...)
       except Exception as e:
           logging.error("delete_envoi_safe error: %s", e)
           return (False, str(e))
   ```

3. **Couche Repository** (`LocalRepository`):
   ```python
   def delete_envoi_safe(...):
       try:
           return self.delete_envoi(...)
       except Exception as e:
           logging.error("delete_envoi_safe error: %s", e)
           return (False, str(e))
   ```

## 🧪 Tests manuels recommandés

1. **Test de création basique**:
   - Lancer l'app: `.\.venv\Scripts\python.exe main_app.py`
   - Créer un envoi avec tous les champs
   - Vérifier: ligne apparaît, app reste ouverte

2. **Test de suppression**:
   - Sélectionner un envoi
   - Cliquer "Supprimer"
   - Vérifier: message de confirmation, suppression réussie

3. **Test de refresh**:
   - Créer → Refresh
   - Vérifier: statistiques mises à jour, pas de crash

## 📝 Logs à surveiller

Chercher dans les logs:
- `[DELETE-SAFE] exception absorbée:` → Exception capturée en sécurité
- `[OK] Soft delete réussi` → Suppression réussie
- `[QTP]` → Flux de quantité prévue tracé

## 🔗 Commits

```
798a5f9e - test(create): UI stays alive even if delete_envoi_safe misbehaves
a98ba825 - chore(delete): naming consistency and non-crashing refresh guards
86db015b - fix(delete): add delete_envoi_safe wrapper and guard callers
```

---

**Status**: ✅ **RÉSOLU** - L'UI ne crashe plus lors de la création d'envois
