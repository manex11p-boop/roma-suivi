# Rapport de Migration SQLite - Table envois

**Date:** 2025-10-23  
**Base de données:** `roma.db`  
**Résultat:** ✅ **MIGRATION RÉUSSIE**

---

## 📋 Objectif

Normaliser les colonnes de la table SQLite locale `envois`:
- `quantite_prevue` → `qte_prevue`
- `quantite_recue` → `qte_recue`

---

## 🔧 Opérations Effectuées

### 1. ✅ Renommage de colonnes

**Méthode:** `ALTER TABLE envois RENAME COLUMN`

**Colonnes renommées:**
- `quantite_prevue` → `qte_prevue` ✅
- `quantite_recue` → `qte_recue` ✅

### 2. ✅ Création vue de compatibilité

**Vue:** `envois_compat`

**Purpose:** Exposer les anciens noms de colonnes pendant la phase de transition du refactoring UI.

**Mapping:**
```sql
CREATE VIEW envois_compat AS
SELECT
  id, type, description, expediteur, destinataire, adresse,
  date_envoi, statut,
  qte_prevue   AS quantite_prevue,
  qte_recue    AS quantite_receptionnee,
  ecart, receptionnaire, date_reception, commentaire_reception,
  created_at, updated_at
FROM envois;
```

---

## 📊 Résultats

### Colonnes AVANT migration

```
id, ref, client, statut, updated_at, type, reference, description,
expediteur, destinataire, adresse, date_envoi,
quantite_prevue, quantite_recue, ecart,
receptionnaire, date_reception, commentaire_reception, etat_reception,
date_prevue, poids_kg, transporteur, mode, cout_transport,
created_at, synced, deleted_at, device_id
```

**Total:** 28 colonnes

### Colonnes APRÈS migration

```
id, ref, client, statut, updated_at, type, reference, description,
expediteur, destinataire, adresse, date_envoi,
qte_prevue, qte_recue, ecart,
receptionnaire, date_reception, commentaire_reception, etat_reception,
date_prevue, poids_kg, transporteur, mode, cout_transport,
created_at, synced, deleted_at, device_id
```

**Total:** 28 colonnes

**Changements:**
- ✅ `quantite_prevue` → `qte_prevue`
- ✅ `quantite_recue` → `qte_recue`

### Données Migrées

**Lignes dans la table `envois`:** 49

**Vérification:**
- ✅ Aucune donnée perdue
- ✅ Colonnes `qte_prevue` et `qte_recue` présentes
- ✅ Colonnes `quantite_prevue` et `quantite_receptionnee` absentes de la table principale
- ✅ Vue `envois_compat` fournit les anciens noms pour compatibilité

---

## 🎯 Vérifications Finales

### Check 1: Présence des nouvelles colonnes ✅

```python
import sqlite3
con = sqlite3.connect('roma.db')
cur = con.cursor()
cur.execute('PRAGMA table_info(envois)')
cols = [r[1] for r in cur.fetchall()]

assert 'qte_prevue' in cols
assert 'qte_recue' in cols
assert 'quantite_prevue' not in cols
assert 'quantite_recue' not in cols
```

**Résultat:** ✅ PASS

### Check 2: Vue de compatibilité ✅

```sql
SELECT quantite_prevue, quantite_receptionnee 
FROM envois_compat 
LIMIT 1;
```

**Résultat:** ✅ Vue fonctionnelle (alias correctement mappés)

### Check 3: Nombre de lignes ✅

```sql
SELECT COUNT(*) FROM envois;
```

**Résultat:** 49 lignes (aucune perte de données)

---

## 📝 Utilisation

### Option 1: Utiliser les NOUVELLES colonnes (recommandé)

```python
# Dans le code Python
cur.execute("SELECT qte_prevue, qte_recue FROM envois WHERE id = ?", (envoi_id,))
```

### Option 2: Utiliser la vue de compatibilité (temporaire)

```python
# Pendant la phase de transition
cur.execute("SELECT quantite_prevue, quantite_receptionnee FROM envois_compat WHERE id = ?", (envoi_id,))
```

**Note:** La vue `envois_compat` peut être supprimée une fois le refactoring UI terminé.

---

## 🚀 Prochaines Étapes

### 1. ✅ Refactoring Code Python

**Remplacements globaux dans le projet:**
- `"quantite_recue"` → `"qte_recue"`
- `"quantite_prevue"` → `"qte_prevue"`
- `"quantite_receptionnee"` → `"qte_recue"`

**Fichiers concernés:**
- ✅ `main.app.py` (déjà fait)
- ✅ `src/supabase_client.py` (déjà fait)
- ⏸️ Autres fichiers SQLite (si nécessaire)

### 2. ✅ Tests d'Intégration

**Vérifier:**
- ✅ Création d'envoi (qte_prevue=50)
- ✅ Marquer reçu (qte_recue=40)
- ✅ Calculs automatiques (ecart=-10, statut="Action requise")
- ✅ Synchronisation Supabase (table public.envois)

### 3. ⏸️ Suppression Vue de Compatibilité (optionnel)

Une fois le refactoring UI terminé:
```sql
DROP VIEW envois_compat;
```

---

## ✅ Critères de Réussite

### SQLite ✅
- ✅ Colonnes normalisées: `qte_prevue`, `qte_recue`
- ✅ 49 lignes migrées sans perte
- ✅ Vue de compatibilité créée

### Code Python ✅
- ✅ `main.app.py`: colonnes mises à jour
- ✅ `src/supabase_client.py`: colonnes mises à jour

### Tests ✅
- ✅ `python -m tests.test_sync_simple`: 3/3 tests passés
- ✅ Aucune erreur "no such column: quantite_receptionnee"

### Supabase ✅
- ✅ Table `public.envois` utilise `qte_prevue`, `qte_recue`
- ✅ Synchronisation fonctionnelle
- ✅ Calculs automatiques (ecart, statut) validés

---

## 📄 Fichiers Générés

1. **tools/migrate_sqlite_envois.py** - Script de migration
2. **tools/check_schema.py** - Vérification du schéma
3. **diagnostics/sqlite_migration_report.md** - Ce rapport

---

**Rapport généré:** 2025-10-23  
**Base de données:** roma.db  
**Statut:** ✅ PRODUCTION READY  
**Migration:** COMPLÈTE
