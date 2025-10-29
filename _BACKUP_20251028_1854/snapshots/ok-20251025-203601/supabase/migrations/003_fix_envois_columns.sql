-- Migration Supabase: Correction colonnes public.envois
-- À exécuter dans Supabase SQL Editor
-- Date: 2025-10-22

-- ============================================
-- ÉTAPE 1: Vérifier structure actuelle
-- ============================================

-- Afficher toutes les colonnes de public.envois
SELECT column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_schema = 'public' 
  AND table_name = 'envois'
ORDER BY ordinal_position;

-- ============================================
-- ÉTAPE 2: Renommer colonnes si nécessaire
-- ============================================

-- Si vous avez quantite_prevue au lieu de qte_prev:
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_name = 'envois' 
          AND column_name = 'quantite_prevue'
          AND table_schema = 'public'
    ) THEN
        ALTER TABLE public.envois RENAME COLUMN quantite_prevue TO qte_prev;
    END IF;
END $$;

-- Si vous avez quantite_receptionnee au lieu de qte_recue:
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_name = 'envois' 
          AND column_name = 'quantite_receptionnee'
          AND table_schema = 'public'
    ) THEN
        ALTER TABLE public.envois RENAME COLUMN quantite_receptionnee TO qte_recue;
    END IF;
END $$;

-- Si vous avez poids_kg au lieu de poids:
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_name = 'envois' 
          AND column_name = 'poids_kg'
          AND table_schema = 'public'
    ) THEN
        ALTER TABLE public.envois RENAME COLUMN poids_kg TO poids;
    END IF;
END $$;

-- Si vous avez etat_recep au lieu de etat_reception:
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_name = 'envois' 
          AND column_name = 'etat_recep'
          AND table_schema = 'public'
    ) THEN
        ALTER TABLE public.envois RENAME COLUMN etat_recep TO etat_reception;
    END IF;
END $$;

-- Si vous avez commentaire_recep au lieu de commentaire_reception:
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_name = 'envois' 
          AND column_name = 'commentaire_recep'
          AND table_schema = 'public'
    ) THEN
        ALTER TABLE public.envois RENAME COLUMN commentaire_recep TO commentaire_reception;
    END IF;
END $$;

-- ============================================
-- ÉTAPE 3: Ajouter colonnes manquantes
-- ============================================

-- Colonne ecart (numeric)
ALTER TABLE public.envois 
ADD COLUMN IF NOT EXISTS ecart numeric;

-- Colonne delai_calcule (int4 - heures)
ALTER TABLE public.envois 
ADD COLUMN IF NOT EXISTS delai_calcule int4;

-- Colonne receptionnaire (text)
ALTER TABLE public.envois 
ADD COLUMN IF NOT EXISTS receptionnaire text;

-- Colonne commentaire_reception (text)
ALTER TABLE public.envois 
ADD COLUMN IF NOT EXISTS commentaire_reception text;

-- Colonne date_prevue (date)
ALTER TABLE public.envois 
ADD COLUMN IF NOT EXISTS date_prevue date;

-- Colonne etat_reception (text)
ALTER TABLE public.envois 
ADD COLUMN IF NOT EXISTS etat_reception text;

-- ============================================
-- ÉTAPE 4: Recalculer valeurs existantes
-- ============================================

-- Recalculer ecart pour les envois existants avec qte_recue
UPDATE public.envois 
SET ecart = ABS(COALESCE(qte_prev, 0) - COALESCE(qte_recue, 0))
WHERE qte_prev IS NOT NULL AND qte_recue IS NOT NULL
  AND ecart IS NULL;

-- Recalculer delai_calcule pour les envois avec dates
UPDATE public.envois 
SET delai_calcule = CEIL(
    EXTRACT(EPOCH FROM (
        date_reception::timestamp - date_envoi::timestamp
    )) / 3600
)::int4
WHERE date_envoi IS NOT NULL 
  AND date_reception IS NOT NULL
  AND delai_calcule IS NULL;

-- ============================================
-- ÉTAPE 5: Vérification finale
-- ============================================

-- Afficher résumé des colonnes après migration
SELECT 
    column_name,
    data_type,
    is_nullable,
    CASE 
        WHEN column_name IN ('uuid', 'qte_prev', 'qte_recue', 'ecart', 'delai_calcule', 
                             'receptionnaire', 'commentaire_reception', 'date_prevue', 
                             'etat_reception', 'poids') THEN '✓ OK'
        ELSE ''
    END as status
FROM information_schema.columns
WHERE table_schema = 'public' 
  AND table_name = 'envois'
ORDER BY ordinal_position;

-- Compter les lignes avec ecart calculé
SELECT 
    COUNT(*) as total_envois,
    COUNT(ecart) as avec_ecart,
    COUNT(delai_calcule) as avec_delai,
    COUNT(qte_recue) as avec_reception
FROM public.envois;

-- Exemples de données après migration
SELECT 
    uuid,
    statut,
    qte_prev,
    qte_recue,
    ecart,
    delai_calcule,
    date_envoi,
    date_reception,
    etat_reception,
    receptionnaire
FROM public.envois
WHERE qte_recue IS NOT NULL
LIMIT 5;

-- ============================================
-- NOTES:
-- ============================================
-- 1. Cette migration est idempotente (peut être exécutée plusieurs fois)
-- 2. Les colonnes sont ajoutées avec IF NOT EXISTS
-- 3. Les renommages vérifient l'existence avant d'agir
-- 4. Les calculs ne touchent que les lignes NULL pour éviter l'écrasement
-- 5. Après migration, testez avec: python scripts/test_supabase_sync.py
