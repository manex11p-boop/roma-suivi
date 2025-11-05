# 🔧 RÉSOLUTION PROBLÈME SYNC SUPABASE

**Date:** 23 octobre 2025  
**Problème:** "mes envois ne sont pas reflétés dans supabase"  
**Erreur:** "Impossible de créer: table outbox has no column named status"

---

## 🎯 CAUSE RACINE

**Conflit entre deux systèmes de synchronisation:**

1. **Ancien système** (`src/sync/sync_service.py`)
   - Utilisait la colonne `status` avec valeurs: 'pending', 'sent', 'error'
   - Schema: `id, op, payload, status, created_at, row_id`
   - Appelé dans `main.app.py` ligne 1746

2. **Nouveau système** (`src/outbox_sync.py`)
   - Utilise la colonne `retries` (INTEGER)
   - Schema: `id, op, payload_json, payload, created_at, retries, last_error, next_attempt_at, table_name, row_id`
   - Appelé dans `main.app.py` ligne 1856

❌ Les deux systèmes tournaient en parallèle, causant des conflits de schéma!

---

## ✅ SOLUTION APPLIQUÉE

### 1. Désactivation de l'ancien système

**Fichier:** `main.app.py`

```python
# AVANT (ligne 28)
from src.sync.sync_service import SyncService

# APRÈS
# Ancien SyncService désactivé - remplacé par src.outbox_sync
# from src.sync.sync_service import SyncService
```

```python
# AVANT (lignes 1746-1749)
try:
    self._sync_service = SyncService()
    self._sync_service.start()
except Exception as e:
    logger.exception("SyncService start failed: %s", e)

# APRÈS
# Ancien SyncService désactivé - remplacé par src.outbox_sync (voir ligne ~1856)
# try:
#     self._sync_service = SyncService()
#     self._sync_service.start()
# except Exception as e:
#     logger.exception("SyncService start failed: %s", e)
```

### 2. Renommage de l'ancien fichier

```bash
src/sync/sync_service.py → src/sync/sync_service.py.OLD
```

### 3. Confirmation du nouveau système

Le nouveau système reste actif à la ligne 1856:
```python
from src.outbox_sync import ensure_worker_started, pending_count
ensure_worker_started()  # démarrer le worker au lancement
```

---

## 🧪 TESTS VALIDÉS

### Test 1: Vérification des colonnes
```bash
python tools\diagnose_outbox.py
```
✅ **Résultat:** Table `outbox` avec 10 colonnes, incluant `payload_json` ET `payload`

### Test 2: Compatibilité dual-column
```bash
python tests\test_outbox_live.py
```
✅ **Résultat:**
- Enqueue réussi
- Upsert Supabase OK
- Les deux colonnes payload fonctionnent

### Test 3: Synchronisation complète
```bash
python tests\test_final_cleanup.py
```
✅ **Résultat:**
- Envoi créé dans Supabase
- Réception enregistrée
- Écart calculé correctement
- 0 items en outbox

---

## 📊 ARCHITECTURE FINALE

```
┌─────────────────────────────────────────┐
│         Application (main.app.py)        │
└─────────────────┬───────────────────────┘
                  │
      ┌───────────┴───────────┐
      │                       │
      ▼                       ▼
┌──────────────┐    ┌──────────────────┐
│ UI Actions   │    │  Status Bar      │
│ (create/edit)│    │  (ConnIndicator) │
└──────┬───────┘    └────────┬─────────┘
       │                     │
       ▼                     ▼
┌─────────────────────────────────────┐
│     src/sync_supabase.py            │
│  - upsert_envoi()                   │
│  - mark_received()                  │
│  ├─ Try: Direct Supabase            │
│  └─ Catch: enqueue() to outbox      │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│     src/outbox_sync.py              │
│  - enqueue() → SQLite outbox        │
│  - SyncWorker (daemon thread)       │
│    └─ process_once() every 10s      │
│       └─ Try upsert to Supabase     │
└─────────────────────────────────────┘
```

---

## 🔑 POINTS CLÉS

1. **Un seul système de sync actif:** `src/outbox_sync.py`
2. **Dual-column compatible:** Supporte `payload_json` ET `payload`
3. **Offline-first:** Enqueue automatique en cas d'échec
4. **Background worker:** Retry avec backoff exponentiel
5. **UI feedback:** Status bar avec pending count

---

## 📁 FICHIERS MODIFIÉS

| Fichier | Action |
|---------|--------|
| `main.app.py` | Commenté import et init de SyncService |
| `src/sync/sync_service.py` | Renommé en `.OLD` |
| `src/outbox_sync.py` | Dual-column support (payload_json + payload) |
| `tools/init_outbox_sqlite.py` | Auto-upgrade des colonnes |
| `tools/migrate_outbox_schema.py` | Migration payload column |
| `tests/test_outbox_live.py` | Créé - test application réelle |

---

## 🚀 UTILISATION

### Démarrer l'application
```bash
python main.app.py
```

Le worker démarre automatiquement et affiche dans le terminal:
```
[outbox] SyncWorker started
[sync] upsert_envoi OK -> <uuid>
```

### Vérifier le statut
- **Status bar:** Affiche la connexion Supabase + items en attente
- **Logs:** Console affiche `[outbox]` et `[sync]` messages

### Diagnostic
```bash
# État de la table outbox
python tools\diagnose_outbox.py

# Test complet
python tests\test_final_cleanup.py

# Test live avec l'app
python tests\test_outbox_live.py
```

---

## ⚠️ NOTES IMPORTANTES

1. **Ne PAS réactiver** `src/sync/sync_service.py` - il utilise l'ancien schéma
2. **Si migration d'ancien système:** Utiliser `tools/cleanup_outbox.py` pour nettoyer `outbox_old`
3. **Colonne payload vs payload_json:** Le système détecte automatiquement laquelle utiliser
4. **Backoff:** Le worker attend plus longtemps après chaque échec (15s → 30s → 60s → ... → 300s max)

---

## 📝 HISTORIQUE

- **Phase 20:** Implémentation sync robuste avec outbox
- **Phase 21:** Ajout table_name + row_id
- **Phase 22:** Nettoyage outbox_old (85 rows)
- **Phase 23:** Dual-column compatibility
- **ACTUEL:** Résolution conflit sync_service.py

---

**✅ SYSTÈME OPÉRATIONNEL** - Les envois sont maintenant correctement synchronisés avec Supabase!
