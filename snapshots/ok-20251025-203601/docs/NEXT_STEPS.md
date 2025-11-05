# Approche Simple - Fichiers créés et prochaines étapes

## Fichiers créés (Phase 10 - Simple)

### 1. Migration SQL
📄 `supabase/migrations/004_align_columns_safe.sql` (130 lignes)
- Ajoute colonnes canoniques et legacy
- Crée trigger `sync_qty_cols()` pour sync bidirectionnel
- Migration non-destructive (safe)
- Indexes pour performance

### 2. Service Python
📄 `src/sync/supabase_service.py` (170 lignes)
- `SUPA_ENVOIS_COLUMNS`: Whitelist des colonnes autorisées
- `ALIAS_MAP`: Mapping alias → canonique
- `_normalize_payload()`: Filtre et mappe les colonnes
- `upsert_envoi()`: Créer/mettre à jour envoi
- `mark_envoi_recu()`: Marquer comme reçu
- `get_envoi()`: Récupérer un envoi
- `list_envois()`: Lister envois

### 3. Script de test
📄 `scripts/test_supabase_simple.py` (150 lignes)
- Vérifie variables environnement
- Teste upsert, update, select
- Vérifie trigger sync (canonical ↔ legacy)
- Nettoyage automatique

### 4. Documentation
📄 `docs/SUPABASE_SIMPLE_GUIDE.md`
- Guide d'installation
- Exemples d'utilisation
- Mapping des colonnes
- Dépannage

📄 `docs/SUPABASE_APPROACHES_COMPARISON.md`
- Comparaison Comprehensive vs Simple
- Recommandation: **Simple**
- Migration d'une approche à l'autre
- Approche hybride

📄 `docs/NEXT_STEPS.md` (ce fichier)

## État actuel

### ✅ Terminé
- [x] Migration SQL 004 créée
- [x] Service Python `supabase_service.py` créé
- [x] Test script `test_supabase_simple.py` créé
- [x] Documentation complète

### ⏳ En attente
- [ ] Exécuter migration SQL dans Supabase
- [ ] Tester avec `test_supabase_simple.py`
- [ ] Décider: intégrer Simple ou garder Comprehensive
- [ ] Intégration dans `main.app.py` si Simple choisi
- [ ] Tests en production

## Prochaines étapes

### Étape 1: Exécuter la migration SQL ⚠️ IMPORTANT

1. Ouvrir Supabase Dashboard → SQL Editor
2. Copier le contenu de `supabase/migrations/004_align_columns_safe.sql`
3. Exécuter
4. Vérifier:
```sql
SELECT column_name FROM information_schema.columns 
WHERE table_name='envois' AND column_name LIKE '%qte%';
```

### Étape 2: Vérifier l'environnement

```powershell
# PowerShell
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print('URL:', os.getenv('SUPABASE_URL')[:30]); print('KEY:', os.getenv('SUPABASE_ANON_KEY')[:20])"
```

### Étape 3: Tester le service

```powershell
python scripts/test_supabase_simple.py
```

**Résultat attendu:**
```
✅ TEST TERMINÉ AVEC SUCCÈS
✓ Trigger sync OK: qte_prevue == quantite_prevue
✓ Trigger sync OK: qte_receptionnee == quantite_receptionnee
```

### Étape 4: Décider de l'approche

**Option A: Utiliser Simple (recommandé)**
- Plus simple à maintenir
- Migration sûre
- Trigger gère sync colonnes

**Option B: Garder Comprehensive**
- Calculs automatiques
- Validation stricte
- Logging détaillé

**Option C: Hybride**
- Migration 004 (safe)
- Service simple
- Ajouter calculs si besoin

Voir `docs/SUPABASE_APPROACHES_COMPARISON.md` pour aide à la décision.

### Étape 5: Intégrer dans main.app.py (si Simple choisi)

#### 5.1 Modifier imports

```python
# Ligne 29 - AVANT (Comprehensive)
from src.sync.sync_supabase import save_envoi_to_supabase, mark_envoi_received

# Ligne 29 - APRÈS (Simple)
from src.sync.supabase_service import upsert_envoi, mark_envoi_recu
```

#### 5.2 Modifier _mark_reception() (~ligne 3014)

```python
# AVANT (Comprehensive)
ok, err = self._data_layer.update_envoi(envoi_id, updates, ...)
if ok:
    mark_envoi_received(envoi_id, reception_data)

# APRÈS (Simple)
ok, err = self._data_layer.update_envoi(envoi_id, updates, ...)
if ok:
    mark_envoi_recu(
        row_id=envoi_id,
        qte_recue=updates.get("quantite_recue", 0),
        etat=updates.get("etat_reception", "Conforme"),
        receptionnaire=updates.get("receptionnaire"),
        date_reception=updates.get("date_reception"),
    )
```

#### 5.3 Modifier _close_envoi() (~ligne 3170)

Même pattern que _mark_reception()

### Étape 6: Tester dans l'application

1. Lancer l'app: `python main.app.py`
2. Créer un envoi de test
3. Marquer comme reçu
4. Vérifier dans Supabase:
```sql
SELECT id, reference, qte_prevue, quantite_prevue, 
       qte_receptionnee, quantite_receptionnee 
FROM envois 
WHERE reference = 'TEST-XXX';
```
5. Vérifier que les colonnes canonical et legacy sont synchronisées

### Étape 7: Monitoring

Activer logging pour surveiller:
```python
import logging
logging.basicConfig(level=logging.INFO)
```

Surveiller:
- Colonnes ignorées (DEBUG)
- Succès operations (INFO)
- Erreurs PostgREST (ERROR)

## Comparaison rapide

| Critère | Comprehensive | Simple |
|---------|---------------|--------|
| Lignes de code | 350 | 170 |
| Migration SQL | Destructive | Safe |
| Calculs auto | ✅ Oui | ❌ Non |
| Trigger Postgres | ❌ Non | ✅ Oui |
| Compatibilité legacy | ❌ Non | ✅ Oui |
| Maintenance | 😰 Complexe | 😊 Simple |
| **RECOMMANDATION** | ⚠️ | ✅ |

## Questions fréquentes

### Q: Puis-je utiliser les deux approches?
**R:** Oui, elles peuvent coexister. Mais pour simplicité, choisir une seule.

### Q: Comment migrer de Comprehensive à Simple?
**R:** 
1. Exécuter migration 004
2. Remplacer imports dans main.app.py
3. Adapter les appels de fonction
4. Tester

### Q: Les calculs ecart/delai sont perdus avec Simple?
**R:** Oui, mais peuvent être ajoutés facilement dans `mark_envoi_recu()` si nécessaire.

### Q: Le trigger impacte les performances?
**R:** Impact minimal (trigger BEFORE simple). Indexes créés pour optimisation.

### Q: Que faire si le trigger ne fonctionne pas?
**R:** Vérifier dans Supabase SQL Editor:
```sql
SELECT tgname FROM pg_trigger WHERE tgname = 'envois_qty_bi';
SELECT proname FROM pg_proc WHERE proname = 'sync_qty_cols';
```

## Commandes utiles

### Vérifier migration exécutée
```sql
SELECT column_name, data_type 
FROM information_schema.columns 
WHERE table_name='envois' 
ORDER BY column_name;
```

### Vérifier trigger
```sql
SELECT * FROM pg_trigger WHERE tgrelid = 'public.envois'::regclass;
```

### Forcer sync manuel (si trigger échoue)
```sql
UPDATE public.envois 
SET qte_prevue = COALESCE(qte_prevue, quantite_prevue),
    qte_receptionnee = COALESCE(qte_receptionnee, quantite_receptionnee);
```

### Tester service Python
```powershell
python scripts/test_supabase_simple.py
```

### Tester comprehensive (pour comparaison)
```powershell
python scripts/test_supabase_sync.py
```

## Résumé

**Phase 10 (Simple) est prête à être testée et intégrée.**

**Fichiers:**
- ✅ Migration SQL: `004_align_columns_safe.sql`
- ✅ Service: `src/sync/supabase_service.py`
- ✅ Test: `scripts/test_supabase_simple.py`
- ✅ Docs: Guide + Comparaison

**Prochaine action immédiate:**
1. Exécuter migration SQL dans Supabase
2. Tester avec `test_supabase_simple.py`
3. Décider: Simple vs Comprehensive vs Hybride

**Recommandation:** **Utiliser Simple (Phase 10)**
