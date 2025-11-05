# Documentation: Modifications de la couche de synchronisation pour inclure 'reference'

## Fichiers concernés

### 1. `src/sync/sync_service.py`

Ce fichier gère la synchronisation bidirectionnelle entre SQLite local et Supabase.

#### Modifications nécessaires:

##### A) Fonction `pull_changes()` - ligne ~70

**AVANT:**
```python
c.execute(
    """INSERT OR REPLACE INTO envois (id, ref, client, statut, updated_at)
             VALUES (?, ?, ?, ?, COALESCE(?, strftime('%s','now')))""",
    (
        it.get("id"),
        it.get("ref"),
        it.get("client"),
        it.get("statut"),
        it.get("updated_at"),
    ),
)
```

**APRÈS** (ajouter 'reference' dans la projection et l'insertion):
```python
# Dans l'appel Supabase, ligne ~65 environ:
data = supabase.table(SUPABASE_TABLE_ENVOIS).select("*").execute()  # OK si * inclut reference

# Dans l'insertion locale, ligne ~70 environ:
c.execute(
    """INSERT OR REPLACE INTO envois (id, ref, reference, client, statut, updated_at)
             VALUES (?, ?, ?, ?, ?, COALESCE(?, strftime('%s','now')))""",
    (
        it.get("id"),
        it.get("ref"),
        it.get("reference"),  # <- AJOUT
        it.get("client"),
        it.get("statut"),
        it.get("updated_at"),
    ),
)
```

**Note:** Si vous utilisez `select("*")`, la colonne `reference` sera automatiquement incluse 
après avoir exécuté la migration SQL. Sinon, spécifiez explicitement les colonnes:
```python
data = supabase.table(SUPABASE_TABLE_ENVOIS).select(
    "id, ref, reference, client, statut, updated_at, expediteur, destinataire, ..."
).execute()
```

##### B) Fonction `push_outbox()` - ligne ~30-50

La fonction utilise déjà `json.loads(r["payload"])` donc le payload inclut déjà toutes 
les colonnes de l'enregistrement. **Pas de modification nécessaire** tant que le formulaire 
de création/modification envoie bien `reference` dans le payload.

**Vérification:** S'assurer que lors de la création d'un enregistrement dans l'outbox, 
le champ `reference` est bien présent dans le JSON `payload`.

##### C) Fonction `archive_due_shipments()` - ligne ~110

Cette fonction est **déjà correcte** car elle sélectionne et insère explicitement le champ 
`reference` (ligne ~130 et ~140).

**Aucune modification nécessaire.**

---

### 2. Autres fichiers potentiels

#### `src/store/sqlite_store.py`

Si ce fichier contient des fonctions `create_envoi()`, `update_envoi()`, vérifier que:
- Le champ `reference` est bien extrait de l'objet/dict source
- Le champ `reference` est bien inséré dans la table locale `envois`
- Le champ `reference` est bien inclus dans le payload JSON de l'outbox

#### `main.app.py` ou formulaires de saisie

S'assurer que:
- Le widget de saisie pour "Référence" existe et est fonctionnel
- La valeur est bien récupérée lors de la soumission du formulaire
- La valeur est bien passée aux fonctions `create_envoi()` ou `update_envoi()`

---

## Plan d'action recommandé

### Étape 1: Appliquer la migration SQL
```sql
-- Dans Supabase SQL Editor
ALTER TABLE public.envois ADD COLUMN IF NOT EXISTS reference text;
CREATE INDEX IF NOT EXISTS envois_reference_idx ON public.envois (reference);
COMMENT ON COLUMN public.envois.reference IS 'Référence d''expédition (app locale).';
```

### Étape 2: Vérifier avec le diagnostic
```bash
# Dans VS Code: Terminal -> Run Task -> "Sync: diagnostiquer (schéma + différences)"
```
Attendu: `"schema_ok": true`

### Étape 3: Modifier `pull_changes()` dans `src/sync/sync_service.py`
- Ajouter `reference` dans l'INSERT local (voir section A ci-dessus)
- Backup avant modification: `src/sync/sync_service.py.bak-YYYYMMDD-HHMMSS`

### Étape 4: Pousser les enregistrements non synchronisés
```bash
# Dans VS Code: Terminal -> Run Task -> "Sync: pousser unsynced -> Supabase"
```
Attendu: `{"status":"OK","pushed":N}` avec N ≥ 0

### Étape 5: Vérifier dans Supabase Dashboard
- Table Browser -> envois
- Vérifier que la colonne `reference` existe et contient des données

### Étape 6: Test de bout en bout
1. Créer un nouvel envoi avec une référence dans l'app
2. Attendre la synchronisation automatique (ou forcer avec la tche push)
3. Vérifier côté Supabase que la référence apparaît
4. Modifier l'enregistrement côté Supabase
5. Forcer un pull (redémarrer l'app ou attendre le cycle)
6. Vérifier que la modification est bien récupérée localement

---

## Points d'attention

### 1. Migration idempotente
La migration SQL utilise `IF NOT EXISTS` donc peut être exécutée plusieurs fois sans erreur.

### 2. Synchronisation existante
La fonction `archive_due_shipments()` inclut déjà `reference` dans les archives. 
Aucune modification nécessaire.

### 3. Outbox
Le système d'outbox sérialise tout l'enregistrement en JSON. Tant que `reference` 
est présent dans l'enregistrement local, il sera automatiquement synchronisé.

### 4. Offline-first
L'app reste offline-first: les enregistrements locaux avec `synced=0` seront poussés 
vers Supabase lors de la prochaine connexion.

### 5. Colonnes manquantes
Si d'autres colonnes sont présentes localement mais absentes de Supabase (ou vice-versa), 
utiliser le même pattern:
- Créer une migration SQL pour Supabase
- Modifier `pull_changes()` pour inclure la colonne dans l'upsert local
- Vérifier que le payload d'outbox inclut bien la colonne

---

## Résumé des fichiers créés

1. **scripts/sync_diagnose.py** - Diagnostic de synchronisation
2. **scripts/sync_push_unsynced.py** - Push manuel des enregistrements non synchronisés
3. **scripts/sql/20251022_add_reference_to_envois.sql** - Migration SQL pour Supabase
4. **.vscode/tasks.json** - Tches ajoutées:
   - "Sync: diagnostiquer (schéma + différences)"
   - "Sync: pousser unsynced -> Supabase"

## Scripts de test disponibles

### Diagnostic complet
```bash
C:/Users/manex/OneDrive/Bureau/SUIVI/SUIVI_clean/.venv/Scripts/python.exe scripts/sync_diagnose.py
```

### Push manuel
```bash
C:/Users/manex/OneDrive/Bureau/SUIVI/SUIVI_clean/.venv/Scripts/python.exe scripts/sync_push_unsynced.py
```

---

**Note finale:** Après avoir appliqué la migration SQL et modifié `pull_changes()`, 
relancer le diagnostic pour vérifier que `schema_ok` passe à `true` et que les compteurs 
sont cohérents.
