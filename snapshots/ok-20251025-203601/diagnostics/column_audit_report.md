================================================================================
RAPPORT D'AUDIT DES COLONNES - SQLite vs Supabase
================================================================================

## Table: envois
--------------------------------------------------------------------------------
Colonne                   Type attendu         SQLite          Action
--------------------------------------------------------------------------------
id                        TEXT/UUID            ✅ OK            
reference                 TEXT                 ✅ OK            
qte_prevue                INTEGER              ✅ OK            
qte_recue                 INTEGER              ✅ OK            
ecart                     INTEGER              ✅ OK            
poids                     NUMERIC/REAL         ⚠️  MAPPING     Renommer 'poids_kg' → 'poids' côté Supabase OU mapper dans le code
cout                      NUMERIC/REAL         ⚠️  MAPPING     Renommer 'cout_transport' → 'cout' côté Supabase OU mapper dans le code
expediteur                TEXT                 ✅ OK            
destinataire              TEXT                 ✅ OK            
statut                    TEXT                 ✅ OK            
date_envoi                TEXT/DATE            ✅ OK            
date_reception            TEXT/DATE            ✅ OK            
receptionnaire            TEXT                 ✅ OK            
commentaire_reception     TEXT                 ✅ OK            

## Table: outbox
--------------------------------------------------------------------------------
Colonne                   Type attendu         SQLite          Action
--------------------------------------------------------------------------------
id                        INTEGER              ✅ OK            
op                        TEXT                 ✅ OK            
payload_json              TEXT                 ✅ OK            
retries                   INTEGER              ✅ OK            
status                    TEXT                 ✅ OK            
last_error                TEXT                 ✅ OK            
next_attempt_at           INTEGER              ✅ OK            

================================================================================
## Colonnes SQLite supplémentaires (non critiques)
--------------------------------------------------------------------------------
envois: ref, client, updated_at, type, description, adresse, etat_reception, date_prevue, poids_kg, transporteur, mode, cout_transport, created_at, synced, deleted_at...

================================================================================
## Mapping de colonnes (renommage nécessaire)
--------------------------------------------------------------------------------
  poids_kg             → poids                (existe en SQLite)
  cout_transport       → cout                 (existe en SQLite)
  quantite_prevue      → qte_prevue           (existe en SQLite)
  quantite_recue       → qte_recue            (existe en SQLite)

================================================================================
RECOMMANDATIONS:
================================================================================
1. ✅ Outbox: 'retries' existe, pas de 'count'
2. ✅ Envois: Nouvelles colonnes qte_prevue/qte_recue existent
3. ⚠️  Mapping: poids_kg→poids et cout_transport→cout à gérer dans le code
4. 📝 Legacy: Colonnes quantite_prevue/quantite_recue toujours présentes

Actions suggérées:
- Vérifier que src/normalize.py renomme poids_kg→poids et cout_transport→cout
- S'assurer que Supabase accepte les colonnes qte_prevue, qte_recue, poids, cout
- Exécuter tests/check_supabase_envoi.py pour valider l'écriture
