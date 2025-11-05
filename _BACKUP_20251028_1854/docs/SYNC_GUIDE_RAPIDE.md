# Guide rapide: Synchronisation Supabase avec colonne 'reference'

## 🎯 Objectif

Assurer que la colonne `reference` (présente en local SQLite) soit correctement synchronisée avec Supabase.

---

## 📋 Pré-requis

- Accès au dashboard Supabase (projet ROMA SUIVI)
- Accès SQL Editor dans Supabase
- VS Code avec l'environnement Python configuré (.venv activé)

---

## 🚀 Procédure étape par étape

### 1️⃣ Diagnostic initial

**Action:** Lancer la tche de diagnostic

```bash
VS Code → Terminal → Run Task → "Sync: diagnostiquer (schéma + différences)"
```

**Résultat attendu:**
```json
{
  "status": "OK",
  "schema_ok": false,  // ← Avant migration
  "supa_reference_error": "column 'reference' not found",
  "count_local": 150,
  "count_supabase": 120,
  "local_missing_in_supabase_sample": ["ENV-2025-001", "ENV-2025-002", ...]
}
```

---

### 2️⃣ Migration SQL Supabase

**Action:** Ajouter la colonne `reference` à la table `envois`

1. Ouvrir [Supabase Dashboard](https://supabase.com/dashboard/project/_)
2. Aller dans **SQL Editor**
3. Créer une nouvelle requête
4. Copier le contenu du fichier: `scripts/sql/20251022_add_reference_to_envois.sql`
5. Exécuter la requête (bouton Run ou F5)

**Contenu de la migration:**
```sql
ALTER TABLE public.envois ADD COLUMN IF NOT EXISTS reference text;
CREATE INDEX IF NOT EXISTS envois_reference_idx ON public.envois (reference);
COMMENT ON COLUMN public.envois.reference IS 'Référence d''expédition (app locale).';
```

**Résultat attendu:**
```
Success. No rows returned
```

---

### 3️⃣ Vérification de la migration

**Action:** Relancer le diagnostic

```bash
VS Code → Terminal → Run Task → "Sync: diagnostiquer (schéma + différences)"
```

**Résultat attendu:**
```json
{
  "status": "OK",
  "schema_ok": true,  // ← Maintenant true !
  "count_local": 150,
  "count_supabase": 120,
  "local_missing_in_supabase_sample": ["ENV-2025-001", "ENV-2025-002", ...]
}
```

---

### 4️⃣ Push des données manquantes

**Action:** Pousser les enregistrements locaux non synchronisés

```bash
VS Code → Terminal → Run Task → "Sync: pousser unsynced -> Supabase"
```

**Résultat attendu:**
```json
{
  "status": "OK",
  "pushed": 30,
  "errors": []
}
```

**Note:** Si `pushed: 0`, c'est normal si tous les enregistrements sont déjà synchronisés (colonne `synced=1`).

---

### 5️⃣ Vérification dans Supabase

**Action:** Vérifier que les données sont bien présentes

1. Ouvrir [Supabase Dashboard](https://supabase.com/dashboard/project/_)
2. Aller dans **Table Editor**
3. Sélectionner la table **envois**
4. Vérifier que la colonne `reference` existe et contient des valeurs

**Exemple de ligne:**
| id | reference | type | statut | expediteur | ... |
|----|-----------|------|--------|------------|-----|
| ENV-001 | REF-2025-10-22-001 | Colis | En cours | Paris | ... |

---

### 6️⃣ Modifier la couche sync (optionnel si auto-sync actif)

**Fichier:** `src/sync/sync_service.py`

**Modification ligne ~70:**

```python
# AVANT
c.execute(
    """INSERT OR REPLACE INTO envois (id, ref, client, statut, updated_at)
             VALUES (?, ?, ?, ?, COALESCE(?, strftime('%s','now')))""",
    (it.get("id"), it.get("ref"), it.get("client"), 
     it.get("statut"), it.get("updated_at")),
)

# APRÈS (ajouter 'reference')
c.execute(
    """INSERT OR REPLACE INTO envois (id, ref, reference, client, statut, updated_at)
             VALUES (?, ?, ?, ?, ?, COALESCE(?, strftime('%s','now')))""",
    (it.get("id"), it.get("ref"), it.get("reference"),  # ← AJOUT
     it.get("client"), it.get("statut"), it.get("updated_at")),
)
```

**⚠️ Backup avant modification:**
```powershell
Copy-Item src/sync/sync_service.py src/sync/sync_service.py.bak-$(Get-Date -Format 'yyyyMMdd-HHmmss')
```

---

## 🧪 Test de bout en bout

### Test 1: Création locale → Push Supabase

1. **Dans l'app:** Créer un nouvel envoi avec une référence (ex: `REF-TEST-001`)
2. **Attendre ou forcer:** Lancer la tche "Sync: pousser unsynced"
3. **Vérifier Supabase:** La référence apparaît dans la table

### Test 2: Modification Supabase → Pull local

1. **Dans Supabase:** Modifier la référence d'un envoi existant
2. **Dans l'app:** Redémarrer ou attendre le cycle de sync automatique
3. **Vérifier local:** La modification est bien visible dans l'app

---

## 📊 Indicateurs de santé

### Voyant de connexion (barre de statut)

- 🟢 **Vert:** Connexion Supabase OK, latence < 2s
- 🟠 **Orange:** Connexion dégradée (timeout, rate limit)
- 🔴 **Rouge:** Connexion impossible (offline, erreur auth)

**Rafraîchissement:** Toutes les 20 secondes

---

## 🛠️ Commandes utiles

### Diagnostic complet
```bash
.venv/Scripts/python.exe scripts/sync_diagnose.py | jq
```

### Push manuel
```bash
.venv/Scripts/python.exe scripts/sync_push_unsynced.py | jq
```

### Compter les enregistrements locaux non synchronisés
```bash
sqlite3 roma.db "SELECT COUNT(*) FROM envois WHERE IFNULL(synced,0)=0"
```

### Vérifier la colonne reference en local
```bash
sqlite3 roma.db "SELECT id, reference FROM envois LIMIT 5"
```

---

## ⚠️ Dépannage

### Erreur: "column 'reference' not found"

**Solution:** Exécuter la migration SQL (étape 2)

### Erreur: "SupabaseClient object has no attribute 'client'"

**Solution:** Le client utilise le mode `requests` fallback. C'est normal, les scripts sont compatibles.

### Push retourne "pushed": 0 mais des différences existent

**Causes possibles:**
1. Les enregistrements ont `synced=1` (déjà synchronisés)
2. La colonne `synced` n'existe pas dans la table locale

**Solution:**
```sql
-- Vérifier la structure de la table
sqlite3 roma.db ".schema envois"

-- Forcer le push en réinitialisant synced
sqlite3 roma.db "UPDATE envois SET synced=0 WHERE id IN ('ENV-001', 'ENV-002')"
```

### Voyant reste rouge malgré la connexion internet

**Vérifications:**
1. Fichier `.env` contient `SUPABASE_URL` et `SUPABASE_ANON_KEY`
2. Les credentials sont valides
3. Le projet Supabase n'est pas en pause

---

## 📚 Documentation complète

Voir: `docs/SYNC_REFERENCE_MODIFICATIONS.md` pour les détails techniques complets.

---

## 🆘 Support

En cas de problème, lancer le diagnostic et partager le résultat JSON:

```bash
.venv/Scripts/python.exe scripts/sync_diagnose.py
```

Exemple de résultat à partager:
```json
{
  "status": "OK",
  "schema_ok": true,
  "count_local": 150,
  "count_supabase": 120,
  "local_missing_in_supabase_sample": ["ENV-001", "ENV-002"],
  "supa_reference_error": null
}
```
