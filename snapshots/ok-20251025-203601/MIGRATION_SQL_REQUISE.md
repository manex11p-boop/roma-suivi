# ✅ DIAGNOSTIC TERMINÉ - Action requise

## 🎯 Problème identifié

Le diagnostic a trouvé que **les colonnes nécessaires n'existent pas dans votre table Supabase `envois`**.

```
❌ ERREUR: column envois.qte_receptionnee does not exist
```

## 🔧 Solution: Exécuter la migration SQL

### Étape 1: Ouvrir Supabase SQL Editor

1. Allez sur https://supabase.com/dashboard
2. Ouvrez votre projet
3. Dans le menu de gauche, cliquez sur **SQL Editor**

### Étape 2: Copier et exécuter ce SQL

**Copiez ce code SQL et exécutez-le dans l'éditeur SQL:**

```sql
-- Migration sécurisée: ajoute les colonnes nécessaires
-- Ne supprime rien, compatible avec données existantes

-- 1. Assurer que la colonne 'id' existe comme clé primaire UUID
DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM information_schema.columns
    WHERE table_schema='public' AND table_name='envois' AND column_name='id'
  ) THEN
    EXECUTE 'ALTER TABLE public.envois ADD COLUMN id uuid PRIMARY KEY DEFAULT gen_random_uuid()';
  END IF;
END $$;

-- 2. Ajouter les colonnes canoniques (nouvelles)
ALTER TABLE public.envois
  ADD COLUMN IF NOT EXISTS reference text,
  ADD COLUMN IF NOT EXISTS qte_prevue numeric,
  ADD COLUMN IF NOT EXISTS qte_receptionnee numeric,
  ADD COLUMN IF NOT EXISTS poids_kg numeric,
  ADD COLUMN IF NOT EXISTS cout numeric;

-- 3. Ajouter les colonnes legacy pour compatibilité
ALTER TABLE public.envois
  ADD COLUMN IF NOT EXISTS quantite_prevue numeric,
  ADD COLUMN IF NOT EXISTS quantite_receptionnee numeric,
  ADD COLUMN IF NOT EXISTS cout_transport numeric;

-- 4. Créer une fonction trigger pour synchroniser canonical ↔ legacy
CREATE OR REPLACE FUNCTION public.sync_qty_cols()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  -- Sync qte_prevue ↔ quantite_prevue
  IF NEW.qte_prevue IS NOT NULL THEN
    NEW.quantite_prevue := NEW.qte_prevue;
  ELSIF NEW.quantite_prevue IS NOT NULL AND NEW.qte_prevue IS NULL THEN
    NEW.qte_prevue := NEW.quantite_prevue;
  END IF;
  
  -- Sync qte_receptionnee ↔ quantite_receptionnee
  IF NEW.qte_receptionnee IS NOT NULL THEN
    NEW.quantite_receptionnee := NEW.qte_receptionnee;
  ELSIF NEW.quantite_receptionnee IS NOT NULL AND NEW.qte_receptionnee IS NULL THEN
    NEW.qte_receptionnee := NEW.quantite_receptionnee;
  END IF;
  
  RETURN NEW;
END $$;

-- 5. Créer le trigger (si pas déjà existant)
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_trigger WHERE tgname='envois_qty_bi') THEN
    CREATE TRIGGER envois_qty_bi
      BEFORE INSERT OR UPDATE ON public.envois
      FOR EACH ROW EXECUTE FUNCTION public.sync_qty_cols();
  END IF;
END $$;

-- 6. Créer des index pour la performance
CREATE INDEX IF NOT EXISTS envois_ref_idx      ON public.envois(reference);
CREATE INDEX IF NOT EXISTS envois_qte_prev_idx ON public.envois(qte_prevue);
CREATE INDEX IF NOT EXISTS envois_qte_recu_idx ON public.envois(qte_receptionnee);
CREATE INDEX IF NOT EXISTS envois_statut_idx   ON public.envois(statut);
CREATE INDEX IF NOT EXISTS envois_date_envoi_idx ON public.envois(date_envoi);

-- 7. Migrer les données existantes (si legacy columns ont des données)
UPDATE public.envois 
SET qte_prevue = COALESCE(qte_prevue, quantite_prevue),
    qte_receptionnee = COALESCE(qte_receptionnee, quantite_receptionnee)
WHERE qte_prevue IS NULL OR qte_receptionnee IS NULL;

-- 8. Vérification
SELECT 
  column_name, 
  data_type,
  is_nullable
FROM information_schema.columns 
WHERE table_name='envois' 
  AND column_name LIKE '%qte%'
ORDER BY column_name;
```

### Étape 3: Vérifier l'exécution

Après avoir exécuté le SQL, vous devriez voir:

```
✅ Commande réussie
```

Et le résultat de la vérification finale devrait montrer:

```
column_name              | data_type | is_nullable
-------------------------+-----------+-------------
qte_prevue              | numeric   | YES
qte_receptionnee        | numeric   | YES
quantite_prevue         | numeric   | YES
quantite_receptionnee   | numeric   | YES
```

### Étape 4: Re-tester

Une fois la migration exécutée, relancez le diagnostic:

```powershell
python scripts/diag_supabase.py
```

**Résultat attendu:**

```
✅ DIAGNOSTIC TERMINÉ AVEC SUCCÈS
  ✓ Connexion Supabase OK
  ✓ Table 'envois' accessible
  ✓ Colonnes critiques présentes
  ✓ Permissions d'écriture OK
```

## 📋 Que fait cette migration?

✅ **Ajoute les colonnes canoniques** (qte_prevue, qte_receptionnee, poids_kg, cout)
✅ **Garde les colonnes legacy** (quantite_prevue, quantite_receptionnee) pour compatibilité
✅ **Crée un trigger automatique** qui synchronise canonical ↔ legacy
✅ **Migre les données existantes** vers les nouvelles colonnes
✅ **Ajoute des index** pour améliorer les performances
✅ **100% non-destructif** - ne supprime rien!

## ⚠️ Important

- Cette migration est **sûre** et **non-destructive**
- Elle **ne supprime aucune donnée**
- Elle **ne casse pas le code existant**
- Le trigger synchronise automatiquement les deux formats de colonnes

## 🆘 En cas de problème

Si vous avez une erreur lors de l'exécution du SQL:

### Erreur "permission denied"
→ Assurez-vous d'être connecté comme propriétaire du projet

### Erreur "table does not exist"
→ Vérifiez que vous êtes dans le bon projet et que la table s'appelle bien `envois`

### Autre erreur
→ Copiez le message d'erreur complet et partagez-le

## ✨ Après la migration

Une fois la migration terminée avec succès:

1. ✅ Relancez `python scripts/diag_supabase.py` (doit être vert)
2. ✅ Testez la sync: `python scripts/test_supabase_simple.py`
3. ✅ Lancez l'application: `python main.app.py`
4. ✅ Créez un envoi → il devrait apparaître dans Supabase!

---

**📄 Le code SQL complet est aussi disponible dans:**
`supabase/migrations/004_align_columns_safe.sql`
