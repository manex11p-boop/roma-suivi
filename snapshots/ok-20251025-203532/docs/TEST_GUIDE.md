# Guide de Test - Supabase Sync Fix

## ✅ Vérifications Préalables

### 1. Vérifier que les fichiers sont en place
```powershell
# Vérifier fichiers créés
Get-Item src\sync\sync_supabase.py
Get-Item scripts\test_supabase_sync.py
Get-Item supabase\migrations\003_fix_envois_columns.sql
Get-Item docs\SUPABASE_SYNC_FIX.md
```

### 2. Vérifier les imports
```powershell
python -c "from src.sync.sync_supabase import save_envoi_to_supabase, mark_envoi_received; print('✓ Imports OK')"
```

## 🔧 Migration Supabase

### Étape 1: Backup (IMPORTANT!)
Dans Supabase Dashboard:
1. Aller dans **Database** → **Backups**
2. Créer un backup manuel avant la migration

### Étape 2: Exécuter la migration
1. Ouvrir **Supabase SQL Editor**
2. Copier le contenu de `supabase/migrations/003_fix_envois_columns.sql`
3. Coller et **Run**
4. Vérifier les résultats:
   - Colonnes renommées si nécessaire
   - Nouvelles colonnes ajoutées
   - Valeurs recalculées pour données existantes

### Étape 3: Vérifier structure
```sql
-- Dans Supabase SQL Editor
SELECT column_name, data_type 
FROM information_schema.columns 
WHERE table_name = 'envois' AND table_schema = 'public'
ORDER BY ordinal_position;
```

**Colonnes attendues:**
- ✅ `uuid` (text)
- ✅ `qte_prev` (numeric)
- ✅ `qte_recue` (numeric)
- ✅ `ecart` (numeric)
- ✅ `delai_calcule` (int4)
- ✅ `receptionnaire` (text)
- ✅ `commentaire_reception` (text)
- ✅ `date_prevue` (date)
- ✅ `etat_reception` (text)
- ✅ `poids` (numeric)

## 🧪 Tests

### Test 1: Script d'intégration
```powershell
# Activer venv
.\.venv\Scripts\Activate.ps1

# Lancer test
python scripts\test_supabase_sync.py
```

**Output attendu:**
```
🧪 Test d'intégration Supabase Sync
============================================================
📋 UUID test: abc-123-...
📅 Date envoi: 2025-10-22
📅 Date réception: 2025-10-24

============================================================
ÉTAPE 1: Création d'envoi
============================================================
📦 Données envoi:
   uuid: abc-123-...
   qte_prev: 100
   poids: 25.5
   ...
✅ Envoi créé avec succès

============================================================
ÉTAPE 2: Vérification dans Supabase
============================================================
✅ Envoi trouvé dans Supabase:
   uuid: abc-123-...
   qte_prev: 100
   poids: 25.5
   ...

============================================================
ÉTAPE 3: Marquage réception
============================================================
📦 Données réception:
   qte_recue: 98
   date_reception: 2025-10-24
   etat_reception: Conforme
   ...
✅ Réception marquée avec succès

============================================================
ÉTAPE 4: Vérification des calculs
============================================================
📊 État final de l'envoi:
   ecart: 2
   delai_calcule: 53
   ...
🔍 Vérifications:
   ✅ ecart correct: 2 (attendu 2)
   ✅ delai_calcule cohérent: 53h
   ✅ qte_recue: 98
   ✅ date_reception: 2025-10-24
   ✅ etat_reception: Conforme
   ✅ receptionnaire: Jean TEST
   ✅ statut: Clôturé

============================================================
✨ TEST RÉUSSI - Tous les champs sont corrects!
============================================================

💡 Vérifiez dans Supabase Table Editor → public.envois
   Filtre: uuid = abc-123-...
```

### Test 2: Via l'application
```powershell
# Lancer l'app
python main.app.py
```

**Test manuel:**
1. Créer un nouvel envoi:
   - Référence: TEST-SYNC-001
   - Quantité prévue: 50
   - Date envoi: aujourd'hui

2. Marquer comme reçu:
   - Quantité reçue: 48
   - État: Conforme
   - Réceptionnaire: Votre nom

3. Vérifier dans Supabase Table Editor:
   - Ouvrir `public.envois`
   - Filtrer par référence: `TEST-SYNC-001`
   - Vérifier colonnes:
     - `qte_prev` = 50
     - `qte_recue` = 48
     - `ecart` = 2
     - `delai_calcule` > 0
     - `receptionnaire` = votre nom
     - `etat_reception` = Conforme

### Test 3: Sync bidirectionnel
```powershell
# Test du sync complet
python -c "from src.sync.online_sync import OnlineSync; s=OnlineSync(interval=0); print(s.run_once())"
```

**Output attendu:**
```
{'pushed': 1, 'pulled': 0}
```

## 🔍 Logs à surveiller

### Logs de succès
```
INFO:src.sync.sync_supabase:save_envoi_to_supabase: computed ecart=2
INFO:src.sync.sync_supabase:save_envoi_to_supabase: uuid=abc-123, payload_keys=[...]
INFO:src.sync.sync_supabase:save_envoi_to_supabase: SUCCESS uuid=abc-123
INFO:src.sync.sync_supabase:mark_envoi_received: found envoi uuid=abc-123
INFO:src.sync.sync_supabase:mark_envoi_received: computed ecart=2, delai_calcule=53
INFO:src.sync.sync_supabase:mark_envoi_received: SUCCESS uuid=abc-123
```

### Logs d'avertissement (normaux)
```
WARNING:src.sync.sync_supabase:normalize_number: empty string converted to None
DEBUG:src.sync.sync_supabase:save_envoi_to_supabase: column 'receptionnaire' not in source envoi
```

### Logs d'erreur (à corriger)
```
ERROR:src.sync.sync_supabase:save_envoi_to_supabase: FAILED uuid=abc-123, error=...
ERROR:src.sync.sync_supabase:PostgREST body={'code': '42P01', 'message': '...'}
```

## 📊 Vérifications Supabase

### Vérifier données test
```sql
-- Dans Supabase SQL Editor
SELECT 
    uuid,
    statut,
    qte_prev,
    qte_recue,
    ecart,
    delai_calcule,
    receptionnaire,
    etat_reception,
    date_envoi,
    date_reception
FROM public.envois
WHERE uuid LIKE '%test%' OR receptionnaire LIKE '%TEST%'
ORDER BY date_envoi DESC
LIMIT 10;
```

### Compter les syncs réussis
```sql
SELECT 
    COUNT(*) as total,
    COUNT(ecart) as avec_ecart,
    COUNT(delai_calcule) as avec_delai,
    COUNT(CASE WHEN ecart IS NOT NULL AND delai_calcule IS NOT NULL THEN 1 END) as complets
FROM public.envois
WHERE qte_recue IS NOT NULL;
```

## ⚠️ Troubleshooting

### Erreur: "column does not exist"
→ Exécuter migration SQL: `supabase/migrations/003_fix_envois_columns.sql`

### Erreur: "invalid input syntax for type timestamp"
→ Vérifier que `updated_at` et `deleted_at` sont `double precision`, pas `timestamp`

### ecart/delai_calcule restent NULL
→ Vérifier logs pour voir calculs effectués
→ Données source doivent être valides (qte_prev, qte_recue, dates)

### Test échoue avec "Envoi not found"
→ Vérifier connexion Supabase
→ Vérifier RLS policies si activées

## ✅ Checklist Finale

- [ ] Migration SQL exécutée dans Supabase
- [ ] Structure vérifiée (colonnes correctes)
- [ ] Test intégration réussi (`test_supabase_sync.py`)
- [ ] Test manuel via application OK
- [ ] Sync bidirectionnel fonctionne
- [ ] Données test vérifiées dans Supabase
- [ ] Pas d'erreurs dans les logs
- [ ] Backup Supabase effectué

## 📝 Prochaines Étapes

1. **RLS Policies** (si nécessaire):
   ```sql
   -- Exemple de policy pour envois
   CREATE POLICY "Enable read for authenticated users" 
   ON public.envois FOR SELECT 
   TO authenticated 
   USING (true);
   ```

2. **Monitoring**: Surveiller logs pendant quelques jours

3. **Nettoyage**: Supprimer données test après validation

4. **Documentation**: Mettre à jour README avec nouveaux champs
