# Guide d'utilisation - Approche Supabase Simple

## Vue d'ensemble

Cette approche utilise:
- **Migration SQL sécurisée** (004_align_columns_safe.sql) - ajoute colonnes sans supprimer
- **Trigger Postgres** pour synchroniser automatiquement canonical ↔ legacy
- **Service Python simple** (supabase_service.py) - normalisation et filtrage des colonnes

## Étapes d'installation

### 1. Exécuter la migration SQL

Dans l'éditeur SQL de Supabase:

```sql
-- Copier/coller le contenu de:
-- supabase/migrations/004_align_columns_safe.sql
```

Cette migration:
- ✅ Ajoute `id UUID PRIMARY KEY` si manquant
- ✅ Ajoute colonnes canoniques: `qte_prevue`, `qte_receptionnee`, `poids_kg`, `cout`
- ✅ Ajoute colonnes legacy: `quantite_prevue`, `quantite_receptionnee`, `cout_transport`
- ✅ Crée trigger `sync_qty_cols()` pour sync bidirectionnel
- ✅ Crée indexes pour performance
- ✅ Migre données existantes

### 2. Vérifier la migration

```sql
-- Vérifier les colonnes créées
SELECT column_name, data_type 
FROM information_schema.columns 
WHERE table_name = 'envois' 
  AND column_name LIKE '%qte%'
ORDER BY column_name;

-- Devrait retourner:
-- qte_prevue | numeric
-- qte_receptionnee | numeric
-- quantite_prevue | numeric
-- quantite_receptionnee | numeric
```

### 3. Vérifier les variables d'environnement

```powershell
# PowerShell
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print('SUPABASE_URL:', os.getenv('SUPABASE_URL')[:30]+'...'); print('SUPABASE_ANON_KEY:', os.getenv('SUPABASE_ANON_KEY')[:20]+'...')"
```

Vérifier que `.env` ou `config/config.yaml` contient:
```yaml
supabase:
  url: "https://your-project.supabase.co"
  anon_key: "eyJ..."
```

### 4. Tester le service

```powershell
python scripts/test_supabase_simple.py
```

Le test doit afficher:
```
[1/5] Vérification des variables d'environnement...
   ✓ SUPABASE_URL: https://...
   ✓ SUPABASE_ANON_KEY: eyJ...

[2/5] Import du service...
   ✓ Service importé

[3/5] Upsert d'un envoi de test...
   ✓ Upsert OK: {'status': 'OK', 'count': 1, ...}

[4/5] Vérification des colonnes (canonical + legacy)...
   ✓ Envoi récupéré:
     - qte_prevue (canonical): 10
     - quantite_prevue (legacy): 10
   ✓ Trigger sync OK: qte_prevue == quantite_prevue

[5/5] Marquer comme reçu...
   ✓ Réception OK: {'status': 'OK', 'updated': 1}

✅ TEST TERMINÉ AVEC SUCCÈS
```

## Utilisation dans le code

### Import

```python
from src.sync.supabase_service import (
    upsert_envoi,
    mark_envoi_recu,
    get_envoi,
    list_envois,
)
```

### Créer/Mettre à jour un envoi

```python
envoi_data = {
    "id": "uuid-here",  # Obligatoire pour upsert
    "reference": "ENV-2025-001",
    "type": "Colis",
    "expediteur": "Paris HQ",
    "destinataire": "Lyon Warehouse",
    "qte_prevue": 10,  # Canonical column
    "poids_kg": 25.5,
    "cout": 45.00,
    # Vous pouvez aussi utiliser les noms legacy:
    # "quantite_prevue": 10,  # Sera mappé à qte_prevue
}

result = upsert_envoi(envoi_data)
# {"status": "OK", "count": 1, "ids": ["uuid-here"]}
```

### Marquer comme reçu

```python
result = mark_envoi_recu(
    row_id="uuid-here",
    qte_recue=8,
    etat="Non conforme",
    receptionnaire="Jean Dupont",
    date_reception=time.time(),  # Optional, default=now
)
# {"status": "OK", "updated": 1}
```

### Récupérer un envoi

```python
envoi = get_envoi("uuid-here")
# {'id': 'uuid-here', 'qte_prevue': 10, 'quantite_prevue': 10, ...}
```

## Mapping des colonnes

Le service normalise automatiquement:

| Nom local/legacy       | Nom canonical (Supabase) | Synchronisé par trigger |
|------------------------|--------------------------|-------------------------|
| `uuid`                 | `id`                     | -                       |
| `quantite_prevue`      | `qte_prevue`             | ✅ Oui                  |
| `quantite_receptionnee`| `qte_receptionnee`       | ✅ Oui                  |
| `quantite_recue`       | `qte_receptionnee`       | ✅ Oui                  |
| `qte_recue`            | `qte_receptionnee`       | ✅ Oui                  |
| `cout_transport`       | `cout`                   | -                       |
| `poids`                | `poids_kg`               | -                       |

**Note:** Grce au trigger, vous pouvez écrire soit `qte_prevue` soit `quantite_prevue`, l'autre colonne sera automatiquement synchronisée.

## Colonnes autorisées

Seules ces colonnes sont écrites dans `public.envois`:

```python
SUPA_ENVOIS_COLUMNS = {
    "id", "reference", "type", "description",
    "expediteur", "destinataire", "statut", "etat_reception",
    "date_envoi", "date_reception", "adresse", "receptionnaire",
    "qte_prevue", "qte_receptionnee", "poids_kg",
    "transporteur", "mode", "cout",
}
```

Les autres colonnes sont ignorées (logged en debug).

## Logging

Le service log automatiquement:
- **DEBUG:** Colonnes ignorées, payload keys
- **INFO:** Succès operations, nombre de colonnes gardées
- **WARNING:** ID manquant, envoi non trouvé
- **ERROR:** Erreurs avec détails PostgREST

Configurer le logging:
```python
import logging
logging.basicConfig(level=logging.INFO)
```

## Dépannage

### Trigger ne fonctionne pas

```sql
-- Vérifier que le trigger existe
SELECT tgname FROM pg_trigger WHERE tgname = 'envois_qty_bi';

-- Vérifier la fonction
SELECT proname FROM pg_proc WHERE proname = 'sync_qty_cols';

-- Re-créer si nécessaire (copier de 004_align_columns_safe.sql)
```

### Colonnes manquantes

```sql
-- Lister toutes les colonnes de envois
SELECT column_name, data_type 
FROM information_schema.columns 
WHERE table_name = 'envois'
ORDER BY column_name;

-- Ajouter manuellement si nécessaire
ALTER TABLE public.envois ADD COLUMN IF NOT EXISTS qte_prevue numeric;
```

### Erreur "column does not exist"

- Exécutez la migration SQL 004
- Vérifiez que vous écrivez bien les noms canoniques
- Le service devrait filtrer automatiquement les colonnes invalides

### Colonnes canonical/legacy désynchronisées

```sql
-- Forcer la synchronisation
UPDATE public.envois 
SET qte_prevue = COALESCE(qte_prevue, quantite_prevue),
    qte_receptionnee = COALESCE(qte_receptionnee, quantite_receptionnee);

UPDATE public.envois 
SET quantite_prevue = qte_prevue,
    quantite_receptionnee = qte_receptionnee;
```

## Différences avec l'approche comprehensive

| Aspect              | Comprehensive (Phase 9) | Simple (Phase 10)      |
|---------------------|-------------------------|------------------------|
| Calculs Python      | ✅ ecart, delai_calcule | ❌ Non                 |
| Logging détaillé    | ✅ WARN/INFO/ERROR      | ✅ INFO/ERROR          |
| Validation types    | ✅ Decimal, dates       | ⚠️ Basique             |
| Sync colonnes       | ❌ Application          | ✅ Trigger Postgres    |
| Complexité code     | Haute (350 lignes)      | Basse (170 lignes)     |
| Migration SQL       | Renommer (destructif)   | Ajouter (sûr)          |
| Compatibilité       | ⚠️ Casse legacy         | ✅ Garde legacy        |

## Prochaines étapes

1. ✅ Migration SQL exécutée
2. ✅ Test simple réussi
3. ⏳ Intégrer dans `main.app.py`:
   - Remplacer `from src.sync.sync_supabase import ...`
   - Par `from src.sync.supabase_service import ...`
4. ⏳ Tester dans l'application:
   - Créer envoi → vérifier dans Supabase
   - Marquer reçu → vérifier trigger sync
5. ⏳ Monitoring en production
