"""





Test de synchronisation robuste avec outbox.





Simule des scénarios online/offline pour valider la file d'attente.





"""





import os


os.environ["ROMA_DB"] = "roma.db"








import time
from uuid import uuid4

from src.outbox_sync import pending_count, process_once
from src.sync_supabase import upsert_envoi


print("=" * 70)





print("🧪 TEST SYNCHRONISATION ROBUSTE - Outbox Queue")





print("=" * 70)








# Test 1: Création d'envoi online





print("\n[1/4] Test création envoi (online)...")





test_id = str(uuid4())





payload = {


    "id": test_id,


    "qte_prevue": 100,


    "expediteur": "Test Outbox",


    "destinataire": "Dest Test",


    "statut": "En transit",


}








result = upsert_envoi(payload)





if result and hasattr(result, "data"):





    print(f"✅ Envoi créé online: {test_id}")





    print(f"   Pending count: {pending_count()}")





else:





    print(f"⚠️ Envoi enqueued (offline?): {test_id}")





    print(f"   Pending count: {pending_count()}")








time.sleep(1)








# Test 2: Vérifier que l'outbox est vide si tout est online





print("\n[2/4] Vérification outbox vide (si online)...")





pend = pending_count()





print(f"   Items en attente: {pend}")





if pend == 0:





    print("✅ OK - Outbox vide, synchronisation directe")





else:





    print("⚠️ Items en attente - peut-être offline ou en cours de traitement")








# Test 3: Simuler création pendant "offline" (commentaire pour test manuel)





print("\n[3/4] Pour tester offline:")





print("   1. Déconnecte internet")





print("   2. Lance: python -m tests.test_outbox_manual")





print("   3. Crée un envoi → ira dans outbox")





print("   4. Reconnecte internet")





print("   5. Worker vide automatiquement l'outbox")








# Test 4: Traiter manuellement l'outbox





print("\n[4/4] Test traitement manuel de l'outbox...")





processed, status = process_once()





print(f"   Status: {status}")





print(f"   Items traités: {processed}")





print(f"   Pending après traitement: {pending_count()}")








print("\n" + "=" * 70)





print("📊 RÉSUMÉ")





print("=" * 70)





print(f"✅ Test envoi créé: {test_id}")





print(f"📋 Items en attente: {pending_count()}")





print("\n💡 Pour tester le scénario offline complet:")





print("   - Coupe internet")





print("   - Crée des envois depuis l'UI")





print("   - Regarde 'Sync en attente: N' dans la barre de statut")





print("   - Reconnecte internet")





print("   - Le compteur descend automatiquement")





print("=" * 70)


