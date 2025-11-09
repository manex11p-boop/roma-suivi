




"""





Test simple du nouveau module src/sync_supabase.py





"""








import sys
from datetime import date
from pathlib import Path
from uuid import uuid4


sys.path.insert(0, str(Path(__file__).parent.parent))








from src.sync_supabase import get_envoi, mark_received, upsert_envoi


print("=" * 70)





print("TEST SYNC SUPABASE SIMPLE")





print("=" * 70)








# Test 1: Crà©ation





print("\n[1/3] Crà©ation envoi (qte_prevue=50)...")





test_id = str(uuid4())





payload = {


    "id": test_id,


    "type": "Test Simple",


    "description": "Test module simplifià©",


    "expediteur": "Test",


    "destinataire": "Supabase",


    "date_envoi": date.today().isoformat(),


    "statut": "En transit",


    "qte_prevue": 50,


}








result = upsert_envoi(payload)





print(f"œ… Envoi crà©à©: {test_id[:8]}...")








# Test 2: Mark received





print("\n[2/3] Mark received (qte_recue=40)...")





result_mark = mark_received(


    id=test_id,


    qte_recue=40,


    receptionnaire="Test Admin",


    commentaire="Test automatique",


)





print("œ… Rà©ception enregistrà©e")








# Test 3: Lecture





print("\n[3/3] Lecture envoi...")





result_get = get_envoi(test_id)





if result_get.data:





    envoi = result_get.data





    print("œ… Envoi trouvà©:")





    print(f"   - qte_prevue: {envoi.get('qte_prevue')}")





    print(f"   - qte_recue: {envoi.get('qte_recue')}")





    print(f"   - ecart: {envoi.get('ecart')}")





    print(f"   - statut: {envoi.get('statut')}")





    # Và©rifications





    assert envoi["qte_prevue"] == 50, f"qte_prevue incorrect: {envoi['qte_prevue']}"





    assert envoi["qte_recue"] == 40, f"qte_recue incorrect: {envoi['qte_recue']}"





    assert envoi["ecart"] == -10, f"ecart incorrect: {envoi['ecart']}"





    assert envoi["statut"] == "Action requise", f"statut incorrect: {envoi['statut']}"





    print("\nœ… TOUS LES TESTS PASSà‰S!")





    print(f"   ID test: {test_id}")





else:





    print("Œ Envoi non trouvà©")





    sys.exit(1)


