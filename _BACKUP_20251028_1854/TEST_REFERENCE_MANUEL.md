# Test création envoi avec référence
# Créer un envoi test avec référence et vérifier s'il s'affiche correctement

1. Ouvrir l'application
2. Créer un nouvel envoi avec:
   - Type: Test
   - Référence: REF-TEST-2025
   - Description: Test référence correction
   - Autres champs: valeurs par défaut
3. Cliquer "Créer"
4. Sauvegarder (Ctrl+S)
5. Vérifier que la référence "REF-TEST-2025" s'affiche dans le tableau principal

Si la correction fonctionne, la référence devrait maintenant s'afficher dans la colonne "Référence" du tableau.

Fichiers modifiés:
- main.app.py: Ajout de _load_local_envois() dans FirebaseManager.__init__()
- main.app.py: Ajout de la méthode _load_local_envois() qui normalise les clés JSON

Principe de la correction:
- Le fichier envois.json contient des clés avec majuscules ("Référence")  
- Le code Python cherche des clés minuscules ("reference")
- _load_local_envois() fait la conversion des clés lors du chargement