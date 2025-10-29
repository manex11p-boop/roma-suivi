-- Création de la table archives dans Supabase
-- À exécuter dans SQL Editor si la table n'existe pas encore

CREATE TABLE IF NOT EXISTS public.archives (
  id uuid PRIMARY KEY,
  reference text,
  expediteur text,
  destinataire text,
  statut text,
  etat_reception text,
  date_reception timestamptz,
  date_envoi timestamptz,
  date_archivage timestamptz,
  poids numeric,
  transporteur text,
  mode text,
  cout numeric,
  synced integer
);

-- Index pour améliorer les performances
CREATE INDEX IF NOT EXISTS archives_date_archivage_idx ON public.archives (date_archivage);
CREATE INDEX IF NOT EXISTS archives_reference_idx ON public.archives (reference);

-- Commentaire
COMMENT ON TABLE public.archives IS 'Archives des envois clôturés et conformes (≥3 jours)';
