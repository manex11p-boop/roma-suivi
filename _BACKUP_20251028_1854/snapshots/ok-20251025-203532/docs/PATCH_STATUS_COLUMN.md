# ✅ PATCHS APPLIQUÉS - Colonne status dans outbox

**Date:** 23 octobre 2025  
**Objectif:** Ajouter support de la colonne `status` pour compatibilité et tracking

---

## 📦 PATCHS APPLIQUÉS

### 1. Migration - Ajout colonne status

**Fichier:** `tools/migrate_outbox_schema.py`

**Changements:**
- Ajout de `status TEXT DEFAULT 'queued'` dans la liste des colonnes
- Gestion de `payload_json` (déjà présente, pas de DDL)
- Migration sécurisée avec vérification

**Exécution:**
```bash
python tools/migrate_outbox_schema.py
```

**Résultat:**
```
[migrate] + status
[migrate] OK.
```

---

### 2. Init robuste - Auto-upgrade avec status

**Fichier:** `tools/init_outbox_sqlite.py`

**Changements:**
- Ajout de `status` dans la boucle d'auto-upgrade
- `payload_json` rendu optionnel (NULL autorisé)
- Ordre: payload → table_name → row_id → status

**Exécution:**
```bash
python tools/init_outbox_sqlite.py
```

**Résultat:**
```
OK - outbox initialisée/upgrade : roma.db
```

---

### 3. Code - Support dynamique de status

**Fichier:** `src/outbox_sync.py`

#### 3.1 Fonction `_ensure_outbox_columns()`

**Changement:**
```python
for col, ddl in (
    ("payload",    "ALTER TABLE outbox ADD COLUMN payload TEXT"),
    ("table_name", "ALTER TABLE outbox ADD COLUMN table_name TEXT"),
    ("row_id",     "ALTER TABLE outbox ADD COLUMN row_id TEXT"),
    ("status",     "ALTER TABLE outbox ADD COLUMN status TEXT DEFAULT 'queued'"),  # NOUVEAU
):
```

**Comportement:** Détecte et ajoute automatiquement la colonne `status` si absente.

#### 3.2 Fonction `enqueue()`

**Changement:**
```python
if "status" in cols:
    colnames.append("status")
    values.append("queued")
```

**Comportement:** Insère automatiquement `status='queued'` si la colonne existe.

#### 3.3 Fonction `process_once()`

**Changements:**

**Avant traitement:**
```python
# status -> processing (si dispo)
if "status" in _ensure_outbox_columns():
    cur.execute("UPDATE outbox SET status='processing' WHERE id=?", (rid,))
```

**En cas d'erreur:**
```python
if "status" in _ensure_outbox_columns():
    cur.execute("UPDATE outbox SET status='error' WHERE id=?", (rid,))
```

**Comportement:** 
- Status passe de `queued` → `processing` lors du traitement
- Status passe à `error` en cas d'échec (retry)
- Item supprimé en cas de succès (pas de status `done`)

---

## 🧪 TESTS VALIDÉS

### Test 1: Schéma complet
```bash
python tests/test_status_column.py
```

**Résultat:**
```
✅ Schéma complet avec 11 colonnes:
   - id, op, payload_json, payload
   - created_at, retries, last_error, next_attempt_at
   - table_name, row_id, status
```

### Test 2: Enqueue avec status
**Résultat:**
```
✅ Status correctement défini: 'queued'
```

### Test 3: Lecture avec COALESCE
**Résultat:**
```
✅ Lecture OK: status=queued, retries=0
   Payload présent: Oui
```

### Test 4: Application live
```bash
python tests/test_outbox_live.py
```

**Résultat:**
```
✅ Enqueue réussi
✅ Upsert Supabase OK
   Items en outbox: 4 (status='queued')
```

---

## 📊 SCHÉMA FINAL

```sql
CREATE TABLE outbox (
  id                INTEGER PRIMARY KEY AUTOINCREMENT,
  op                TEXT NOT NULL,
  payload_json      TEXT,              -- préféré si disponible
  payload           TEXT,              -- fallback
  created_at        TEXT DEFAULT CURRENT_TIMESTAMP,
  retries           INTEGER DEFAULT 0,
  last_error        TEXT,
  next_attempt_at   REAL DEFAULT (strftime('%s','now')),
  table_name        TEXT,              -- 'envois' | 'archives' etc.
  row_id            TEXT,              -- UUID de l'entité
  status            TEXT DEFAULT 'queued'  -- 'queued' | 'processing' | 'error'
);
```

**Total:** 11 colonnes

---

## 🔄 CYCLE DE VIE D'UN ITEM

```
┌─────────────────────────────────────────────────────────┐
│ 1. CRÉATION                                             │
│    enqueue() → status='queued'                          │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│ 2. TRAITEMENT                                           │
│    process_once() → status='processing'                 │
│    • Try: Supabase API call                             │
│    • Success: DELETE (item supprimé)                    │
│    • Failure: status='error' + retry avec backoff       │
└─────────────────────────────────────────────────────────┘
```

**États possibles:**
- `queued`: En attente de traitement
- `processing`: En cours de traitement
- `error`: Échec, sera réessayé selon backoff

---

## 🎯 COMPATIBILITÉ

### Ancien système sans status
✅ **Fonctionne:** La colonne est optionnelle, détectée dynamiquement

### Nouveau système avec status
✅ **Fonctionne:** Colonne créée automatiquement par auto-upgrade

### Migration depuis ancien schéma
✅ **Fonctionne:** 
1. `tools/migrate_outbox_schema.py` ajoute `status`
2. Items existants reçoivent `status='queued'` par défaut
3. Pas d'interruption de service

---

## 🚀 UTILISATION

### Créer un envoi dans l'app
1. Remplir le formulaire
2. Cliquer "Créer un envoi"
3. **Si online:** Supabase immédiat, pas d'outbox
4. **Si offline:** `status='queued'` → retry auto

### Vérifier l'état de l'outbox
```sql
SELECT status, COUNT(*) FROM outbox GROUP BY status;
```

**Résultats attendus:**
```
queued     : 3   -- En attente
processing : 0   -- Aucun (rapide)
error      : 1   -- Échec, retry prévu
```

### Monitoring
```bash
python -c "import sqlite3; con=sqlite3.connect('roma.db'); cur=con.cursor(); cur.execute('SELECT status, COUNT(*) FROM outbox GROUP BY status'); print(cur.fetchall())"
```

---

## 📝 FICHIERS MODIFIÉS

| Fichier | Action | Ligne(s) |
|---------|--------|----------|
| `tools/migrate_outbox_schema.py` | Ajout status | ~20 |
| `tools/init_outbox_sqlite.py` | Auto-upgrade status | ~28 |
| `src/outbox_sync.py` | _ensure_outbox_columns() | ~33 |
| `src/outbox_sync.py` | enqueue() | ~67-69 |
| `src/outbox_sync.py` | process_once() start | ~125-126 |
| `src/outbox_sync.py` | process_once() error | ~147-148 |

---

## ✅ RÉSULTAT

**Avant:**
- ❌ Erreur "no column named status"
- ❌ Ancien système incompatible

**Après:**
- ✅ Colonne status créée automatiquement
- ✅ Compatible ancien/nouveau système
- ✅ Tracking état des items (queued/processing/error)
- ✅ Pas d'interruption de service

**🎉 L'application peut maintenant utiliser la colonne status pour un meilleur tracking de la synchronisation!**
