# Comparaison des approches de synchronisation Supabase

## Vue d'ensemble

Deux implémentations complètes existent pour fixer la synchronisation Supabase:

- **Approche A (Phase 9): Comprehensive** - Contrôle total en Python
- **Approche B (Phase 10): Simple** - Délégation au serveur Postgres

## Comparaison détaillée

### Architecture

| Aspect | Comprehensive | Simple |
|--------|---------------|--------|
| **Fichier principal** | `src/sync/sync_supabase.py` (350 lignes) | `src/sync/supabase_service.py` (170 lignes) |
| **Logique calculs** | Python | Application/Postgres |
| **Sync colonnes** | Python (mapping manuel) | Postgres (trigger automatique) |
| **Migration SQL** | 003_fix_envois_columns.sql (renommer) | 004_align_columns_safe.sql (ajouter) |
| **Complexité** | Haute | Basse |

### Fonctionnalités

#### Comprehensive (Phase 9)

**✅ Avantages:**
- Calculs automatiques: `ecart = ABS(qte_prev - qte_recue)`, `delai_calcule = CEIL(heures)`
- Validation stricte des types: Decimal, dates epoch
- Logging détaillé: WARN/INFO/ERROR avec payload PostgREST
- Normalisation complète: empty string → None
- Contrôle total sur la logique business

**❌ Inconvénients:**
- Code plus complexe (350 lignes)
- Logique dupliquée (calculs aussi dans Postgres?)
- Migration destructive (renommer colonnes)
- Incompatible avec code legacy qui utilise anciens noms
- Plus difficile à maintenir

**Fichiers créés:**
- `src/sync/sync_supabase.py`
- `scripts/test_supabase_sync.py`
- `supabase/migrations/003_fix_envois_columns.sql`
- `docs/SUPABASE_SYNC_FIX.md`
- `docs/TEST_GUIDE.md`

**Intégration dans main.app.py:**
```python
# Ligne 29
from src.sync.sync_supabase import save_envoi_to_supabase, mark_envoi_received

# Ligne ~3014 (_mark_reception)
if ok:
    mark_envoi_received(envoi_id, reception_data)

# Ligne ~3170 (_close_envoi)
if ok:
    mark_envoi_received(envoi_id, reception_data)
```

#### Simple (Phase 10)

**✅ Avantages:**
- Code plus simple (170 lignes)
- Migration non-destructive (ajoute colonnes sans renommer)
- Trigger Postgres gère sync canonical ↔ legacy automatiquement
- Compatible avec code existant (garde colonnes legacy)
- Plus facile à maintenir
- Séparation des responsabilités (DB gère sync colonnes)

**❌ Inconvénients:**
- Pas de calculs automatiques (ecart/delai)
- Validation types basique
- Dépend du trigger Postgres (couplage DB)
- Logging moins détaillé

**Fichiers créés:**
- `src/sync/supabase_service.py`
- `scripts/test_supabase_simple.py`
- `supabase/migrations/004_align_columns_safe.sql`
- `docs/SUPABASE_SIMPLE_GUIDE.md`

**Intégration (à faire):**
```python
# Remplacer import dans main.app.py
from src.sync.supabase_service import upsert_envoi, mark_envoi_recu

# Simplifier _mark_reception
if ok:
    mark_envoi_recu(envoi_id, qte_recue=..., etat=..., ...)
```

### Migration SQL

#### 003_fix_envois_columns.sql (Comprehensive)

```sql
-- ❌ DESTRUCTIF - Renomme colonnes
ALTER TABLE envois RENAME COLUMN quantite_prevue TO qte_prevue;
ALTER TABLE envois RENAME COLUMN quantite_receptionnee TO qte_receptionnee;

-- ⚠️ RISQUE: Code legacy cassé
-- SELECT quantite_prevue FROM envois; -- ERROR: column does not exist
```

**Impact:**
- Casse le code qui utilise anciens noms
- Nécessite update de TOUTES les queries
- Migration difficile à rollback

#### 004_align_columns_safe.sql (Simple)

```sql
-- ✅ NON-DESTRUCTIF - Ajoute colonnes
ALTER TABLE envois 
  ADD COLUMN IF NOT EXISTS qte_prevue numeric,
  ADD COLUMN IF NOT EXISTS qte_receptionnee numeric;

ALTER TABLE envois 
  ADD COLUMN IF NOT EXISTS quantite_prevue numeric,
  ADD COLUMN IF NOT EXISTS quantite_receptionnee numeric;

-- ✅ TRIGGER: Sync automatique
CREATE OR REPLACE FUNCTION sync_qty_cols() RETURNS trigger AS $$
BEGIN
  IF NEW.qte_prevue IS NOT NULL THEN 
    NEW.quantite_prevue := NEW.qte_prevue;
  END IF;
  IF NEW.quantite_prevue IS NOT NULL AND NEW.qte_prevue IS NULL THEN 
    NEW.qte_prevue := NEW.quantite_prevue;
  END IF;
  -- Same for qte_receptionnee
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;
```

**Impact:**
- Code legacy continue de fonctionner
- Nouveau code peut utiliser noms canoniques
- Transition en douceur
- Facile à rollback (DROP TRIGGER)

### Test et validation

#### Comprehensive
```powershell
python scripts/test_supabase_sync.py
```

**Teste:**
- Création envoi avec calculs
- Réception avec ecart/delai automatiques
- Validation types (Decimal, epoch)
- Logging détaillé

**Durée:** ~5-10s (plus de vérifications)

#### Simple
```powershell
python scripts/test_supabase_simple.py
```

**Teste:**
- Upsert avec normalisation payload
- Réception basique
- Trigger sync canonical ↔ legacy
- Variables environnement

**Durée:** ~3-5s (plus rapide)

### Logging

#### Comprehensive
```python
# Très détaillé
logger.warning(f"DB column 'ecart' missing in local row {row.get('uuid')}")
logger.warning(f"Numeric field 'qte_prev' was empty string → None")
logger.info(f"Final payload: {payload}")
logger.error(f"PostgREST error: {response.json()}")
```

#### Simple
```python
# Basique mais suffisant
logger.debug(f"normalize_payload: skipped columns {skipped}")
logger.info(f"normalize_payload: {len(out)}/{len(row)} columns kept")
logger.info(f"upsert_envoi: SUCCESS, ids={ids}")
logger.error(f"upsert_envoi: FAILED, error={e}")
```

## Recommandation

### Utiliser **SIMPLE (Phase 10)** si:

- ✅ Priorité: simplicité et maintenance
- ✅ Calculs ecart/delai pas critiques (déjà dans app?)
- ✅ Code legacy doit continuer à fonctionner
- ✅ Migration non-destructive préférée
- ✅ Équipe confortable avec triggers Postgres

### Utiliser **COMPREHENSIVE (Phase 9)** si:

- ✅ Calculs automatiques (ecart/delai) essentiels
- ✅ Validation stricte des types requise
- ✅ Logging détaillé pour debugging
- ✅ Contrôle total sur logique business
- ✅ Code legacy peut être migré

## Approche hybride (recommandé)

**Combiner le meilleur des deux:**

1. ✅ **Utiliser migration 004 (safe)** - ajoute colonnes + trigger
2. ✅ **Utiliser supabase_service.py** - simple et efficace
3. ✅ **Ajouter calculs ecart/delai** dans service si nécessaire:

```python
# Dans supabase_service.py
def mark_envoi_recu(...):
    # Fetch existing
    envoi = get_envoi(row_id)
    qte_prev = envoi.get("qte_prevue", 0)
    
    # Calculate
    ecart = abs(qte_prev - qte_recue)
    
    update = {
        "qte_receptionnee": qte_recue,
        "ecart": ecart,  # Add to SUPA_ENVOIS_COLUMNS
        ...
    }
```

**Avantages hybride:**
- ✅ Migration sûre (004)
- ✅ Code simple (supabase_service.py)
- ✅ Calculs si nécessaire (ajout progressif)
- ✅ Trigger gère sync colonnes

## Décision recommandée

**Pour ce projet, recommandation = SIMPLE (Phase 10) car:**

1. Migration 004 est sûre et non-destructive
2. Trigger Postgres gère sync automatiquement
3. Code plus simple à maintenir (170 vs 350 lignes)
4. Compatible avec code existant
5. Calculs ecart/delai peuvent être ajoutés progressivement si besoin

**Prochaines étapes:**

1. ✅ Exécuter migration 004 dans Supabase
2. ✅ Tester avec `test_supabase_simple.py`
3. ⏳ Décider si intégrer dans main.app.py ou garder comprehensive
4. ⏳ Si integration: remplacer imports et appels
5. ⏳ Tester en production

## Migration d'une approche à l'autre

### Passer de Comprehensive à Simple

```python
# main.app.py - Avant (Comprehensive)
from src.sync.sync_supabase import save_envoi_to_supabase, mark_envoi_received

mark_envoi_received(envoi_id, reception_data)

# main.app.py - Après (Simple)
from src.sync.supabase_service import upsert_envoi, mark_envoi_recu

mark_envoi_recu(
    row_id=envoi_id,
    qte_recue=reception_data["quantite_recue"],
    etat=reception_data["etat_reception"],
    receptionnaire=reception_data.get("receptionnaire"),
)
```

### Garder les deux (coexistence)

Les deux peuvent coexister temporairement:
- Comprehensive: features avancées, calculs
- Simple: operations courantes

Choisir progressivement en fonction des besoins.

## Conclusion

**Phase 9 (Comprehensive):** Solution robuste mais complexe  
**Phase 10 (Simple):** Solution pragmatique et maintenable  

**Recommandation finale:** Commencer avec **SIMPLE**, ajouter calculs si nécessaire.
