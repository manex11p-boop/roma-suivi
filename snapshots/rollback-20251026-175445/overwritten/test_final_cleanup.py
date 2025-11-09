




"""





Test final de la synchronisation aprà¨s nettoyage.





"""








import os


os.environ["ROMA_DB"] = "roma.db"








import time
from uuid import uuid4

from src.outbox_sync import pending_count
from src.sync_supabase import get_envoi, mark_received, upsert_envoi


print("=" * 70)





print("ðŸ§ª TEST FINAL SYNCHRONISATION - Aprà¨s Nettoyage")





print("=" * 70)








# Test 1: Crà©er un envoi





print("\n[1/3] Crà©ation d'un envoi...")





test_id = str(uuid4())





result = upsert_envoi(


    {


        "id": test_id,


        "qte_prevue": 75,


        "expediteur": "Test Post-Cleanup",


        "destinataire": "Destination Test",


        "statut": "En transit",


    }


)








if result and hasattr(result, "data") and result.data:





    print(f"œ… Envoi crà©à© dans Supabase: {test_id[:12]}...")





    print(f"   Outbox: {pending_count()} items")





else:





    print("š ï¸ Envoi mis en outbox (offline?)")





    print(f"   Outbox: {pending_count()} items")








time.sleep(0.5)








# Test 2: Marquer reà§u





print("\n[2/3] Marquer reà§u (qte=60)...")





result2 = mark_received(


    id=test_id,


    qte_recue=60,


    receptionnaire="Testeur Final",


    commentaire="Test aprà¨s cleanup",


)








if result2 and hasattr(result2, "data"):





    print("œ… Rà©ception enregistrà©e")





    print(f"   Outbox: {pending_count()} items")





    if result2.data and len(result2.data) > 0:





        data = result2.data[0]





        print(f"   à‰cart calculà©: {data.get('ecart')}")





        print(f"   Statut: {data.get('statut')}")





else:





    print("š ï¸ Rà©ception mise en outbox")





    print(f"   Outbox: {pending_count()} items")








# Test 3: Và©rifier dans Supabase





print("\n[3/3] Và©rification dans Supabase...")








try:





    envoi = get_envoi(test_id)





    if envoi and hasattr(envoi, "data") and envoi.data:





        data = envoi.data





        print("œ… Envoi trouvà© dans Supabase:")





        print(f"   qte_prevue: {data.get('qte_prevue')}")





        print(f"   qte_recue: {data.get('qte_recue')}")





        print(f"   ecart: {data.get('ecart')}")





        print(f"   statut: {data.get('statut')}")





        print(f"   receptionnaire: {data.get('receptionnaire')}")





    else:





        print("Œ Envoi non trouvà©")





except Exception as e:





    print(f"Œ Erreur: {e}")








print("\n" + "=" * 70)





print("ðŸ“Š Rà‰SUMà‰")





print("=" * 70)





print(f"ID test: {test_id}")





print(f"Items en outbox: {pending_count()}")





print("\nœ… Si tu vois les donnà©es dans Supabase, le systà¨me fonctionne!")





print("=" * 70)


