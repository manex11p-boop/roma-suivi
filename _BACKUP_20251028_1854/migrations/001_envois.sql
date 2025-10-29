-- migrations/001_envois.sql

-- Assure l'existence de la table `envois` avec le schéma canonique.
-- Cette migration est idempotente et peut être exécutée plusieurs fois sans danger.

-- Crée la table `envois` si elle n'existe pas déjà.
-- La table est initialisée avec toutes les colonnes, y compris les alias pour la rétrocompatibilité.
CREATE TABLE IF NOT EXISTS envois (
    -- Colonnes canoniques (nouvelles)
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    shipment_type TEXT,         -- "palette", "colis", "vrac"
    status TEXT,                -- "en préparation", "expédié", "livré", "annulé"
    origin TEXT,
    destination TEXT,
    shipping_date TEXT,         -- ISO 8601: "YYYY-MM-DD"
    delivery_date TEXT,         -- ISO 8601: "YYYY-MM-DD"
    planned_quantity INTEGER,
    actual_quantity INTEGER,
    transporter TEXT,
    tracking_number TEXT,
    comments TEXT,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%d %H:%M:%S', 'now', 'localtime')),
    updated_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%d %H:%M:%S', 'now', 'localtime')),
    is_deleted INTEGER DEFAULT 0,
    last_synced_at TEXT,

    -- Colonnes d'alias (anciennes) pour la rétrocompatibilité
    type_envoi TEXT,
    statut TEXT,
    origine TEXT,
    date_expedition TEXT,
    date_livraison TEXT,
    quantite_prevue INTEGER,
    quantite_reelle INTEGER,
    transporteur TEXT,
    numero_suivi TEXT,
    commentaires TEXT
);

-- Supprime les anciens triggers pour éviter les doublons ou les conflits.
DROP TRIGGER IF EXISTS set_envois_updated_at;

-- Crée un trigger pour mettre à jour automatiquement `updated_at` lors d'une modification.
CREATE TRIGGER set_envois_updated_at
AFTER UPDATE ON envois
FOR EACH ROW
BEGIN
    UPDATE envois
    SET updated_at = strftime('%Y-%m-%d %H:%M:%S', 'now', 'localtime')
    WHERE id = OLD.id;
END;

