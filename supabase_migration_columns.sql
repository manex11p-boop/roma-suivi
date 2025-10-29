-- Migration Supabase - Normalisation des colonnes envois
-- À exécuter dans la console SQL Supabase pour aligner le schéma

-- Renommage sécurisé des colonnes (ignore si colonnes n'existent pas)
DO $$
BEGIN
    -- qte_prev -> quantite_prevue
    IF EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'envois' AND column_name = 'qte_prev'
        AND table_schema = 'public'
    ) THEN
        IF NOT EXISTS (
            SELECT 1 FROM information_schema.columns 
            WHERE table_name = 'envois' AND column_name = 'quantite_prevue'
            AND table_schema = 'public'
        ) THEN
            ALTER TABLE public.envois RENAME COLUMN qte_prev TO quantite_prevue;
            RAISE NOTICE 'Renommé qte_prev -> quantite_prevue';
        END IF;
    END IF;

    -- qte_recep -> quantite_receptionnee
    IF EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'envois' AND column_name = 'qte_recep'
        AND table_schema = 'public'
    ) THEN
        IF NOT EXISTS (
            SELECT 1 FROM information_schema.columns 
            WHERE table_name = 'envois' AND column_name = 'quantite_receptionnee'
            AND table_schema = 'public'
        ) THEN
            ALTER TABLE public.envois RENAME COLUMN qte_recep TO quantite_receptionnee;
            RAISE NOTICE 'Renommé qte_recep -> quantite_receptionnee';
        END IF;
    END IF;

    -- qte_recue -> quantite_receptionnee (alias potentiel)
    IF EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'envois' AND column_name = 'qte_recue'
        AND table_schema = 'public'
    ) THEN
        IF NOT EXISTS (
            SELECT 1 FROM information_schema.columns 
            WHERE table_name = 'envois' AND column_name = 'quantite_receptionnee'
            AND table_schema = 'public'
        ) THEN
            ALTER TABLE public.envois RENAME COLUMN qte_recue TO quantite_receptionnee;
            RAISE NOTICE 'Renommé qte_recue -> quantite_receptionnee';
        END IF;
    END IF;

    -- poids -> poids_kg
    IF EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'envois' AND column_name = 'poids'
        AND table_schema = 'public'
    ) THEN
        IF NOT EXISTS (
            SELECT 1 FROM information_schema.columns 
            WHERE table_name = 'envois' AND column_name = 'poids_kg'
            AND table_schema = 'public'
        ) THEN
            ALTER TABLE public.envois RENAME COLUMN poids TO poids_kg;
            RAISE NOTICE 'Renommé poids -> poids_kg';
        END IF;
    END IF;

    -- cout -> cout_transport
    IF EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'envois' AND column_name = 'cout'
        AND table_schema = 'public'
    ) THEN
        IF NOT EXISTS (
            SELECT 1 FROM information_schema.columns 
            WHERE table_name = 'envois' AND column_name = 'cout_transport'
            AND table_schema = 'public'
        ) THEN
            ALTER TABLE public.envois RENAME COLUMN cout TO cout_transport;
            RAISE NOTICE 'Renommé cout -> cout_transport';
        END IF;
    END IF;

END $$;

-- Ajout des colonnes manquantes (safe si déjà présentes)
ALTER TABLE public.envois 
ADD COLUMN IF NOT EXISTS quantite_prevue numeric,
ADD COLUMN IF NOT EXISTS quantite_receptionnee numeric,
ADD COLUMN IF NOT EXISTS ecart numeric,
ADD COLUMN IF NOT EXISTS poids_kg numeric,
ADD COLUMN IF NOT EXISTS cout_transport numeric;

-- Commentaires descriptifs
COMMENT ON COLUMN public.envois.quantite_prevue IS 'Quantité prévue (ex qte_prev)';
COMMENT ON COLUMN public.envois.quantite_receptionnee IS 'Quantité réellement reçue (ex qte_recep/qte_recue)';
COMMENT ON COLUMN public.envois.ecart IS 'Écart = quantite_receptionnee - quantite_prevue';
COMMENT ON COLUMN public.envois.poids_kg IS 'Poids en kilogrammes (ex poids)';
COMMENT ON COLUMN public.envois.cout_transport IS 'Coût du transport (ex cout)';

-- Affichage du schéma final pour vérification
SELECT 
    column_name,
    data_type,
    is_nullable,
    column_default
FROM information_schema.columns 
WHERE table_name = 'envois' 
AND table_schema = 'public'
AND column_name IN ('quantite_prevue', 'quantite_receptionnee', 'ecart', 'poids_kg', 'cout_transport')
ORDER BY column_name;