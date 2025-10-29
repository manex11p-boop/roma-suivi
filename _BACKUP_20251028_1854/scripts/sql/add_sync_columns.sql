-- ============================================================================
-- Migration SQL pour Supabase: Colonnes de synchronisation bidirectionnelle
-- ============================================================================
-- À exécuter dans SQL Editor de Supabase
-- Ajoute les colonnes nécessaires pour la sync locale <-> Supabase
-- ============================================================================

-- 1) Colonnes de tracking
-- -------------------------
-- reference: référence métier (si pas déjà présente)
-- device_id: UUID du device ayant modifié la ligne
-- updated_at: epoch seconds (double precision) pour compatibilité SQLite
-- deleted_at: epoch seconds (double precision) pour soft delete (NULL si actif)

ALTER TABLE public.envois
  ADD COLUMN IF NOT EXISTS reference text,
  ADD COLUMN IF NOT EXISTS device_id text,
  ADD COLUMN IF NOT EXISTS updated_at double precision DEFAULT EXTRACT(EPOCH FROM now()),
  ADD COLUMN IF NOT EXISTS deleted_at double precision;

-- 2) Index pour optimiser les requêtes de sync
-- ----------------------------------------------
CREATE INDEX IF NOT EXISTS envois_updated_at_idx ON public.envois (updated_at);
CREATE INDEX IF NOT EXISTS envois_device_id_idx ON public.envois (device_id);
CREATE INDEX IF NOT EXISTS envois_reference_idx ON public.envois (reference);
CREATE INDEX IF NOT EXISTS envois_deleted_at_idx ON public.envois (deleted_at);

-- 3) Vue simple pour inspection
-- -------------------------------
DROP VIEW IF EXISTS public.envois_vue;
CREATE VIEW public.envois_vue AS 
SELECT 
  id,
  reference,
  type,
  description,
  expediteur,
  destinataire,
  statut,
  etat_reception,
  date_envoi,
  date_reception,
  poids,
  transporteur,
  mode,
  cout,
  device_id,
  to_timestamp(updated_at) AS updated_at_ts,
  to_timestamp(deleted_at) AS deleted_at_ts,
  CASE WHEN deleted_at IS NULL THEN 'actif' ELSE 'supprimé' END AS état
FROM public.envois
ORDER BY updated_at DESC;

-- 4) Policies RLS (Row Level Security) - Version permissive pour dev
-- --------------------------------------------------------------------
-- ⚠️ IMPORTANT: Ajuster selon votre système d'authentification
-- Ces policies permettent toutes les opérations pour les utilisateurs authentifiés
-- En production, adapter selon vos besoins de sécurité

-- Active RLS si pas déjà fait
ALTER TABLE public.envois ENABLE ROW LEVEL SECURITY;

-- Politique SELECT (lecture)
DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM pg_policies 
    WHERE schemaname='public' AND tablename='envois' AND policyname='envois_sel'
  ) THEN
    CREATE POLICY envois_sel ON public.envois 
      FOR SELECT 
      TO authenticated 
      USING (true);
  END IF;
END $$;

-- Politique INSERT (création)
DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM pg_policies 
    WHERE schemaname='public' AND tablename='envois' AND policyname='envois_ins'
  ) THEN
    CREATE POLICY envois_ins ON public.envois 
      FOR INSERT 
      TO authenticated 
      WITH CHECK (true);
  END IF;
END $$;

-- Politique UPDATE (modification)
DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM pg_policies 
    WHERE schemaname='public' AND tablename='envois' AND policyname='envois_upd'
  ) THEN
    CREATE POLICY envois_upd ON public.envois 
      FOR UPDATE 
      TO authenticated 
      USING (true) 
      WITH CHECK (true);
  END IF;
END $$;

-- Politique DELETE (suppression physique - soft delete utilise UPDATE)
DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM pg_policies 
    WHERE schemaname='public' AND tablename='envois' AND policyname='envois_del'
  ) THEN
    CREATE POLICY envois_del ON public.envois 
      FOR DELETE 
      TO authenticated 
      USING (true);
  END IF;
END $$;

-- 5) Fonction trigger pour auto-update de updated_at (optionnel)
-- ----------------------------------------------------------------
-- Met à jour automatiquement updated_at lors d'un UPDATE
-- Utile si vous modifiez manuellement les données dans le SQL Editor

CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = EXTRACT(EPOCH FROM now());
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Créer le trigger si pas déjà existant
DROP TRIGGER IF EXISTS envois_updated_at_trigger ON public.envois;
CREATE TRIGGER envois_updated_at_trigger
  BEFORE UPDATE ON public.envois
  FOR EACH ROW
  EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- Vérification de la migration
-- ============================================================================
-- Exécuter ces requêtes après la migration pour vérifier:
--
-- 1) Vérifier les colonnes:
--    SELECT column_name, data_type, is_nullable 
--    FROM information_schema.columns 
--    WHERE table_name = 'envois' 
--    ORDER BY ordinal_position;
--
-- 2) Vérifier les index:
--    SELECT indexname, indexdef 
--    FROM pg_indexes 
--    WHERE tablename = 'envois';
--
-- 3) Vérifier les policies:
--    SELECT policyname, cmd, qual, with_check 
--    FROM pg_policies 
--    WHERE tablename = 'envois';
--
-- 4) Tester la vue:
--    SELECT * FROM public.envois_vue LIMIT 10;
-- ============================================================================
