-- ================================================================
-- MIGRATION 001: Fix updated_at trigger + Optimisation Supabase
-- Date: 2025-10-22
-- Objectif: Résoudre erreur 22P02 et optimiser pour sync ROMA
-- ================================================================

-- 1. CORRIGER LE TYPE DE updated_at
-- ================================================================
-- Problème: updated_at est double precision mais trigger génère timestamptz
-- Solution: Convertir en double precision (Unix timestamp) partout

-- Convertir les valeurs existantes timestamp → epoch
UPDATE public.envois
SET updated_at = EXTRACT(EPOCH FROM updated_at::timestamptz)
WHERE updated_at IS NOT NULL 
  AND updated_at::text LIKE '%-%'  -- Si c'est un timestamp string
  AND updated_at::text NOT LIKE '%.%';  -- Pas déjà un float

-- Assurer que la colonne est bien double precision
ALTER TABLE public.envois 
ALTER COLUMN updated_at TYPE double precision 
USING CASE 
    WHEN updated_at IS NULL THEN NULL
    WHEN updated_at::text LIKE '%-%' THEN EXTRACT(EPOCH FROM updated_at::timestamptz)
    ELSE updated_at
END;

-- Définir valeur par défaut
ALTER TABLE public.envois 
ALTER COLUMN updated_at SET DEFAULT EXTRACT(EPOCH FROM NOW());


-- 2. CRÉER/RECRÉER LE TRIGGER updated_at CORRECT
-- ================================================================

-- Supprimer ancien trigger s'il existe
DROP TRIGGER IF EXISTS handle_updated_at ON public.envois;
DROP TRIGGER IF EXISTS set_updated_at ON public.envois;
DROP TRIGGER IF EXISTS update_envois_updated_at ON public.envois;

-- Créer fonction qui met à jour updated_at en Unix timestamp
CREATE OR REPLACE FUNCTION public.set_updated_at_timestamp()
RETURNS TRIGGER AS $$
BEGIN
    -- Toujours mettre à jour avec epoch actuel
    NEW.updated_at = EXTRACT(EPOCH FROM NOW());
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Créer trigger qui s'exécute AVANT UPDATE
CREATE TRIGGER set_updated_at_trigger
    BEFORE UPDATE ON public.envois
    FOR EACH ROW
    EXECUTE FUNCTION public.set_updated_at_timestamp();


-- 3. OPTIMISER LES COLONNES POUR SYNC
-- ================================================================

-- Assurer que id est bien la clé primaire avec génération auto
ALTER TABLE public.envois 
ALTER COLUMN id SET DEFAULT gen_random_uuid();

-- Optimiser les types de colonnes numériques
ALTER TABLE public.envois 
ALTER COLUMN qte_prevue TYPE double precision USING qte_prevue::double precision;

ALTER TABLE public.envois 
ALTER COLUMN qte_recue TYPE double precision USING qte_recue::double precision;

ALTER TABLE public.envois 
ALTER COLUMN ecart TYPE double precision USING ecart::double precision;

ALTER TABLE public.envois 
ALTER COLUMN delai_calcule TYPE integer USING delai_calcule::integer;

-- Optimiser les types de dates (date, pas timestamp)
ALTER TABLE public.envois 
ALTER COLUMN date_envoi TYPE date USING date_envoi::date;

ALTER TABLE public.envois 
ALTER COLUMN date_reception TYPE date USING date_reception::date;

ALTER TABLE public.envois 
ALTER COLUMN date_prevue TYPE date USING date_prevue::date;

-- Assurer created_at est bien timestamptz avec default
ALTER TABLE public.envois 
ALTER COLUMN created_at SET DEFAULT NOW();

ALTER TABLE public.envois 
ALTER COLUMN created_at SET NOT NULL;


-- 4. CRÉER INDEX POUR PERFORMANCE
-- ================================================================

-- Index pour recherches par statut et date
CREATE INDEX IF NOT EXISTS idx_envois_statut_date 
ON public.envois(statut, date_envoi DESC);

-- Index pour recherches par date de réception
CREATE INDEX IF NOT EXISTS idx_envois_date_reception 
ON public.envois(date_reception DESC) 
WHERE date_reception IS NOT NULL;

-- Index pour device_id (sync multi-device)
CREATE INDEX IF NOT EXISTS idx_envois_device_id 
ON public.envois(device_id) 
WHERE device_id IS NOT NULL;

-- Index pour archived_at (exclure archives)
CREATE INDEX IF NOT EXISTS idx_envois_not_archived 
ON public.envois(archived_at) 
WHERE archived_at IS NULL;

-- Index composite pour sync (updated_at DESC pour récupérer derniers changements)
CREATE INDEX IF NOT EXISTS idx_envois_sync 
ON public.envois(updated_at DESC, id);


-- 5. CONFIGURER RLS (Row Level Security) SI NÉCESSAIRE
-- ================================================================

-- Activer RLS sur la table
ALTER TABLE public.envois ENABLE ROW LEVEL SECURITY;

-- Policy pour lecture publique (avec anon key)
DROP POLICY IF EXISTS "Allow public read access" ON public.envois;
CREATE POLICY "Allow public read access" 
ON public.envois FOR SELECT 
TO anon, authenticated 
USING (deleted_at IS NULL);

-- Policy pour écriture publique (pour tests, à restreindre en prod)
DROP POLICY IF EXISTS "Allow public write access" ON public.envois;
CREATE POLICY "Allow public write access" 
ON public.envois FOR ALL 
TO anon, authenticated 
USING (true) 
WITH CHECK (true);

-- NOTE: En production, remplacer par des policies basées sur user_id ou device_id


-- 6. CRÉER FONCTION HELPER POUR CALCULER ÉCART
-- ================================================================

-- Fonction pour calculer automatiquement l'écart
CREATE OR REPLACE FUNCTION public.calculate_ecart()
RETURNS TRIGGER AS $$
BEGIN
    -- Si qte_recue est défini, calculer écart
    IF NEW.qte_recue IS NOT NULL AND NEW.qte_prevue IS NOT NULL THEN
        NEW.ecart = NEW.qte_recue - NEW.qte_prevue;
    END IF;
    
    -- Mettre à jour statut si réception complète
    IF NEW.qte_recue IS NOT NULL AND NEW.qte_recue > 0 THEN
        IF NEW.ecart = 0 THEN
            NEW.statut = 'Clôturé';
        ELSIF NEW.ecart != 0 THEN
            NEW.statut = 'Action requise';
        END IF;
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Créer trigger pour calcul automatique
DROP TRIGGER IF EXISTS calculate_ecart_trigger ON public.envois;
CREATE TRIGGER calculate_ecart_trigger
    BEFORE INSERT OR UPDATE ON public.envois
    FOR EACH ROW
    WHEN (NEW.qte_recue IS NOT NULL)
    EXECUTE FUNCTION public.calculate_ecart();


-- 7. CRÉER VUE POUR STATISTIQUES
-- ================================================================

CREATE OR REPLACE VIEW public.envois_stats AS
SELECT 
    statut,
    COUNT(*) as total,
    SUM(CASE WHEN date_reception IS NOT NULL THEN 1 ELSE 0 END) as recus,
    AVG(delai_calcule) as delai_moyen,
    SUM(CASE WHEN ecart != 0 THEN 1 ELSE 0 END) as avec_ecart
FROM public.envois
WHERE deleted_at IS NULL AND archived_at IS NULL
GROUP BY statut;


-- 8. NETTOYER LES ANCIENNES COLONNES LEGACY
-- ================================================================

-- Si quantite_prevue et quantite_receptionnee existent en doublon
DO $$ 
BEGIN
    -- Copier données si besoin
    IF EXISTS (SELECT 1 FROM information_schema.columns 
               WHERE table_name = 'envois' AND column_name = 'quantite_prevue') THEN
        UPDATE public.envois 
        SET qte_prevue = COALESCE(qte_prevue, quantite_prevue);
    END IF;
    
    IF EXISTS (SELECT 1 FROM information_schema.columns 
               WHERE table_name = 'envois' AND column_name = 'quantite_receptionnee') THEN
        UPDATE public.envois 
        SET qte_recue = COALESCE(qte_recue, quantite_receptionnee);
    END IF;
END $$;

-- Supprimer anciennes colonnes (décommenter si nécessaire)
-- ALTER TABLE public.envois DROP COLUMN IF EXISTS quantite_prevue;
-- ALTER TABLE public.envois DROP COLUMN IF EXISTS quantite_receptionnee;
-- ALTER TABLE public.envois DROP COLUMN IF EXISTS uuid;  -- Si dupliqué avec id


-- 9. VÉRIFICATIONS FINALES
-- ================================================================

-- Vérifier les types de colonnes
DO $$
DECLARE
    v_count integer;
BEGIN
    -- Vérifier updated_at
    SELECT COUNT(*) INTO v_count
    FROM information_schema.columns
    WHERE table_name = 'envois' 
      AND column_name = 'updated_at'
      AND udt_name = 'float8';  -- double precision
    
    IF v_count = 0 THEN
        RAISE EXCEPTION 'ERROR: updated_at is not double precision!';
    END IF;
    
    RAISE NOTICE 'SUCCESS: updated_at is correctly configured as double precision';
END $$;


-- 10. RAPPORT DE MIGRATION
-- ================================================================

DO $$
BEGIN
    RAISE NOTICE '==================================================';
    RAISE NOTICE 'MIGRATION 001 COMPLETED SUCCESSFULLY';
    RAISE NOTICE '==================================================';
    RAISE NOTICE '';
    RAISE NOTICE 'Changes applied:';
    RAISE NOTICE '  ✓ Fixed updated_at trigger (Unix timestamp)';
    RAISE NOTICE '  ✓ Optimized column types (qte_*, dates, delai)';
    RAISE NOTICE '  ✓ Created performance indexes';
    RAISE NOTICE '  ✓ Enabled RLS with public policies';
    RAISE NOTICE '  ✓ Created auto-calculation trigger for ecart';
    RAISE NOTICE '  ✓ Created stats view';
    RAISE NOTICE '';
    RAISE NOTICE 'Next steps:';
    RAISE NOTICE '  1. Test UPDATE queries from Python';
    RAISE NOTICE '  2. Run test_sync_quick.py';
    RAISE NOTICE '  3. Adjust RLS policies for production';
    RAISE NOTICE '';
    RAISE NOTICE '==================================================';
END $$;
