# 🔄 Scripts de gestion Supabase - Documentation

## 📦 Scripts créés

### 1. `scripts/supabase_wipe.py` - Vider Supabase
**Fonction:** Supprime TOUTES les données de Supabase (tables envois et archives)

**⚠️ ATTENTION:** Action destructive irréversible !

**Utilisation:**
```bash
# Via tche VS Code (recommandé)
Terminal → Run Task → "Supabase: Vider envois (RESET)"

# En ligne de commande
$env:CONFIRM_SUPABASE_WIPE="yes"; python scripts/supabase_wipe.py
```

**Protection:** Nécessite variable d'environnement `CONFIRM_SUPABASE_WIPE=yes`

**Résultat attendu:**
```json
{
  "status": "OK",
  "confirm": "yes",
  "deleted_envois": 35,
  "deleted_archives": 0
}
```

**Si erreur RLS (-1):**
- Les Row Level Security (RLS) policies bloquent la suppression
- Voir section "Troubleshooting RLS" ci-dessous

---

### 2. `scripts/sync_push_all.py` - Pousser tout le local
**Fonction:** Pousse TOUTES les données locales (table envois) vers Supabase

**Utilisation:**
```bash
# Via tche VS Code (recommandé)
Terminal → Run Task → "Sync: pousser TOUT local -> Supabase"

# En ligne de commande
python scripts/sync_push_all.py
```

**Résultat attendu:**
```json
{
  "status": "OK",
  "pushed": 16
}
```

**Comportement:**
- Lit toutes les lignes de la table locale `envois`
- Utilise `upsert` (pas de doublons)
- Inclut la colonne `reference`

---

### 3. `scripts/sync_push_archives.py` - Pousser les archives
**Fonction:** Pousse toutes les archives locales vers Supabase public.archives

**Prérequis:**
1. Table `public.archives` doit exister sur Supabase
2. Exécuter d'abord: `scripts/sql/create_archives_table.sql`

**Utilisation:**
```bash
# Étape 1: Créer la table (dans Supabase SQL Editor)
# Copier/coller le contenu de scripts/sql/create_archives_table.sql

# Étape 2: Pousser les archives
Terminal → Run Task → "Sync: pousser ARCHIVES locales -> Supabase"
```

**Résultat attendu:**
```json
{
  "status": "OK",
  "pushed": 3
}
```

---

## 🎯 Workflow complet: Reset & Sync

### Scénario: Remettre Supabase à zéro avec données locales

**État initial (d'après diagnostic):**
- Local: 16 enregistrements
- Supabase: 35 enregistrements
- 5 enregistrements locaux manquants dans Supabase

**Objectif:** Supabase = miroir exact du local

### Étapes:

#### 1. Backup (recommandé)
```bash
Terminal → Run Task → "Backup: snapshot complet"
```

#### 2. Vider Supabase
```bash
Terminal → Run Task → "Supabase: Vider envois (RESET)"
```
**Attendu:** `"deleted_envois": 35`

#### 3. Pousser le local
```bash
Terminal → Run Task → "Sync: pousser TOUT local -> Supabase"
```
**Attendu:** `"pushed": 16`

#### 4. Vérifier
```bash
Terminal → Run Task → "Sync: diagnostiquer (schéma + différences)"
```
**Attendu:**
```json
{
  "count_local": 16,
  "count_supabase": 16,
  "local_missing_in_supabase_sample": []
}
```

#### 5. (Optionnel) Pousser les archives
```bash
# D'abord créer la table dans Supabase SQL Editor
# Puis:
Terminal → Run Task → "Sync: pousser ARCHIVES locales -> Supabase"
```

---

## 🛠️ Troubleshooting

### Erreur: `"deleted_envois": -1`

**Cause:** Row Level Security (RLS) policies bloquent la suppression

**Solution temporaire:**

1. Ouvrir Supabase Dashboard → Authentication → Policies
2. Pour la table `envois`, ajouter une policy temporaire:

```sql
-- Policy temporaire pour permettre la suppression
CREATE POLICY "temp_allow_delete_all" ON public.envois
  FOR DELETE
  USING (true);
```

3. Relancer le wipe
4. **IMPORTANT:** Supprimer la policy après:

```sql
DROP POLICY "temp_allow_delete_all" ON public.envois;
```

**Alternative:** Utiliser le service account key (SUPABASE_SERVICE_KEY) au lieu de ANON_KEY

---

### Erreur: `"pushed": 0` mais des données existent

**Causes possibles:**
1. Table locale vide
2. Erreur de connexion SQLite

**Vérification:**
```bash
sqlite3 roma.db "SELECT COUNT(*) FROM envois"
```

---

### Erreur: Cannot initialize Supabase client

**Causes:**
1. Variables d'environnement manquantes:
   - `SUPABASE_URL`
   - `SUPABASE_ANON_KEY`

**Vérification:**
```powershell
$env:SUPABASE_URL
$env:SUPABASE_ANON_KEY
```

**Solution:** Créer/vérifier le fichier `.env`

---

### Erreur: Cannot read local archives

**Causes:**
1. Fichier `db/archives.db` n'existe pas
2. Table `archives` n'existe pas dans le fichier

**Vérification:**
```bash
ls db/archives.db
sqlite3 db/archives.db ".tables"
```

---

## 📊 Comparaison des scripts

| Script | Action | Destination | Idempotent | Destructif |
|--------|--------|-------------|------------|------------|
| `sync_diagnose.py` | Diagnostic | - | ✅ | ❌ |
| `sync_push_unsynced.py` | Push synced=0 | Supabase | ✅ | ❌ |
| `sync_push_all.py` | Push tout local | Supabase | ✅ | ❌ |
| `supabase_wipe.py` | Vider Supabase | Supabase | ✅ | ⚠️ OUI |
| `sync_push_archives.py` | Push archives | Supabase | ✅ | ❌ |

---

## 🔐 Sécurité RLS

### Policies recommandées pour production

**Table envois:**
```sql
-- Lecture: authentifié
CREATE POLICY "allow_read_authenticated" ON public.envois
  FOR SELECT
  USING (auth.role() = 'authenticated');

-- Écriture: authentifié
CREATE POLICY "allow_write_authenticated" ON public.envois
  FOR INSERT
  WITH CHECK (auth.role() = 'authenticated');

CREATE POLICY "allow_update_authenticated" ON public.envois
  FOR UPDATE
  USING (auth.role() = 'authenticated');

-- Suppression: admin seulement
CREATE POLICY "allow_delete_admin" ON public.envois
  FOR DELETE
  USING (auth.jwt() ->> 'role' = 'admin');
```

**Table archives:**
```sql
-- Lecture: authentifié
CREATE POLICY "allow_read_authenticated" ON public.archives
  FOR SELECT
  USING (auth.role() = 'authenticated');

-- Écriture: service only
CREATE POLICY "allow_write_service" ON public.archives
  FOR INSERT
  WITH CHECK (auth.role() = 'service_role');
```

---

## 📝 Notes importantes

### Idempotence
- Tous les scripts utilisent `upsert` (pas de doublons)
- Rejouer `wipe` + `push_all` remet un miroir propre
- Aucun effet de bord si exécuté plusieurs fois

### Performance
- `push_all`: peut être lent si beaucoup de données (1 requête par ligne)
- Optimisation future: batch upsert

### Colonne reference
- ✅ Incluse dans tous les scripts de push
- ✅ Détectée par le diagnostic (`schema_ok: true`)

### Offline-first
- Les scripts ne modifient PAS les données locales
- Push = lecture seule du local
- Wipe = suppression distante uniquement

---

## 🎯 Tches VS Code disponibles

1. **Sync: diagnostiquer (schéma + différences)**
2. **Sync: pousser unsynced → Supabase** (synced=0 seulement)
3. **Sync: pousser TOUT local → Supabase** ⭐ (nouveau)
4. **Supabase: Vider envois (RESET)** ⚠️ (nouveau)
5. **Sync: pousser ARCHIVES locales → Supabase** (nouveau)

---

**Dernière mise à jour:** 2025-10-22  
**Version:** 1.0
