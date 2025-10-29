-- Migration Supabase: Alignement des colonnes pour sync APP ⇄ Supabase
-- Safe / non-destructive: ajoute colonnes manquantes sans supprimer existantes
-- Date: 2025-10-22

-- ============================================
-- ÉTAPE 1: Assurer colonne id (UUID primary key)
-- ============================================

DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM information_schema.columns
    WHERE table_schema='public' AND table_name='envois' AND column_name='id'
  ) THEN
    EXECUTE 'ALTER TABLE public.envois ADD COLUMN id uuid PRIMARY KEY DEFAULT gen_random_uuid()';
  END IF;
END $$;

-- ============================================
-- ÉTAPE 2: Ajouter colonnes canoniques + legacy
-- ============================================

-- Colonnes canoniques (utilisées par le code)
ALTER TABLE public.envois
  ADD COLUMN IF NOT EXISTS reference text,
  ADD COLUMN IF NOT EXISTS qte_prevue numeric,
  ADD COLUMN IF NOT EXISTS qte_receptionnee numeric,
  ADD COLUMN IF NOT EXISTS poids_kg numeric,
  ADD COLUMN IF NOT EXISTS cout numeric,
  ADD COLUMN IF NOT EXISTS type text,
  ADD COLUMN IF NOT EXISTS description text,
  ADD COLUMN IF NOT EXISTS expediteur text,
  ADD COLUMN IF NOT EXISTS destinataire text,
  ADD COLUMN IF NOT EXISTS statut text,
  ADD COLUMN IF NOT EXISTS etat_reception text,
  ADD COLUMN IF NOT EXISTS date_envoi timestamptz,
  ADD COLUMN IF NOT EXISTS date_reception timestamptz,
  ADD COLUMN IF NOT EXISTS adresse text,
  ADD COLUMN IF NOT EXISTS receptionnaire text,
  ADD COLUMN IF NOT EXISTS transporteur text,
  ADD COLUMN IF NOT EXISTS mode text;

-- Colonnes legacy (pour compatibilité)
ALTER TABLE public.envois
  ADD COLUMN IF NOT EXISTS quantite_prevue numeric,
  ADD COLUMN IF NOT EXISTS quantite_receptionnee numeric,
  ADD COLUMN IF NOT EXISTS cout_transport numeric;

-- ============================================
-- ÉTAPE 3: Trigger pour synchroniser legacy ↔ canonical
-- ============================================

-- Fonction trigger pour synchroniser les colonnes quantité
CREATE OR REPLACE FUNCTION public.sync_qty_cols()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  -- Sync canonical → legacy
  IF NEW.qte_prevue IS NOT NULL THEN
    NEW.quantite_prevue := NEW.qte_prevue;
  END IF;
  IF NEW.qte_receptionnee IS NOT NULL THEN
    NEW.quantite_receptionnee := NEW.qte_receptionnee;
  END IF;
  
  -- Sync legacy → canonical (si canonical NULL)
  IF NEW.qte_prevue IS NULL AND NEW.quantite_prevue IS NOT NULL THEN
    NEW.qte_prevue := NEW.quantite_prevue;
  END IF;
  IF NEW.qte_receptionnee IS NULL AND NEW.quantite_receptionnee IS NOT NULL THEN
    NEW.qte_receptionnee := NEW.quantite_receptionnee;
  END IF;
  
  RETURN NEW;
END $$;

-- Créer trigger si n'existe pas
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_trigger WHERE tgname='envois_qty_bi') THEN
    CREATE TRIGGER envois_qty_bi
      BEFORE INSERT OR UPDATE ON public.envois
      FOR EACH ROW EXECUTE FUNCTION public.sync_qty_cols();
  END IF;
END $$;

-- ============================================
-- ÉTAPE 4: Index pour performance
-- ============================================

CREATE INDEX IF NOT EXISTS envois_ref_idx      ON public.envois(reference);
CREATE INDEX IF NOT EXISTS envois_qte_prev_idx ON public.envois(qte_prevue);
CREATE INDEX IF NOT EXISTS envois_qte_recu_idx ON public.envois(qte_receptionnee);
CREATE INDEX IF NOT EXISTS envois_statut_idx   ON public.envois(statut);
CREATE INDEX IF NOT EXISTS envois_date_env_idx ON public.envois(date_envoi);

-- ============================================
-- ÉTAPE 5: Synchroniser données existantes
-- ============================================

-- Copier quantite_prevue → qte_prevue si qte_prevue NULL
UPDATE public.envois 
SET qte_prevue = quantite_prevue
WHERE qte_prevue IS NULL AND quantite_prevue IS NOT NULL;

-- Copier quantite_receptionnee → qte_receptionnee si qte_receptionnee NULL
UPDATE public.envois 
SET qte_receptionnee = quantite_receptionnee
WHERE qte_receptionnee IS NULL AND quantite_receptionnee IS NOT NULL;

-- Copier cout_transport → cout si cout NULL
UPDATE public.envois 
SET cout = cout_transport
WHERE cout IS NULL AND cout_transport IS NOT NULL;

-- ============================================
-- ÉTAPE 6: Vérification
-- ============================================

-- Afficher structure finale
SELECT 
    column_name,
    data_type,
    is_nullable,
    CASE 
        WHEN column_name IN ('id', 'reference', 'qte_prevue', 'qte_receptionnee', 
                             'poids_kg', 'cout', 'type', 'description', 'expediteur',
                             'destinataire', 'statut', 'etat_reception', 'date_envoi',
                             'date_reception', 'adresse', 'receptionnaire', 'transporteur', 'mode') 
        THEN '✓ Canonical'
        WHEN column_name IN ('quantite_prevue', 'quantite_receptionnee', 'cout_transport')
        THEN '✓ Legacy (synced)'
        ELSE ''
    END as status
FROM information_schema.columns
WHERE table_schema = 'public' 
  AND table_name = 'envois'
ORDER BY ordinal_position;

-- Compter les lignes
SELECT 
    COUNT(*) as total_envois,
    COUNT(qte_prevue) as avec_qte_prev,
    COUNT(qte_receptionnee) as avec_qte_recu,
    COUNT(reference) as avec_reference
FROM public.envois;

-- ============================================
-- NOTES:
-- ============================================
-- ✓ Migration safe: ajoute colonnes, ne supprime rien
-- ✓ Trigger bidirectionnel: sync auto legacy ↔ canonical
-- ✓ Index pour performance queries
-- ✓ Données existantes migrées
-- ✓ Compatible avec ancien code (colonnes legacy conservées)
