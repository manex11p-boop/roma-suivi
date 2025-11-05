# 🔧 Guide d'Application - Migration Supabase

## Objectif
Corriger le trigger `updated_at` qui causait l'erreur `22P02` et optimiser Supabase pour ROMA.

---

## 🚀 Application (3 méthodes)

### Méthode 1: Via Supabase Dashboard (RECOMMANDÉ)

1. **Ouvrir Supabase Dashboard**
   - URL: https://supabase.com/dashboard
   - Projet: xsixsiibpixezqgxhmax

2. **Aller dans SQL Editor**
   - Menu latéral → SQL Editor
   - Ou: https://supabase.com/dashboard/project/xsixsiibpixezqgxhmax/sql

3. **Copier-coller le fichier SQL**
   ```
   supabase/migrations/001_fix_updated_at_trigger.sql
   ```
   - Ouvrir le fichier
   - Sélectionner tout (Ctrl+A)
   - Copier (Ctrl+C)
   - Coller dans SQL Editor

4. **Exécuter**
   - Cliquer sur "Run" ou Ctrl+Enter
   - Attendre confirmation: "Success"
   - Vérifier les NOTICE messages en bas

5. **Vérifier**
   - Aller dans Table Editor → envois
   - Vérifier colonne `updated_at` → Type: `float8` (double precision)

---

### Méthode 2: Via Supabase CLI

```powershell
# Installer Supabase CLI si pas déjà fait
npm install -g supabase

# Se connecter
supabase login

# Lier au projet
supabase link --project-ref xsixsiibpixezqgxhmax

# Appliquer migration
supabase db push

# Ou exécuter directement
supabase db execute -f supabase/migrations/001_fix_updated_at_trigger.sql
```

---

### Méthode 3: Via Python (script d'application)

```powershell
# Depuis le terminal dans SUIVI_clean
C:/Users/manex/OneDrive/Bureau/SUIVI/SUIVI_clean/.venv/Scripts/python.exe apply_migration.py
```

**Note:** Script `apply_migration.py` à créer si besoin (utilise psycopg2 ou requests)

---

## ✅ Tests Après Application

### Test 1: Vérifier le type de updated_at

```sql
SELECT column_name, data_type, udt_name 
FROM information_schema.columns 
WHERE table_name = 'envois' AND column_name = 'updated_at';
```

**Résultat attendu:**
```
column_name  | data_type       | udt_name
updated_at   | double precision| float8
```

---

### Test 2: Tester UPDATE simple

```sql
-- Créer un test
INSERT INTO public.envois (type, expediteur, destinataire, date_envoi, statut, qte_prevue)
VALUES ('Test', 'A', 'B', CURRENT_DATE, 'En transit', 50)
RETURNING id;

-- Noter l'ID retourné, puis tester UPDATE
UPDATE public.envois 
SET qte_recue = 45, receptionnaire = 'Test User'
WHERE id = '<ID_DU_TEST>';

-- Vérifier
SELECT id, qte_prevue, qte_recue, ecart, statut, updated_at 
FROM public.envois 
WHERE id = '<ID_DU_TEST>';
```

**Résultat attendu:**
- `ecart = -5` (calculé automatiquement)
- `statut = 'Action requise'` (mis à jour par trigger)
- `updated_at` = nombre décimal (timestamp Unix)
- ❌ **PAS D'ERREUR 22P02**

---

### Test 3: Depuis Python

```powershell
# Exécuter le test sync
C:/Users/manex/OneDrive/Bureau/SUIVI/SUIVI_clean/.venv/Scripts/python.exe test_sync_quick.py
```

**Résultat attendu:**
```
✅ Création OK - ID: [uuid]
✅ Réception OK - Écart: -10.0, Statut: Action requise
```

---

## 📊 Ce Qui a Été Corrigé

### 1. Trigger `updated_at`
**Avant:**
```sql
-- Trigger générait timestamptz → erreur sur colonne double precision
NEW.updated_at = NOW();  -- ❌ Type incompatible
```

**Après:**
```sql
-- Trigger génère Unix timestamp (float)
NEW.updated_at = EXTRACT(EPOCH FROM NOW());  -- ✅ Compatible
```

### 2. Types de Colonnes Optimisés

| Colonne         | Avant              | Après              |
|-----------------|--------------------|--------------------|
| updated_at      | ❓ Mixed           | double precision   |
| qte_prevue      | ❓ Variant         | double precision   |
| qte_recue       | ❓ Variant         | double precision   |
| ecart           | ❓ Variant         | double precision   |
| delai_calcule   | ❓ Variant         | integer            |
| date_envoi      | ❓ timestamp?      | date               |
| date_reception  | ❓ timestamp?      | date               |

### 3. Triggers Ajoutés

- ✅ `set_updated_at_trigger` - Met à jour updated_at automatiquement
- ✅ `calculate_ecart_trigger` - Calcule écart et statut automatiquement

### 4. Index Créés

- `idx_envois_statut_date` - Recherche par statut + date
- `idx_envois_date_reception` - Recherche réceptions
- `idx_envois_device_id` - Sync multi-device
- `idx_envois_not_archived` - Exclure archives
- `idx_envois_sync` - Optimisation sync (updated_at DESC)

### 5. RLS Activé

- Policy lecture publique (pour anon key)
- Policy écriture publique (à restreindre en prod)

---

## 🔒 Sécurité Production (À FAIRE PLUS TARD)

Remplacer les policies publiques par:

```sql
-- Policy basée sur device_id
CREATE POLICY "User can only access their device data" 
ON public.envois FOR ALL 
TO authenticated 
USING (device_id = auth.uid() OR device_id IS NULL)
WITH CHECK (device_id = auth.uid() OR device_id IS NULL);
```

---

## ⚠️ Rollback (Si Problème)

```sql
-- Désactiver les nouveaux triggers
ALTER TABLE public.envois DISABLE TRIGGER set_updated_at_trigger;
ALTER TABLE public.envois DISABLE TRIGGER calculate_ecart_trigger;

-- Revenir au type timestamptz si nécessaire
ALTER TABLE public.envois 
ALTER COLUMN updated_at TYPE timestamptz 
USING to_timestamp(updated_at);
```

---

## 📝 Checklist

- [ ] Appliquer migration SQL via Dashboard
- [ ] Vérifier type `updated_at` = double precision
- [ ] Tester UPDATE SQL direct
- [ ] Tester `test_sync_quick.py` depuis Python
- [ ] Vérifier pas d'erreur 22P02
- [ ] Mettre à jour TODO list (marquer sync_supabase.py ✅)
- [ ] Continuer avec intégration main.app.py

---

**Durée estimée:** 5 minutes  
**Priorité:** 🔴 CRITIQUE - Débloque tout le reste
