# Guide de test de la synchronisation

## Étape 1: Exécuter la migration Supabase

Dans **Supabase SQL Editor**, exécutez:
```bash
scripts/sql/add_sync_columns.sql
```

Cette migration ajoute les colonnes nécessaires en `double precision` (compatible SQLite REAL).

## Étape 2: Créer un envoi de test

```python
from src.sync.sync_helpers import create_with_sync
import sqlite3
from src.config import db_file

conn = sqlite3.connect(str(db_file()))
envoi_id = create_with_sync(conn, {
    'reference': 'SYNC-TEST-001',
    'type': 'Colis',
    'expediteur': 'Alice',
    'destinataire': 'Bob',
    'statut': 'En transit',
    'date_envoi': '2025-10-22'
})
conn.commit()
print(f'Envoi créé: {envoi_id}')
```

## Étape 3: Lancer la synchronisation

Dans VS Code:
```
Terminal → Run Task → "Sync: run once (push+pull)"
```

**Résultat attendu:**
```json
{'pushed': 1, 'pulled': 0}
```

## Étape 4: Vérifier dans Supabase

1. Ouvrir **Supabase Dashboard**
2. Aller dans **Table Editor → public.envois**
3. Cliquer sur **Refresh**
4. L'envoi `SYNC-TEST-001` doit apparaître

## Dépannage

### Erreur: "invalid input syntax for type timestamp"

**Cause:** Supabase attend `double precision`, pas `timestamptz`

**Solution:** Ré-exécutez la migration SQL complète:
```sql
-- Supprimer les colonnes mal typées
ALTER TABLE public.envois DROP COLUMN IF EXISTS updated_at;
ALTER TABLE public.envois DROP COLUMN IF EXISTS deleted_at;

-- Recréer avec le bon type
ALTER TABLE public.envois
  ADD COLUMN updated_at double precision DEFAULT EXTRACT(EPOCH FROM now()),
  ADD COLUMN deleted_at double precision;
```

### Erreur: "null value in column updated_at violates not-null constraint"

**Cause:** Anciennes lignes sans `updated_at`

**Solution:** Remplir les valeurs NULL:
```sql
UPDATE public.envois 
SET updated_at = EXTRACT(EPOCH FROM now())
WHERE updated_at IS NULL;
```

### Rien ne se synchronise (pushed=0)

**Diagnostic:**
```python
import sqlite3
from src.config import db_file

conn = sqlite3.connect(str(db_file()))
c = conn.execute('SELECT COUNT(*) FROM envois WHERE IFNULL(synced,0)=0')
print(f'Lignes à pousser: {c.fetchone()[0]}')
```

**Solution:** Utiliser les helpers `create_with_sync()` et `update_with_sync()` au lieu des INSERT/UPDATE directs.

## Test complet en une commande

```bash
# 1. Migration locale
Terminal → Run Task → "SQLite: activer offline-first (colonnes + triggers)"

# 2. Créer envoi + sync
python -c "from src.sync.sync_helpers import create_with_sync; import sqlite3; from src.config import db_file; from src.sync.online_sync import OnlineSync; conn = sqlite3.connect(str(db_file())); create_with_sync(conn, {'reference': 'TEST-FINAL', 'type': 'Colis', 'expediteur': 'Test', 'destinataire': 'Supabase', 'statut': 'En cours', 'date_envoi': '2025-10-22'}); conn.commit(); s = OnlineSync(); result = s.run_once(); print(result)"
```

## Prochaine étape: RLS Policies

Une fois la sync fonctionnelle, demandez pour les policies RLS restrictives (par device ou par utilisateur).
