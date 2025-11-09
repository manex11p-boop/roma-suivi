"""





Test manuel de la synchronisation robuste avec outbox.











SCÉNARIO DE TEST:





1. Lance ce script avec connexion internet OK





2. Coupe internet (WiFi/Ethernet)





3. Relance le script → l'envoi ira dans outbox





4. Reconnecte internet





5. Lance à nouveau → l'outbox se vide automatiquement











RÉSULTAT ATTENDU:





- Offline: "Envoi enqueued" + "Items en attente: 1+"





- Online après: "Items traités: N" + "Pending: 0"





"""





import os


os.environ["ROMA_DB"] = "roma.db"








import time
from uuid import uuid4

from src.outbox_sync import pending_count, process_once
from src.sync_supabase import mark_received, upsert_envoi


print("=" * 70)





print("🧪 TEST MANUEL SYNCHRONISATION ROBUSTE")





print("=" * 70)





print("\n📋 Instructions:")





print("   1. Lance avec internet OK → envoi direct")





print("   2. Coupe internet")





print("   3. Relance → envoi dans outbox")





print("   4. Reconnecte internet")





print("   5. Relance → outbox se vide")





print("\n" + "=" * 70)








# Créer un envoi test





test_id = str(uuid4())





payload = {


    "id": test_id,


    "qte_prevue": 150,


    "expediteur": "Test Manuel Outbox",


    "destinataire": "Dest Test",


    "statut": "En transit",


}








print(f"\n[1] Tentative création envoi: {test_id[:8]}...")





result = upsert_envoi(payload)








if result and hasattr(result, "data"):





    print("✅ ONLINE - Envoi créé directement dans Supabase")





else:





    print("⚠️ OFFLINE - Envoi mis en file d'attente (outbox)")








print(f"   Items en attente: {pending_count()}")








time.sleep(1)








# Tenter de marquer reçu





print(f"\n[2] Tentative mark_received sur {test_id[:8]}...")





result2 = mark_received(


    id=test_id,


    qte_recue=120,


    receptionnaire="Test Manual",


    commentaire="Test outbox sync",


)








if result2 and hasattr(result2, "data"):





    print("✅ ONLINE - Réception enregistrée directement")





else:





    print("⚠️ OFFLINE - Réception mise en file d'attente")








print(f"   Items en attente: {pending_count()}")








# Traiter l'outbox manuellement





print("\n[3] Traitement manuel de l'outbox...")





for i in range(3):





    processed, status = process_once()





    print(


        f"   Tentative {i+1}: status={status}, traités={processed}, restant={pending_count()}"


    )





    if status == "ok" and processed == 0:





        break





    time.sleep(2)








print("\n" + "=" * 70)





print("📊 RÉSUMÉ FINAL")





print("=" * 70)





print(f"ID test: {test_id}")





print(f"Items en attente: {pending_count()}")








if pending_count() == 0:





    print("\n✅ SUCCESS - Tous les items synchronisés!")





else:





    print(f"\n⚠️ ATTENTION - {pending_count()} items encore en attente")





    print("   Causes possibles:")





    print("   - Connexion Supabase toujours offline")





    print("   - Erreur dans les données")





    print("   - Check logs pour détails")








print("=" * 70)


