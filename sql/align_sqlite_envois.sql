-- Affiche le schéma actuel
PRAGMA table_info(envois);

-- Renommages (idempotent : try/catch Python côté script si inexistant)
-- SQLite >= 3.25 supporte RENAME COLUMN
ALTER TABLE envois RENAME COLUMN quantite_prevue TO qte_prevue;
ALTER TABLE envois RENAME COLUMN quantite_receptionnee TO qte_recue;
ALTER TABLE envois RENAME COLUMN type_envoi TO type;
ALTER TABLE envois RENAME COLUMN mode TO mode_transport;
ALTER TABLE envois RENAME COLUMN cout_transport_usd TO cout_transport;

-- Ajouts si manquants
ALTER TABLE envois ADD COLUMN IF NOT EXISTS reference TEXT;
ALTER TABLE envois ADD COLUMN IF NOT EXISTS created_at TEXT;
ALTER TABLE envois ADD COLUMN IF NOT EXISTS updated_at TEXT;