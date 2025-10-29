-- Diagnostic Supabase: Colonnes de la table envois
-- À exécuter dans l'éditeur SQL Supabase

-- 1. Colonnes de la table envois
SELECT column_name, data_type, is_nullable, column_default
FROM information_schema.columns
WHERE table_schema = 'public' AND table_name = 'envois'
ORDER BY ordinal_position;

-- 2. Politiques RLS de la table envois
SELECT policyname, cmd, roles, qual, with_check
FROM pg_policies
WHERE schemaname='public' AND tablename='envois';

-- 3. Vérifier l'existence des colonnes critiques
SELECT 
  CASE WHEN EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name='envois' AND column_name='qte_prevue') 
    THEN 'OK' ELSE 'MISSING' END as qte_prevue,
  CASE WHEN EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name='envois' AND column_name='qte_recue') 
    THEN 'OK' ELSE 'MISSING' END as qte_recue,
  CASE WHEN EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name='envois' AND column_name='poids') 
    THEN 'OK' ELSE 'MISSING' END as poids,
  CASE WHEN EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name='envois' AND column_name='ecart') 
    THEN 'OK' ELSE 'MISSING' END as ecart,
  CASE WHEN EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name='envois' AND column_name='reference') 
    THEN 'OK' ELSE 'MISSING' END as reference;
