-- Migration: 002_add_reference.sql
-- Ensure a visible 'reference' text column exists on both French and English table variants
-- Run this in your Supabase SQL editor or via psql connected to your DB.

BEGIN;
-- add to french-named table
ALTER TABLE IF EXISTS public.envois
  ADD COLUMN IF NOT EXISTS reference text;

-- add to english-named table
ALTER TABLE IF EXISTS public.shipments
  ADD COLUMN IF NOT EXISTS reference text;

COMMIT;

-- Notes:
-- - If your project uses a schema other than 'public', change the schema prefix accordingly.
-- - You can paste this into the Supabase Project > SQL editor and Run it.
-- - After applying, restart the app and create an envoi; the 'Référence' value will persist and be visible in the Suivi.
