# Memory Bank — ROMA Suivi des envois

## Mission
Suivre les envois/réceptions (PyQt). Statuts **uniques**: En attente (orange), Action requise (rouge), Conforme (vert).

## Règles métier clés
- Réception **avec écart** ou **problème** → **Action requise**.
- Réception **sans écart** ET **sans problème** → **Conforme**.
- Non reçu → **En attente** (pas d’état “Livré”).
- **Seul l’ADMIN** via “Modifier” peut **forcer “Conforme”** (`admin_override="conforme"`).
- Colonnes critiques: qte_prevue, qte_recue, ecart (qte_prevue - qte_recue), date_reception, etat_reception, receptionnaire, statut.
- Couleurs: orange #FFA500, rouge #E53935, vert #2E7D32.

## Tech
- Python 3.11, PyQt5.
- Fichier logique statut: status_service.py (StatusService.calculate()).
- Recalcul statut à chaque refresh avant affichage.

## Glossaire
- PROBLEM_ETATS_RECEPTION = {Non-conforme, Incomplet, Endommagé, Refusé}.
- Override admin: champ `admin_override="conforme"`.

## Données utiles
- Table “envois” : conserver `statut` normalisé dans {En attente, Action requise, Conforme}.
