# ✅ NORMALISATION DES DONNÉES - Documentation

**Date:** 24 octobre 2025  
**Objectif:** Éliminer les erreurs "datatype mismatch" et "quantite_receptionnee not found"

---

## 🎯 PROBLÈMES RÉSOLUS

### Avant
❌ **Erreur 1:** "no such column: quantite_receptionnee"
- Les logs REST réclamaient `quantite_receptionnee`
- Supabase utilise `qte_recue`

❌ **Erreur 2:** "datatype mismatch"
- Valeurs texte dans colonnes numériques SQLite
- Types incohérents entre UI → SQLite → Supabase

❌ **Erreur 3:** Virgules dans les nombres
- UI française: "12,5" au lieu de "12.5"
- Parsing échoué côté Supabase

### Après
✅ **Normalisation automatique** avant tout stockage/sync
✅ **Colonnes renommées** automatiquement
✅ **Types forcés** (int/float) avec gestion virgules
✅ **Valeurs NULL** pour champs vides

---

## 📦 FICHIERS CRÉÉS/MODIFIÉS

### 1. **src/normalize.py** (NOUVEAU)

**Fonctions:**
- `_to_int(v)`: Convertit en int, gère virgules, retourne None si vide
- `_to_float(v)`: Convertit en float, gère virgules, retourne None si vide
- `_to_text(v)`: Trim espaces, retourne None si vide
- `normalize_envoi(payload)`: Fonction principale

**Comportement:**
```python
# Renommage automatique
quantite_prevue → qte_prevue
quantite_receptionnee → qte_recue

# Coercition types
qte_prevue: str → int
qte_recue: str → int
poids: str → float (gère virgules)
cout: str → float (gère virgules)

# Calcul automatique
ecart = qte_recue - qte_prevue

# Nettoyage
"" → None
"   " → None
```

**Exemple:**
```python
from src.normalize import normalize_envoi

payload = {
    "quantite_prevue": "75",      # ancien nom, string
    "quantite_receptionnee": "70,5",  # virgule
    "reference": "  TEST  ",      # espaces
    "poids": "",                  # vide
}

result = normalize_envoi(payload)
# {
#     "qte_prevue": 75,          # int
#     "qte_recue": 70,           # int (70.5 arrondi)
#     "ecart": -5,               # calculé
#     "reference": "TEST",       # nettoyé
#     "poids": None,             # NULL
# }
```

---

### 2. **src/sync_supabase.py** (MODIFIÉ)

**Ligne 6:** Import normalisation
```python
from src.normalize import normalize_envoi
```

**Ligne 40:** Application dans `upsert_envoi()`
```python
def upsert_envoi(payload: dict):
    p = normalize_envoi(payload)  # ← Normaliser AVANT sync
    # ... rest
```

**Ligne 95:** Application dans `mark_received()`
```python
payload = normalize_envoi(payload)  # ← Normaliser AVANT enqueue
```

---

### 3. **src/sync/online_sync.py** (MODIFIÉ)

**Lignes 107-113:** Colonnes corrigées
```python
PUSH_COLS = """
id, reference, type, description, expediteur, destinataire, statut,
date_envoi, date_reception, poids, transporteur, mode, cout,
qte_prevue, qte_recue, ecart, receptionnaire, commentaire_reception
"""
```

**Changement:**
- `poids_kg` → `poids`
- `cout_transport` → `cout`
- `quantite_prevue` → `qte_prevue`
- `quantite_receptionnee` → `qte_recue`

---

### 4. **tools/migrate_sqlite_envois_schema.py** (NOUVEAU)

**Objectif:** Nettoyer les valeurs non-numériques dans SQLite

**Action:**
```sql
UPDATE envois 
SET qte_prevue = NULL 
WHERE qte_prevue IS NOT NULL 
  AND qte_prevue NOT NUMERIC
```

**Résultat:** 77 valeurs nettoyées
- qte_prevue: 6
- qte_recue: 9
- ecart: 16
- poids_kg: 23
- cout_transport: 23

---

## 🧪 TESTS VALIDÉS

### Test 1: Normalisation unitaire
```bash
python tests/test_normalize.py
```
**Résultat:**
```
✅ Renommage: quantite_* → qte_*
✅ Types: int/float avec virgules
✅ Calcul écart automatique
✅ Valeurs vides → None
```

### Test 2: Intégration complète
```bash
python tests/test_integration_normalize.py
```
**Résultat:**
```
✅ Normalisation avant enqueue
✅ Types préservés dans outbox
✅ Sync Supabase réussie
```

---

## 🔄 FLUX DE DONNÉES

```
┌─────────────────────────────────────────────────────────┐
│ UI (Formulaire)                                         │
│ • Champs texte: "75", "70,5"                            │
│ • Espaces, virgules, anciennes colonnes                 │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│ normalize_envoi(payload)                                │
│ • quantite_* → qte_*                                    │
│ • "75" → 75 (int)                                       │
│ • "70,5" → 70 (int)                                     │
│ • Calcul écart: -5                                      │
│ • Valeurs vides → None                                  │
└────────────────────┬────────────────────────────────────┘
                     │
         ┌───────────┴──────────┐
         │                      │
         ▼                      ▼
┌──────────────────┐   ┌──────────────────┐
│ SQLite           │   │ Supabase         │
│ (types propres)  │   │ (types stricts)  │
│ • qte_prevue: 75 │   │ • qte_prevue: 75 │
│ • qte_recue: 70  │   │ • qte_recue: 70  │
│ • ecart: -5      │   │ • ecart: -5      │
└──────────────────┘   └──────────────────┘
```

---

## 🎯 POINTS CLÉS

### 1. **Toujours normaliser AVANT stockage**
```python
# ❌ MAUVAIS
payload = {"quantite_prevue": "75"}
upsert_envoi(payload)  # Erreur types

# ✅ BON
payload = {"quantite_prevue": "75"}
payload = normalize_envoi(payload)
upsert_envoi(payload)  # OK
```

### 2. **Utiliser les nouveaux noms de colonnes**
```python
# ❌ Ancien
{"quantite_prevue": 75, "quantite_receptionnee": 70}

# ✅ Nouveau
{"qte_prevue": 75, "qte_recue": 70}
```

### 3. **NULL pour valeurs vides**
```python
# ❌ Chaînes vides causent des erreurs
{"reference": "", "poids": ""}

# ✅ None compatible Supabase NULL
{"reference": None, "poids": None}
```

---

## 📊 COMPATIBILITÉ

| Source | Format | Normalisation | Résultat |
|--------|--------|---------------|----------|
| UI Form | `"75"` (str) | `_to_int()` | `75` (int) |
| CSV Import | `"70,5"` (virgule) | `.replace(",", ".")` | `70` (int) |
| JSON Legacy | `quantite_prevue` | Renommage | `qte_prevue` |
| Vide/Espace | `""` ou `"   "` | `_to_text()` | `None` |

---

## 🚀 UTILISATION

### Dans l'application
La normalisation est **automatique** dans `sync_supabase.py`:
- Création d'envoi → `upsert_envoi()` normalise
- Réception → `mark_received()` normalise
- Outbox → Enqueue avec payload normalisé

### Manually
```python
from src.normalize import normalize_envoi

payload = {...}  # Données brutes UI
payload_clean = normalize_envoi(payload)
# Maintenant safe pour SQLite/Supabase
```

---

## ✅ RÉSULTAT FINAL

**Avant:**
```
❌ quantite_receptionnee not found
❌ datatype mismatch
❌ Virgules non gérées
```

**Après:**
```
✅ Colonnes normalisées (qte_*)
✅ Types forcés (int/float)
✅ Virgules converties
✅ NULL pour valeurs vides
✅ Sync Supabase sans erreur
```

**🎉 Plus de "datatype mismatch" ni "column not found"!**
