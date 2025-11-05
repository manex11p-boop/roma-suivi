# 🚨 PROBLÈME BLOQUANT: Trigger Supabase incompatible

**Date:** 2025-10-22 14:20  
**Status:** ❌ **BLOQUÉ** - Impossible de faire des UPDATE sur `public.envois`

---

## Symptômes

Tout UPDATE (PATCH) ou UPSERT sur la table `envois` échoue avec:

```
ERROR 22P02: invalid input syntax for type double precision: "2025-10-22 14:XX:XX.XXXXXX+00"
```

### Tests effectués

1. ✅ **INSERT (POST)** fonctionne
2. ❌ **UPDATE (PATCH)** échoue
3. ❌ **UPSERT (POST with conflict)** échoue lors de l'update

### Payload testé (minimal)

```python
{
    "id": "cb0c29cc-e941-4012-84ab-4b02ddba2cee",
    "qte_recue": 40.0,
    "receptionnaire": "Test",
    "date_reception": "2025-10-22",
    "statut": "Test"
}
```

**Résultat:** Erreur 22P02

---

## Diagnostic

### Cause probable

Un **trigger PostgreSQL** s'exécute sur UPDATE et tente d'insérer un timestamp avec timezone (`timestamptz`) dans une colonne de type `double precision`.

### Colonnes suspectées

Selon `check_supabase_schema.py`:
- `updated_at` est actuellement de type `float` (Unix timestamp)
- Mais un trigger appelle probablement `NOW()` qui retourne un `timestamptz`

### Triggers possibles

Triggers Supabase standards:
- `handle_updated_at()` - Met à jour automatically
- Triggers custom créés dans le projet

---

## Solutions à explorer

### Option 1: Modifier le type de colonne `updated_at` ✅ RECOMMANDÉ

```sql
-- Dans Supabase SQL Editor
ALTER TABLE public.envois 
ALTER COLUMN updated_at TYPE timestamptz 
USING to_timestamp(updated_at);

-- Ou recreer le trigger avec bonne conversion
CREATE OR REPLACE FUNCTION handle_updated_at()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = EXTRACT(EPOCH FROM NOW());
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;
```

### Option 2: Désactiver le trigger temporairement

```sql
-- Lister les triggers
SELECT tgname, tgrelid::regclass 
FROM pg_trigger 
WHERE tgrelid = 'public.envois'::regclass;

-- Désactiver
ALTER TABLE public.envois DISABLE TRIGGER [nom_trigger];
```

### Option 3: Bypass trigger avec session_replication_role

```sql
SET session_replication_role = 'replica';
-- Faire les UPDATEs
SET session_replication_role = 'origin';
```

**⚠️  Nécessite permissions superuser**

---

## Actions immédiates requises

1. ✅ Accéder au dashboard Supabase SQL Editor
2. ✅ Identifier le trigger problématique:
   ```sql
   SELECT * FROM pg_trigger WHERE tgrelid = 'public.envois'::regclass;
   ```
3. ✅ Vérifier le type de `updated_at`:
   ```sql
   SELECT column_name, data_type, udt_name 
   FROM information_schema.columns 
   WHERE table_name = 'envois' AND column_name = 'updated_at';
   ```
4. ✅ Appliquer fix (Option 1 recommandée)

---

## Impact

- ❌ Impossible de marquer réceptions dans Supabase
- ❌ Sync bidirectionnelle bloquée
- ✅ Créations fonctionnent (workaround partiel)

---

## Workaround temporaire

Utiliser uniquement INSERT (pas d'UPDATE):
- Créer nouvel envoi à chaque modification
- Marquer ancien comme `deleted_at`
- ⚠️  Non optimal, pollue la DB

---

**NEXT STEP:** Accès SQL direct Supabase pour corriger trigger/colonne
