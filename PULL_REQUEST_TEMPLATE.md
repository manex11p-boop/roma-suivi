## Résumé

Cette PR apporte :

- Masquage de l'identifiant interne (ID) dans toutes les vues utilisateur.
- Exports (CSV/PDF/XLSX) : suppression systématique de la colonne ID interne.
- Remplacement du champ ETA par des contrôles relatifs (jours + heures) avec aperçu live et stockage ISO8601 UTC.
- Ajout de `src/export_utils.py` pour centraliser la logique d'export (strip_internal_id, compute_eta_iso).
- Ajout de tests unitaires rapides pour `export_utils` (pytest).
- Correction du `settings.json` utilisateur (doublon) pour résoudre une erreur de synchronisation VS Code.

Voir le détail des modifications dans les fichiers modifiés.

## Comment tester

1. Lancer les tests unitaires : `python -m pytest -q` (votre venv doit avoir pytest installé).
2. Ouvrir l'application et :
   - Créer un nouvel envoi et vérifier le champ "Délai estimé" (jours/heures). Le champ `date_prevue` enregistré doit être en ISO8601 UTC.
   - Exporter CSV/PDF/Excel et vérifier que la colonne interne ID n'apparaît pas.

## Notes
- Aucune modification des noms de champs internes DB (id) n'a été faite.
