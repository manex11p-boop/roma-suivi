### Résumé

Cette PR regroupe plusieurs améliorations importantes :

- Masque l'identifiant interne (UUID) des interfaces utilisateur et des exports.
- Change le label côté utilisateur « ID » → « Référence » (modification UI seulement).
- Remplace le widget ETA absolu par des contrôles relatifs (jours/heures), affiche un aperçu live et stocke l'ETA en ISO8601 UTC.
- Remplace le graphique des coûts par une répartition par statut et ajoute des champs date/heure aux formulaires.
- Centralise la logique d'export pour garantir que les exports CSV/PDF/XLSX/Excel n'incluent pas d'identifiants internes.
- Ajoute des tests unitaires pour l'utilitaire d'export.

### Vérifications effectuées

- Tests unitaires : 3 passed
- Smoke test d'export (CSV) : enlevage correct de la colonne `id` (voir commentaire PR pour sortie complète)

### Instructions pour la revue

- Vérifier les fichiers modifiés clés : `main.app.py`, `roma_suivi/roma_suiviuidialogsshipment_form.py`, `romalogistics/gestion_envois.py`, `src/export_utils.py`, `requirements.txt` et `.gitignore`.
- Lancer un test UI local (smoke) : ouvrir l'application, vérifier l'absence de colonne visible "ID" et tester l'ETA relatif et les exports.

### Note technique

La PR a été créée à partir de la branche `cleanup/structured` en utilisant une branche intermédiaire `cleanup/structured-pr` pour résoudre des historiques non reliés et conflits. Les conflits ont été résolus en faveur des changements présents dans `cleanup/structured` — si tu veux conserver certaines portions de `main` (par ex. version précise de `requirements.txt`), indique-le et je ferai la correction.

---

Merci de reviewer ; indique les reviewers souhaités et je peux les ajouter à la PR si tu me fournis leurs handles GitHub.
