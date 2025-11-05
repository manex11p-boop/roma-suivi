# Rules — Coding & Domain

## Domaine (obligatoire)
- Pas d’état “Livré”.
- Toute création = statut initial **En attente**; qte_recue=0, ecart=0.
- Réception: recalcul via StatusService; ne jamais setter "Conforme" en dur.
- Modification ADMIN: seul endroit qui force "Conforme".

## Code
- Noms de champs EXACTS: qte_prevue, qte_recue, ecart, date_reception, etat_reception, receptionnaire, statut, admin_override.
- Pas de side-effects dans data() du modèle Qt.
- Couleurs via Qt BackgroundRole/ForegroundRole sur colonne Statut.

## Git
- Branches: `fix/*`, `feat/*`, `chore/*`, `docs/*`.
- Commits (Conventional): feat:, fix:, refactor:, chore:, test:, docs:.

## Tests rapides
- Réception 100/90 → Action requise.
- Réception 100/100 sans problème → Conforme.
- etat_reception="Incomplet" → Action requise.
- Admin → Modifier → Conforme.
