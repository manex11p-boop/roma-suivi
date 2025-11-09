"""Test de la normalisation des données"""





import os
import sys


sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))








from src.normalize import normalize_envoi


print("=" * 70)





print("🧪 TEST NORMALISATION")





print("=" * 70)








# Test 1: Renommage des colonnes





print("\n[1/4] Test renommage quantite_prevue → qte_prevue...")





payload1 = {


    "id": "test-1",


    "quantite_prevue": "100",


    "quantite_receptionnee": "95",


}





result1 = normalize_envoi(payload1)





assert "qte_prevue" in result1, "qte_prevue manquant"





assert "qte_recue" in result1, "qte_recue manquant"





assert "quantite_prevue" not in result1, "quantite_prevue non supprimé"





assert "quantite_receptionnee" not in result1, "quantite_receptionnee non supprimé"





print(f"   ✅ Renommage OK: {result1['qte_prevue']} / {result1['qte_recue']}")








# Test 2: Conversion des types





print("\n[2/4] Test conversion types...")





payload2 = {


    "id": "test-2",


    "qte_prevue": "50",


    "qte_recue": "45,5",  # virgule


    "poids": "12.5",


    "cout": "150,75",  # virgule


}





result2 = normalize_envoi(payload2)





assert isinstance(


    result2["qte_prevue"], int


), f"qte_prevue pas int: {type(result2['qte_prevue'])}"





assert isinstance(


    result2["qte_recue"], int


), f"qte_recue pas int: {type(result2['qte_recue'])}"





assert isinstance(result2["poids"], float), f"poids pas float: {type(result2['poids'])}"





assert isinstance(result2["cout"], float), f"cout pas float: {type(result2['cout'])}"





print(


    f"   ✅ Types OK: qte_prevue={result2['qte_prevue']} (int), poids={result2['poids']} (float)"


)








# Test 3: Calcul écart





print("\n[3/4] Test calcul écart...")





payload3 = {


    "id": "test-3",


    "qte_prevue": 100,


    "qte_recue": 95,


}





result3 = normalize_envoi(payload3)





assert result3["ecart"] == -5, f"Écart incorrect: {result3['ecart']}"





print(


    f"   ✅ Écart OK: {result3['qte_recue']} - {result3['qte_prevue']} = {result3['ecart']}"


)








# Test 4: Gestion valeurs vides





print("\n[4/4] Test valeurs vides → None...")





payload4 = {


    "id": "test-4",


    "reference": "",


    "expediteur": "   ",


    "date_envoi": None,


    "poids": "",


    "qte_prevue": None,


}





result4 = normalize_envoi(payload4)





assert (


    result4["reference"] is None


), f"reference devrait être None: {result4['reference']}"





assert (


    result4["expediteur"] is None


), f"expediteur devrait être None: {result4['expediteur']}"





assert (


    result4["date_envoi"] is None


), f"date_envoi devrait être None: {result4['date_envoi']}"





assert result4["poids"] is None, f"poids devrait être None: {result4['poids']}"





assert (


    result4["qte_prevue"] is None


), f"qte_prevue devrait être None: {result4['qte_prevue']}"





print("   ✅ Valeurs vides converties en None")








print("\n" + "=" * 70)





print("📊 RÉSUMÉ")





print("=" * 70)





print("✅ Renommage automatique: quantite_* → qte_*")





print("✅ Coercition types: int/float avec gestion virgules")





print("✅ Calcul automatique écart")





print("✅ Valeurs vides → None (compatible NULL Supabase)")





print("\n🎉 Normalisation opérationnelle!")





print("=" * 70)


