# 🔧 DIAGNOSTIC SUPABASE - Problème identifié

## ❌ Problème principal trouvé

**Les credentials Supabase ne sont PAS configurés dans votre environnement.**

Lors du test de diagnostic, nous avons trouvé:
```
SUPABASE_URL: ❌ MANQUANT
SUPABASE_ANON_KEY: ❌ MANQUANT
```

**C'est pour cela que rien ne s'écrit dans Supabase!**

L'application ne peut pas se connecter à Supabase sans ces identifiants.

---

## ✅ Solution: Configurer les credentials

### Option 1: Assistant interactif (RECOMMANDÉ)

Lancez simplement ce script qui vous guidera:

```powershell
python scripts/configure_supabase.py
```

Le script vous demandera:
1. Votre `SUPABASE_URL` (https://xxxxxxxxxxxxx.supabase.co)
2. Votre `SUPABASE_ANON_KEY` (eyJhbGci...)

Et créera automatiquement le fichier `.env` avec les bonnes valeurs.

### Option 2: Configuration manuelle

1. **Récupérer vos credentials Supabase:**
   - Allez sur https://supabase.com/dashboard
   - Ouvrez votre projet
   - Allez dans **Settings → API**
   - Copiez:
     - **Project URL** → ce sera votre `SUPABASE_URL`
     - **anon public** (dans Project API keys) → ce sera votre `SUPABASE_ANON_KEY`

2. **Créer le fichier `.env`:**
   À la racine du projet (`c:\Users\manex\OneDrive\Bureau\SUIVI\SUIVI_clean`), créez un fichier nommé `.env` avec:

```bash
# Credentials Supabase
SUPABASE_URL=https://votre-projet.supabase.co
SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...

# Mode datastore
ROMA_DATASTORE=supabase

# Autres paramètres
ENV=dev
APP_DEBUG=0
```

⚠️ **Important**: Remplacez les valeurs par VOS propres credentials!

---

## 🧪 Vérification après configuration

Une fois les credentials configurés, testez:

### Étape 1: Test de connexion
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

### Étape 2: Test de synchronisation
```powershell
python scripts/test_supabase_simple.py
```

**Résultat attendu:**
```
✅ TEST TERMINÉ AVEC SUCCÈS
  ✓ Upsert OK
  ✓ Update OK
  ✓ Trigger sync OK
```

---

## 🔍 Autres problèmes possibles (après configuration)

### Si le test de connexion échoue

#### Erreur: "Table 'envois' not found"
→ Exécutez la migration SQL dans Supabase:
```sql
-- Dans Supabase SQL Editor:
ALTER TABLE public.envois
  ADD COLUMN IF NOT EXISTS reference text,
  ADD COLUMN IF NOT EXISTS qte_prevue numeric,
  ADD COLUMN IF NOT EXISTS qte_receptionnee numeric;
```

#### Erreur: "Permission denied"
→ Politiques RLS trop restrictives. Temporairement pour tester:
```sql
-- Dans Supabase SQL Editor:
DROP POLICY IF EXISTS envois_select_all ON public.envois;
DROP POLICY IF EXISTS envois_insert_all ON public.envois;
DROP POLICY IF EXISTS envois_update_all ON public.envois;

CREATE POLICY envois_select_all ON public.envois FOR SELECT TO anon USING (true);
CREATE POLICY envois_insert_all ON public.envois FOR INSERT TO anon WITH CHECK (true);
CREATE POLICY envois_update_all ON public.envois FOR UPDATE TO anon USING (true) WITH CHECK (true);
```

### Si les données ne se synchronisent toujours pas

Vérifiez que `main.app.py` utilise bien le bon module:

1. **Ouvrez `main.app.py`**
2. **Cherchez ligne 29** (ou similaire):
   ```python
   from src.sync.sync_supabase import save_envoi_to_supabase, mark_envoi_received
   ```

3. **Remplacez par**:
   ```python
   from src.sync.supabase_service import upsert_envoi, mark_envoi_recu
   ```

4. **Cherchez dans le code les appels à** `save_envoi_to_supabase()` et `mark_envoi_received()`
5. **Remplacez-les par** `upsert_envoi()` et `mark_envoi_recu()`

---

## 📋 Checklist complète

- [ ] **Credentials configurés** (`.env` créé avec URL + KEY)
- [ ] **Test connexion réussi** (`python scripts/diag_supabase.py`)
- [ ] **Migration SQL exécutée** (colonnes + trigger dans Supabase)
- [ ] **Test sync réussi** (`python scripts/test_supabase_simple.py`)
- [ ] **Code intégré** (main.app.py utilise `supabase_service`)
- [ ] **Test manuel** (créer envoi dans app → vérifier dans Supabase)

---

## 🆘 Besoin d'aide?

Si après avoir suivi ces étapes ça ne fonctionne toujours pas:

1. **Lancez le diagnostic complet:**
   ```powershell
   python scripts/diag_supabase.py > diagnostic_output.txt 2>&1
   ```

2. **Partagez le contenu de `diagnostic_output.txt`**

3. **Vérifiez aussi:**
   - Que votre projet Supabase est actif (pas en pause)
   - Que vous avez une connexion internet
   - Que la table `envois` existe dans Supabase
   - Que les politiques RLS ne bloquent pas les écritures

---

## 📚 Fichiers de référence

- **Configuration**: `.env` (à créer)
- **Assistant**: `scripts/configure_supabase.py`
- **Diagnostic**: `scripts/diag_supabase.py`
- **Test sync**: `scripts/test_supabase_simple.py`
- **Service**: `src/sync/supabase_service.py`
- **Migration SQL**: `supabase/migrations/004_align_columns_safe.sql`
- **Documentation**: `docs/SUPABASE_SIMPLE_GUIDE.md`

---

## ⚡ Résumé en 3 commandes

```powershell
# 1. Configurer les credentials
python scripts/configure_supabase.py

# 2. Tester la connexion
python scripts/diag_supabase.py

# 3. Tester la synchronisation
python scripts/test_supabase_simple.py
```

Si les 3 commandes se terminent avec ✅, votre synchronisation Supabase est prête!
