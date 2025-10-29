-- ============================================================================
-- Vue normalisée des envois (Supabase)
-- ============================================================================
-- Cette vue unifie les colonnes "quantité" et expose des noms cohérents
-- pour la synchronisation bidirectionnelle avec SQLite local.
--
-- Colonnes unifiées:
-- - quantite_prevue (au lieu de qte_prevue)
-- - quantite_receptionnee (au lieu de qte_recue/qte_receptionnee)
-- - poids_kg (au lieu de poids)
-- - cout_transport (au lieu de cout)
-- - reference (référence métier unique)
--
-- Usage: La sync Python lit depuis envois_vue et écrit dans envois
-- ============================================================================

CREATE OR REPLACE VIEW public.envois_vue AS
SELECT
  e.id,
  e.uuid,
  e.type,
  e.description,
  e.expediteur,
  e.destinataire,
  e.adresse,

  -- États & dates
  e.statut,
  e.etat_reception,
  e.date_envoi,
  e.date_reception,

  -- Quantités (un seul nom exposé via COALESCE)
  COALESCE(e.quantite_prevue, e.qte_prevue) AS quantite_prevue,
  COALESCE(e.quantite_receptionnee, e.qte_recue, e.qte_receptionnee) AS quantite_receptionnee,

  -- Poids / Transport / Coût (un seul nom exposé)
  e.poids AS poids_kg,
  e.transporteur,
  e.mode,
  COALESCE(e.cout_transport, e.cout) AS cout_transport,

  -- Référence métier
  e.reference,

  -- Colonnes techniques de synchronisation
  e.synced,
  e.updated_at,
  e.deleted_at,
  e.device_id

FROM public.envois e;

-- Note: Pour exclure les soft-deletes, ajouter:
-- WHERE COALESCE(e.deleted_at, 0) = 0

-- ============================================================================
-- Index recommandés sur la table envois (si pas déjà créés)
-- ============================================================================
-- CREATE INDEX IF NOT EXISTS envois_updated_at_idx ON public.envois (updated_at);
-- CREATE INDEX IF NOT EXISTS envois_device_id_idx ON public.envois (device_id);
-- CREATE INDEX IF NOT EXISTS envois_reference_idx ON public.envois (reference);
-- CREATE INDEX IF NOT EXISTS envois_deleted_at_idx ON public.envois (deleted_at);

-- ============================================================================
-- Vérification de la vue
-- ============================================================================
-- Tester avec:
-- SELECT * FROM public.envois_vue LIMIT 10;
