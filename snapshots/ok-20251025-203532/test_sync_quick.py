




"""Test rapide sync_supabase"""








import sys
from datetime import date
from pathlib import Path

from src.sync.sync_supabase import mark_received, upsert_envoi


sys.path.insert(0, str(Path(__file__).parent))








print("=" * 60)





print("TEST SYNC SUPABASE")





print("=" * 60)








# Test 1: Crà©ation





print("\n[1/2] Test crà©ation envoi...")





test_payload = {


    "type": "Pià¨ces",


    "expediteur": "Test",


    "destinataire": "Demo",


    "date_envoi": date.today().isoformat(),


    "statut": "En attente",


    "qte_prevue": 50,


}








result = upsert_envoi(test_payload)





print(f"Rà©sultat: {result}")








if result["status"] == "OK":





    test_id = result["id"]





    print(f"œ… Crà©ation OK - ID: {test_id}")





    # Test 2: Rà©ception





    print("\n[2/2] Test mark_received...")





    result2 = mark_received(test_id, 40, "Test User", "Test rà©ception")





    print(f"Rà©sultat: {result2}")





    if result2["status"] == "OK":





        print(


            f"œ… Rà©ception OK - à‰cart: {result2['ecart']}, Statut: {result2['statut']}"


        )





    else:





        print(f"Œ Rà©ception FAIL: {result2['error']}")





else:





    print(f"Œ Crà©ation FAIL: {result['error']}")








print("\n" + "=" * 60)


