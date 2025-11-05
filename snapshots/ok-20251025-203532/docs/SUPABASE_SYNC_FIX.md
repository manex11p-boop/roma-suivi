# Supabase Sync - Correction des Colonnes

## Problème Résolu

Le système de synchronisation écrivait des colonnes avec des noms incorrects dans Supabase `public.envois`, causant:
- Colonnes manquantes (qte_prev, qte_recue, ecart, delai_calcule, etc.)
- Données perdues lors du sync
- Calculs automatiques non effectués

## Solution Implémentée

### 1. Module `src/sync/sync_supabase.py` (NOUVEAU)

**Fonctions principales:**

```python
save_envoi_to_supabase(envoi: dict) -> None
```
- Mapping automatique: colonnes locales → Supabase
  - `id` → `uuid`
  - `quantite_prevue` → `qte_prev`
  - `quantite_receptionnee` → `qte_recue`
  - `poids_kg` → `poids`
- Normalisation des types (empty string → None)
- Calcul automatique de `ecart` si manquant
- Logs détaillés (WARN pour colonnes manquantes, INFO pour payload)

```python
mark_envoi_received(uuid: str, reception: dict) -> None
```
- Récupère qte_prev et date_envoi existants
- Calcule automatiquement:
  - `ecart = ABS(qte_prev - qte_recue)`
  - `delai_calcule = CEIL(heures entre envoi et réception)`
- Met à jour: qte_recue, date_reception, etat_reception, etc.

**Ground Truth - Colonnes exactes de `public.envois`:**
```sql
uuid (text, PK)
date_envoi (date)
statut (text)
qte_prev (numeric)
qte_recue (numeric)
ecart (numeric)
delai_calcule (int4)
receptionnaire (text)
date_reception (date)
etat_reception (text)
commentaire_reception (text)
date_prevue (date)
poids (numeric)
transporteur (text)
```

### 2. Modifications `src/sync/online_sync.py`

**Push (local → Supabase):**
- Utilise maintenant `save_envoi_to_supabase()` au lieu de `rest_upsert()` direct
- Tous les mappings de colonnes gérés automatiquement
- AVANT: écrivait `poids_kg`, `cout_transport` (colonnes inexistantes dans Supabase)
- APRÈS: écrit `poids`, ignore `cout_transport`, ajoute toutes les colonnes manquantes

**Pull (Supabase → local):**
- Lit depuis `public.envois` (PAS `envois_vue`)
- Colonnes SELECT correctes: `uuid, qte_prev, qte_recue, poids, ecart, delai_calcule...`
- Mapping inverse: `uuid→id`, `qte_prev→quantite_prevue`, `poids→poids_kg`

### 3. Test d'Intégration

**Script:** `scripts/test_supabase_sync.py`

Teste le workflow complet:
1. Création envoi avec `save_envoi_to_supabase()`
2. Vérification dans Supabase (SELECT *)
3. Marquage réception avec `mark_envoi_received()`
4. Validation des calculs:
   - `ecart = ABS(100 - 98) = 2`
   - `delai_calcule ≈ 53 heures`

**Exécution:**
```powershell
python scripts/test_supabase_sync.py
```

**Output attendu:**
```
✅ Envoi créé avec succès
✅ Envoi trouvé dans Supabase
✅ Réception marquée avec succès
✅ ecart correct: 2
✅ delai_calcule cohérent: 53h
✨ TEST RÉUSSI - Tous les champs sont corrects!
```

## Logging

**Nouveau comportement:**
```python
# Logs INFO
save_envoi_to_supabase: computed ecart=2
save_envoi_to_supabase: uuid=abc-123, payload_keys=['uuid', 'qte_prev', ...]
save_envoi_to_supabase: SUCCESS uuid=abc-123

# Logs WARNING
normalize_number: empty string converted to None
save_envoi_to_supabase: column 'receptionnaire' not in source envoi

# Logs ERROR (avec PostgREST body)
save_envoi_to_supabase: FAILED uuid=abc-123, error=...
save_envoi_to_supabase: PostgREST body={'code': '42P01', 'message': '...'}
```

## Migration Existante

Pour les données déjà en Supabase avec colonnes incorrectes:

1. Vérifier l'existant:
```sql
SELECT column_name, data_type 
FROM information_schema.columns 
WHERE table_name = 'envois' AND table_schema = 'public'
ORDER BY ordinal_position;
```

2. Si colonnes incorrectes (quantite_prevue au lieu de qte_prev):
```sql
-- Renommer colonnes
ALTER TABLE public.envois RENAME COLUMN quantite_prevue TO qte_prev;
ALTER TABLE public.envois RENAME COLUMN quantite_receptionnee TO qte_recue;
ALTER TABLE public.envois RENAME COLUMN poids_kg TO poids;
```

3. Ajouter colonnes manquantes:
```sql
ALTER TABLE public.envois ADD COLUMN IF NOT EXISTS ecart numeric;
ALTER TABLE public.envois ADD COLUMN IF NOT EXISTS delai_calcule int4;
ALTER TABLE public.envois ADD COLUMN IF NOT EXISTS receptionnaire text;
ALTER TABLE public.envois ADD COLUMN IF NOT EXISTS commentaire_reception text;
ALTER TABLE public.envois ADD COLUMN IF NOT EXISTS date_prevue date;
```

4. Recalculer les valeurs:
```sql
UPDATE public.envois 
SET ecart = ABS(qte_prev - COALESCE(qte_recue, 0))
WHERE qte_prev IS NOT NULL;

UPDATE public.envois 
SET delai_calcule = CEIL(EXTRACT(EPOCH FROM (date_reception::timestamp - date_envoi::timestamp)) / 3600)
WHERE date_envoi IS NOT NULL AND date_reception IS NOT NULL;
```

## Vérification Post-Migration

Après migration, tester avec:
```powershell
python scripts/test_supabase_sync.py
```

Vérifier dans Supabase Table Editor:
- Table: `public.envois`
- Colonnes visibles: `uuid`, `qte_prev`, `qte_recue`, `ecart`, `delai_calcule`
- Valeurs calculées non-NULL pour envois reçus

## Prochaines Étapes

- [ ] Mettre à jour `main.app.py` pour utiliser les nouvelles fonctions
- [ ] Remplacer appels directs `rest_upsert()` par `save_envoi_to_supabase()`
- [ ] Utiliser `mark_envoi_received()` lors de la réception
- [ ] Ajouter RLS policies si nécessaire
