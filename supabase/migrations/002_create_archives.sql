-- 002_create_archives.sql
-- Create archives table to store shipments archived after 3 days in status "Conforme"

-- Note: Types adapted for Postgres while keeping column names compatible with SQLite side.
-- Dates use timestamptz; if you prefer plain text, change to text.

CREATE TABLE IF NOT EXISTS archives (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  reference text,
  expediteur text,
  destinataire text,
  statut text,
  etat_reception text,
  date_envoi timestamptz,
  date_reception timestamptz,
  date_archivage timestamptz DEFAULT now(),
  poids numeric,
  transporteur text,
  mode text,
  cout_transport numeric,
  synced integer DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_archives_statut ON archives (statut);
CREATE INDEX IF NOT EXISTS idx_archives_date_archivage ON archives (date_archivage);
