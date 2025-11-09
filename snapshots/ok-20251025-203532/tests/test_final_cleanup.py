"""





Test final de la synchronisation après nettoyage.





"""





import os


os.environ["ROMA_DB"] = "roma.db"








import time
from uuid import uuid4

from src.outbox_sync import pending_count
from src.sync_supabase import get_envoi, mark_received, upsert_envoi


print("=" * 70)





print("🧪 TEST FINAL SYNCHRONISATION - Après Nettoyage")





print("=" * 70)








# Test 1: Créer un envoi





print("\n[1/3] Création d'un envoi...")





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





    print(f"✅ Envoi créé dans Supabase: {test_id[:12]}...")





    print(f"   Outbox: {pending_count()} items")





else:





    print("⚠️ Envoi mis en outbox (offline?)")





    print(f"   Outbox: {pending_count()} items")








time.sleep(0.5)








# Test 2: Marquer reçu





print("\n[2/3] Marquer reçu (qte=60)...")





result2 = mark_received(


    id=test_id,


    qte_recue=60,


    receptionnaire="Testeur Final",


    commentaire="Test après cleanup",


)








if result2 and hasattr(result2, "data"):





    print("✅ Réception enregistrée")





    print(f"   Outbox: {pending_count()} items")





    if result2.data and len(result2.data) > 0:





        data = result2.data[0]





        print(f"   Écart calculé: {data.get('ecart')}")





        print(f"   Statut: {data.get('statut')}")





else:





    print("⚠️ Réception mise en outbox")





    print(f"   Outbox: {pending_count()} items")








# Test 3: Vérifier dans Supabase





print("\n[3/3] Vérification dans Supabase...")








try:





    envoi = get_envoi(test_id)





    if envoi and hasattr(envoi, "data") and envoi.data:





        data = envoi.data





        print("✅ Envoi trouvé dans Supabase:")





        print(f"   qte_prevue: {data.get('qte_prevue')}")





        print(f"   qte_recue: {data.get('qte_recue')}")





        print(f"   ecart: {data.get('ecart')}")





        print(f"   statut: {data.get('statut')}")





        print(f"   receptionnaire: {data.get('receptionnaire')}")





    else:





        print("❌ Envoi non trouvé")





except Exception as e:





    print(f"❌ Erreur: {e}")








print("\n" + "=" * 70)





print("📊 RÉSUMÉ")





print("=" * 70)





print(f"ID test: {test_id}")





print(f"Items en outbox: {pending_count()}")





print("\n✅ Si tu vois les données dans Supabase, le système fonctionne!")





print("=" * 70)


