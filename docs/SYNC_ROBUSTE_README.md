# Synchronisation Robuste avec Outbox - ROMA

## Vue d'ensemble

Système de synchronisation robuste offline-first qui garantit qu'aucune opération n'est perdue, même en cas de panne réseau.

## Architecture

### Composants

1. **Table Outbox (`roma.db`)**
   - File d'attente persistante pour les opérations en échec
   - Colonnes: `id`, `op`, `payload_json`, `created_at`, `retries`, `last_error`, `next_attempt_at`

2. **Worker de Synchronisation (`src/outbox_sync.py`)**
   - Thread daemon qui traite la file en arrière-plan
   - Backoff exponentiel: 15s, 30s, 60s, ... max 5min
   - Healthcheck automatique avant traitement

3. **API Sync (`src/sync_supabase.py`)**
   - `upsert_envoi()`: Online-first, enqueue si échec
   - `mark_received()`: Online-first, enqueue si échec
   - Démarrage automatique du worker

4. **Indicateur UI (`src/ui/conn_indicator.py`)**
   - Affiche état: Connecté (Xms) / Hors-ligne
   - Compteur: "Sync en attente: N"
   - Rafraîchissement: 5 secondes

## Flux de données

### Mode Online (nominal)
```
UI Action → upsert_envoi() → Supabase ✅ → retour immédiat
```

### Mode Offline
```
UI Action → upsert_envoi() → Exception ❌ 
    ↓
enqueue(outbox) → Worker détecte → Retry avec backoff → Supabase ✅
```

### Reprise après panne
```
App démarre → ensure_worker_started()
    ↓
Worker loop → healthcheck OK → process_once() → vide outbox
```

## Utilisation

### Initialisation (une fois)

```bash
python tools/init_outbox_sqlite.py
```

### Dans le code

```python
from src.sync_supabase import upsert_envoi, mark_received

# Création envoi
result = upsert_envoi({
    "id": str(uuid4()),
    "qte_prevue": 100,
    "expediteur": "..."
})
# → OK: result.data contient la ligne
# → Échec: None, mais dans outbox

# Marquer reçu
result = mark_received(
    id="...",
    qte_recue=90,
    receptionnaire="John"
)
# → OK: calcul écart automatique
# → Échec: dans outbox avec tous les paramètres
```

### Dans l'UI (main.app.py)

Le worker est démarré automatiquement :
```python
from src.outbox_sync import ensure_worker_started, pending_count

# Au lancement
ensure_worker_started()

# Pour afficher le statut
def update_status():
    pend = pending_count()
    self._conn_widget.set_status("online", 50, pending=pend)
```

## Tests

### Test basique (online)
```bash
python -m tests.test_outbox_sync
```

### Test manuel (offline/online)
```bash
# 1. Avec internet
python -m tests.test_outbox_manual
# → Envoi direct

# 2. Coupe internet
python -m tests.test_outbox_manual
# → Envoi dans outbox

# 3. Reconnecte
python -m tests.test_outbox_manual
# → Outbox se vide
```

### Test de bout en bout (UI)
```bash
# 1. Lance l'app
python main.app.py

# 2. Observe barre de statut
"Supabase: Connecté (45ms) | Sync en attente: 0"

# 3. Coupe internet
# 4. Crée un envoi
# → "Sync en attente: 1"

# 5. Reconnecte
# → Après ~15s: "Sync en attente: 0"
# → Envoi visible dans Supabase
```

## Monitoring

### Console logs

```
[outbox] SyncWorker started
[sync] upsert_envoi OK -> abc123...
[outbox] Enqueued upsert_envoi | items in queue: 1
[outbox] Processed upsert_envoi (rid=5) | remaining: 0
[outbox] RETRY mark_received (rid=7) after 30s | error: ...
```

### Base de données

```sql
-- Vérifier l'outbox
SELECT id, op, retries, last_error, 
       datetime(next_attempt_at, 'unixepoch') as next_attempt
FROM outbox 
ORDER BY id DESC;

-- Statistiques
SELECT op, COUNT(*), AVG(retries) 
FROM outbox 
GROUP BY op;
```

## Configuration

### Paramètres (src/outbox_sync.py)

```python
BACKOFF_BASE = 15      # Délai initial (secondes)
BACKOFF_MAX = 300      # Délai maximal (5 minutes)
INTERVAL = 10          # Check worker (secondes)
```

### Healthcheck timeout

```python
# src/outbox_sync.py → _healthcheck()
c.table("envois").select("id").limit(1).execute()
# Timeout par défaut du client Supabase
```

## Résolution de problèmes

### "Items en attente" ne descend pas

1. Vérifie connexion Supabase:
   ```python
   from src.tools.supabase_health import check_supabase_health
   print(check_supabase_health())
   ```

2. Check l'outbox:
   ```bash
   python -c "import sqlite3; con=sqlite3.connect('roma.db'); cur=con.cursor(); cur.execute('SELECT * FROM outbox'); print(cur.fetchall())"
   ```

3. Logs du worker:
   - Cherche `[outbox] RETRY` dans la console
   - Regarde `last_error` dans la table

### Worker ne démarre pas

```python
# Vérifier
from src.outbox_sync import _worker
print(_worker, _worker.is_alive() if _worker else None)

# Redémarrer manuellement
from src.outbox_sync import ensure_worker_started
ensure_worker_started()
```

### Table outbox corrompue

```bash
# Sauvegarder l'ancienne
python -c "import sqlite3; con=sqlite3.connect('roma.db'); con.execute('ALTER TABLE outbox RENAME TO outbox_backup')"

# Recréer
python tools/init_outbox_sqlite.py
```

## Sécurité

- **Pas de données sensibles** dans `payload_json`
- Les mots de passe/tokens ne transitent jamais par l'outbox
- `SERVICE_ROLE_KEY` utilisé par le worker (env variable)

## Performance

- **Batch processing**: 20 items par cycle
- **Parallélisme**: Un seul worker (évite conflits)
- **Mémoire**: ~1KB par item en attente
- **Impact UI**: Aucun (thread daemon séparé)

## Maintenance

### Nettoyage ancien système (migration)

Si tu as une ancienne table `outbox` avec structure différente:
```bash
python tools/init_outbox_sqlite.py
# → Renomme auto en `outbox_old`
```

### Purger outbox réussies

Les items réussis sont automatiquement supprimés. Pour purger les échecs persistants:
```sql
DELETE FROM outbox WHERE retries > 10;
```

## Roadmap

- [ ] Dashboard web pour monitoring outbox
- [ ] Alertes si > 100 items en attente
- [ ] Export logs sync vers fichier
- [ ] Retry intelligent (skip si erreur 4xx)
- [ ] Compression payload_json pour gros volumes

## Support

En cas de problème:
1. Check logs console: `[outbox]` et `[sync]`
2. Vérifie `SELECT * FROM outbox;`
3. Test healthcheck: `python -m tests.test_outbox_sync`
4. Redémarre worker: `ensure_worker_started()`
