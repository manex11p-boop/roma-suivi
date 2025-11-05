# PROMPT — Apply Domain Rules
Tu es Agent Code (SV Code), admin total.
Objectif: garantir que le projet respecte `.ai/rules.md` et `.ai/memory_bank.md`.

Tches:
1) Scanner le repo pour toute écriture directe `statut = "Conforme"` hors flux ADMIN.
2) Vérifier que la réception appelle StatusService.calculate().
3) Recalcul statut + ecart dans refresh_table() avant affichage.
4) Assurer couleurs statut (orange/rouge/vert) dans le modèle Qt.
5) Ajouter logs succincts à la réception et à l’override admin.
Livrables: patchs de fichiers + résumé des changements.
