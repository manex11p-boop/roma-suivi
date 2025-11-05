# Synchronisation Bidirectionnelle Local ↔ Supabase

## Vue d'ensemble

Le système de synchronisation bidirectionnelle permet de maintenir automatiquement la cohérence entre la base SQLite locale et Supabase, avec support du mode offline et résolution des conflits.

### Caractéristiques principales

- ✅ **Push automatique**: Envoie les modifications locales (synced=0) vers Supabase
- ✅ **Pull automatique**: Récupère les modifications distantes depuis le dernier pull
- ✅ **Soft delete**: Suppression logique avec colonne `deleted_at`
- ✅ **Device tracking**: Chaque device a un UUID unique persisté
- ✅ **Last-write-wins**: Résolution de conflits basée sur `updated_at`
- ✅ **Thread background**: Synchronisation toutes les 10s quand connecté
- ✅ **Offline-first**: Fonctionne sans connexion, sync auto au retour online

---

## Architecture

### Colonnes de tracking

Quatre colonnes sont ajoutées automatiquement à la table `envois` (local et Supabase):

| Colonne | Type | Description |
|---------|------|-------------|
| `synced` | INTEGER | 0 = à pousser, 1 = synchronisé (local uniquement) |
| `updated_at` | REAL (epoch) | Timestamp de la dernière modification |
| `deleted_at` | REAL (epoch) | Timestamp de suppression logique (NULL si actif) |
| `device_id` | TEXT (UUID) | Identifiant du device ayant modifié la ligne |

### Flux de synchronisation

```
┌─────────────────┐
│   MainWindow    │
│   (PyQt5 UI)    │
└────────┬────────┘
         │
         │ OnlineSync(interval=10)
         ▼
┌─────────────────┐      ┌──────────────────┐
│  SQLite Local   │◄────►│   Supabase DB    │
│  (roma.db)      │      │   (public.envois)│
└─────────────────┘      └──────────────────┘
         ▲                        ▲
         │                        │
         │  synced=0 → push       │  updated_at > last_ts → pull
         └────────────────────────┘
```

### Cycle de vie d'une modification

1. **Création locale**: L'utilisateur crée/modifie un envoi
   - `synced=0`, `updated_at=now()`, `device_id=<uuid>`

2. **Push (local → Supabase)**: Thread détecte `synced=0`
   - Upsert vers Supabase (par `id`)
   - Marque `synced=1` localement

3. **Pull (Supabase → local)**: Thread récupère `updated_at > last_ts`
   - Upsert localement (par `id`)
   - Marque `synced=1` pour éviter le push retour

4. **Soft delete**: Suppression logique
   - Set `deleted_at=now()`, `synced=0`, `updated_at=now()`
   - Push vers Supabase
   - Pull → suppression physique locale (DELETE FROM envois)

---

## Installation et configuration

### 1. Exécuter la migration SQL Supabase

Dans le **SQL Editor** de Supabase, exécuter:
```bash
scripts/sql/add_sync_columns.sql
```

Cette migration:
- Ajoute les colonnes `reference`, `device_id`, `updated_at`, `deleted_at`
- Crée les index pour optimiser les requêtes
- Configure les policies RLS (Row Level Security)
- Crée une vue `envois_vue` pour inspection

### 2. Vérifier la configuration locale

Le système détecte automatiquement les colonnes manquantes et les ajoute au démarrage:

```python
from src.sync.online_sync import ensure_columns
ensure_columns()  # Appelé automatiquement par OnlineSync.__init__
```

### 3. Identifier le device

Chaque device génère un UUID unique persisté dans `.device_id`:

```python
from src.sync.online_sync import DEVICE_ID, get_device_id
print(f"Device ID: {DEVICE_ID}")
```

---

## Utilisation

### Synchronisation automatique (mode normal)

La sync démarre automatiquement au lancement de `MainWindow`:

```python
# Dans main.app.py (déjà intégré)
from src.sync.online_sync import OnlineSync

self._sync = OnlineSync(interval=10)  # 10 secondes
self._sync_thread = self._sync.start_background(
    is_online_callable=_is_online,
    on_tick=_on_sync_tick
)
```

Le thread:
- ✅ Tourne toutes les 10 secondes
- ✅ Vérifie la connectivité (via le voyant Supabase)
- ✅ Push les lignes `synced=0`
- ✅ Pull les modifications distantes (`updated_at > last_ts`)
- ✅ Rafraîchit l'UI si des données ont changé

### Synchronisation manuelle (test)

**Via VS Code Task:**
```
Terminal → Run Task → "Sync: run once (push+pull)"
```

**Via Python:**
```python
from src.sync.online_sync import OnlineSync

sync = OnlineSync()
result = sync.run_once()
print(result)  # {"pushed": 3, "pulled": 5}
```

### Marquer une modification locale comme "à pousser"

**Lors d'une création/modification:**
```python
import time
from src.sync.online_sync import DEVICE_ID

# Dans votre code d'insertion/update
with sqlite3.connect(SQLITE_PATH) as c:
    c.execute("""
        UPDATE envois 
        SET synced=0, updated_at=?, device_id=? 
        WHERE id=?
    """, (time.time(), DEVICE_ID, envoi_id))
    c.commit()
```

**Lors d'une suppression logique:**
```python
with sqlite3.connect(SQLITE_PATH) as c:
    c.execute("""
        UPDATE envois 
        SET deleted_at=?, synced=0, updated_at=?, device_id=? 
        WHERE id=?
    """, (time.time(), time.time(), DEVICE_ID, envoi_id))
    c.commit()
```

---

## Tests rapides

### Scénario 1: Push local → Supabase

1. **Pré-requis:** Base Supabase vide ou partiellement remplie
2. **Action:** Modifier/créer 1-2 envois dans l'app (référence "SYNC-TEST-1/2")
3. **Attente:** ≤ 10 secondes (ou lancer task "Sync: run once")
4. **Vérification:** Dans Supabase Table Editor, voir les nouvelles lignes

### Scénario 2: Offline → Online (mode dégradé)

1. **Action:** Couper le réseau (ou arrêter Supabase)
2. **Modifier:** 1-2 envois dans l'app (statut "En transit" → "Livré")
3. **Action:** Remettre le réseau
4. **Vérification:** Au tick suivant (≤10s), les modifications se poussent

### Scénario 3: Pull Supabase → Local

1. **Action:** Dans Supabase SQL Editor, modifier une valeur:
   ```sql
   UPDATE public.envois 
   SET description = 'Modifié depuis Supabase', 
       updated_at = EXTRACT(EPOCH FROM now())
   WHERE reference = 'SYNC-TEST-1';
   ```
2. **Attente:** ≤ 10 secondes
3. **Vérification:** Dans l'app, rafraîchir → la description a changé

### Scénario 4: Soft delete

1. **Action:** Supprimer un envoi dans l'app (bouton "Supprimer")
2. **Vérification local:** La ligne a `deleted_at` non NULL et `synced=0`
3. **Attente:** ≤ 10 secondes
4. **Vérification Supabase:** La ligne a `deleted_at` non NULL
5. **Pull retour:** La ligne locale est supprimée physiquement (DELETE)

---

## Résolution des conflits

### Stratégie: Last-Write-Wins (LWW)

Le système utilise la colonne `updated_at` pour résoudre les conflits:

- **Règle:** Le timestamp le plus récent l'emporte
- **Implémentation:** Upsert systématique (INSERT ... ON CONFLICT DO UPDATE)
- **Avantage:** Simple, déterministe, fonctionne en mode distribué
- **Inconvénient:** Perte potentielle de données si modifications concurrentes

### Exemple de conflit

```
Device A (offline):     Device B (online):
─────────────────       ──────────────────
14:00 → description="A" 14:05 → description="B"
      updated_at=1400         updated_at=1405

Device A revient online à 14:10:
─────────────────────────────────
Push: description="A" (updated_at=1400)
Pull: description="B" (updated_at=1405)
→ Résultat final: description="B" (1405 > 1400)
```

### Éviter les pertes de données (stratégies avancées)

Pour des cas d'usage critiques, envisager:

1. **Verrouillage optimiste:**
   - Ajouter colonne `version` (INTEGER)
   - Incrémenter à chaque modification
   - Rejeter les updates si `version` a changé côté serveur

2. **Fenêtre de détection de conflits:**
   - Ajouter colonne `conflict_window` (REAL, 300s par défaut)
   - Si `|local_updated_at - remote_updated_at| < 300s` → signaler conflit
   - Demander à l'utilisateur de choisir

3. **Merge sémantique:**
   - Pour des colonnes indépendantes (ex: `description` vs `statut`)
   - Merge colonne par colonne selon `updated_at` de chaque champ

**Note:** Ces stratégies ne sont pas implémentées dans la version actuelle (simplicité first).

---

## Dépannage

### Problème: Rien ne se synchronise

**Diagnostic:**
1. Vérifier le voyant Supabase (barre de statut): "Connecté" ?
2. Vérifier les logs console: `[sync] pushed=X pulled=Y`
3. Vérifier les colonnes locales:
   ```python
   from src.sync.online_sync import ensure_columns
   ensure_columns()
   ```

**Solution:**
- Si voyant rouge: vérifier SUPABASE_URL, SUPABASE_ANON_KEY dans `.env`
- Si pas de logs sync: vérifier que le thread démarre (voir `__init__`)

### Problème: Push fonctionne mais pas pull

**Diagnostic:**
```python
from src.sync.online_sync import get_last_pull_ts
print(f"Last pull: {get_last_pull_ts()}")  # Devrait augmenter après chaque pull
```

**Solution:**
- Vérifier que les colonnes Supabase existent: exécuter `add_sync_columns.sql`
- Vérifier les RLS policies: désactiver temporairement pour tester

### Problème: RLS policies bloquent les opérations

**Symptôme:**
```
[sync] push error: new row violates row-level security policy
```

**Solution:**
1. Vérifier l'authentification dans `SupabaseClient`:
   ```python
   from src.supabase_client import client
   # Si mode SDK: client.client devrait avoir un user authentifié
   # Si mode requests: vérifier headers Authorization
   ```

2. Désactiver temporairement RLS (DEV ONLY):
   ```sql
   ALTER TABLE public.envois DISABLE ROW LEVEL SECURITY;
   ```

3. Vérifier les policies existantes:
   ```sql
   SELECT * FROM pg_policies WHERE tablename='envois';
   ```

### Problème: Device ID change à chaque redémarrage

**Symptôme:**
```
Device ID: 12345678-abcd-... (différent à chaque fois)
```

**Solution:**
Le fichier `.device_id` n'est pas persisté. Vérifier:
```bash
ls -la .device_id
# Devrait exister et être lisible
```

Si manquant, créer manuellement:
```bash
echo "your-uuid-here" > .device_id
```

---

## Performance

### Optimisations actuelles

1. **Index sur updated_at:** Accélère les requêtes `WHERE updated_at > ?`
2. **Limit 2000:** Évite de charger toute la table en mémoire
3. **Batch processing:** Push par lots de 500 lignes max

### Métriques typiques

- **Push 100 lignes:** ~2-5 secondes (dépend latence réseau)
- **Pull 100 lignes:** ~1-3 secondes
- **Overhead thread:** ~10 MB RAM, CPU négligeable (sleep 10s)

### Scaling

Pour des volumes élevés (>10k lignes), envisager:

1. **Pagination du pull:**
   ```python
   # Modifier pull_remote_since() pour paginer
   offset = 0
   while True:
       res = supa.table("envois").select(...).range(offset, offset+2000).execute()
       if not res.data: break
       offset += 2000
   ```

2. **Delta encoding:** Ne synchroniser que les colonnes modifiées (complexe)
3. **Compression:** Compresser les payloads JSON (requiert middleware)

---

## API Reference

### `OnlineSync`

```python
class OnlineSync:
    def __init__(self, interval=10):
        """
        Créer un service de synchronisation.
        
        Args:
            interval: Intervalle en secondes entre les syncs auto
        """
    
    def run_once(self) -> dict:
        """
        Effectue une sync complète (push + pull).
        
        Returns:
            {"pushed": int, "pulled": int}
        """
    
    def start_background(self, is_online_callable, on_tick=None):
        """
        Démarre la sync en background (thread daemon).
        
        Args:
            is_online_callable: Fonction retournant bool (True si connecté)
            on_tick: Callback optionnel avec signature (result: dict) -> None
        
        Returns:
            Thread instance
        """
    
    def stop(self):
        """Arrête le thread de sync."""
```

### Fonctions utilitaires

```python
def ensure_columns():
    """Ajoute les colonnes de tracking si elles manquent (local)."""

def get_device_id() -> str:
    """Récupère ou génère l'UUID unique du device."""

def pull_unsynced(limit=500) -> List[Dict[str, Any]]:
    """Récupère les lignes locales non synchronisées (synced=0)."""

def push_batch(rows: List[Dict[str, Any]]) -> int:
    """Pousse un batch vers Supabase (upsert)."""

def pull_remote_since() -> int:
    """Pull les modifications distantes depuis le dernier pull."""
```

---

## Roadmap

### Version actuelle (v1.0)

- ✅ Push/pull automatique
- ✅ Soft delete
- ✅ Device tracking
- ✅ Last-write-wins

### Version future (v1.1)

- ⏳ **Conflit UI:** Fenêtre de dialogue pour résolution manuelle
- ⏳ **Delta sync:** Synchroniser uniquement les champs modifiés
- ⏳ **Compression:** Réduire la bande passante pour grosses tables
- ⏳ **Metrics:** Dashboard de monitoring (latence, erreurs, volume)

### Version future (v2.0)

- ⏳ **Verrouillage optimiste:** Colonne `version` + détection de conflits
- ⏳ **Sync sélective:** Choisir quelles tables/colonnes synchroniser
- ⏳ **Historique:** Table `envois_history` pour audit trail
- ⏳ **Webhooks:** Notifications push depuis Supabase (via Realtime)

---

## Ressources

### Fichiers concernés

- `src/sync/online_sync.py` – Service de synchronisation
- `scripts/sql/add_sync_columns.sql` – Migration Supabase
- `.vscode/tasks.json` – Task "Sync: run once"
- `.device_id` – UUID persistant du device

### Documentation externe

- [Supabase Python Client](https://github.com/supabase-community/supabase-py)
- [SQLite UPSERT](https://www.sqlite.org/lang_upsert.html)
- [Row Level Security (RLS)](https://supabase.com/docs/guides/auth/row-level-security)

### Support

En cas de problème, consulter:
1. Logs console: `[sync] ...`
2. Task "Sync: diagnostiquer (schéma + différences)"
3. Documentation `SYNC_GUIDE_RAPIDE.md`
