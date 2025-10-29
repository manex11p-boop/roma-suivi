-- 1) colonne 'reference' sur la table principale
ALTER TABLE public.envois
  ADD COLUMN IF NOT EXISTS reference text;

-- index utile pour les recherches par référence
CREATE INDEX IF NOT EXISTS envois_reference_idx ON public.envois (reference);

-- 2) recréer proprement la vue afin qu'elle reflète la table (incluant 'reference')
BEGIN;
DROP VIEW IF EXISTS public.envois_vue;
CREATE VIEW public.envois_vue AS
SELECT * FROM public.envois;
COMMIT;

-- 3) vérification rapide
SELECT column_name
FROM information_schema.columns
WHERE table_schema='public' AND table_name='envois'
ORDER BY ordinal_position;
