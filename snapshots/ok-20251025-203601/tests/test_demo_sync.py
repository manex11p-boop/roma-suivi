




"""





Test de dà©monstration de la synchronisation robuste.





Affiche visuellement le comportement online/offline.





"""








import os


os.environ["ROMA_DB"] = "roma.db"








import time
from uuid import uuid4

from src.outbox_sync import _worker, ensure_worker_started, pending_count
from src.sync_supabase import upsert_envoi


print("=" * 70)





print("ðŸ§ª Dà‰MONSTRATION SYNCHRONISATION ROBUSTE")





print("=" * 70)








# Dà©marrer le worker





ensure_worker_started()





print("\nœ… Worker de synchronisation dà©marrà©")








# Attendre que le worker soit bien lancà©





time.sleep(1)








# Test 1: Và©rifier à©tat initial





print("\n[1] à‰tat initial de l'outbox:")





pending = pending_count()





print(f"   ðŸ“‹ Items en attente: {pending}")








if pending > 0:





    print(f"   š ï¸ Attention: {pending} items dà©jà  en attente")





    print("   ðŸ’¡ Ces items seront synchronisà©s automatiquement si connexion OK")





else:





    print("   œ… Outbox vide - systà¨me prêt")








# Test 2: Crà©er un envoi en mode online





print("\n[2] Crà©ation d'un envoi (mode online attendu):")








test_id = str(uuid4())





payload = {


    "id": test_id,


    "qte_prevue": 250,


    "expediteur": "Demo Sync Robuste",


    "destinataire": "Test Destination",


    "statut": "En transit",


}








result = upsert_envoi(payload)





time.sleep(0.5)








if result and hasattr(result, "data") and result.data:





    print("   œ… SUCCàˆS - Envoi crà©à© directement dans Supabase")





    print(f"   ðŸ“¦ ID: {test_id[:12]}...")





    print(f"   ðŸ“‹ Outbox aprà¨s: {pending_count()} items")





else:





    print("   š ï¸ ENQUEUED - Connexion offline dà©tectà©e")





    print(f"   ðŸ“¦ ID: {test_id[:12]}...")





    print(f"   ðŸ“‹ Outbox aprà¨s: {pending_count()} items")





    print("   ðŸ”„ Le worker tentera de synchroniser automatiquement")








# Test 3: à‰tat du worker





print("\n[3] à‰tat du worker:")








if _worker and _worker.is_alive():





    print(f"   œ… Worker actif (thread: {_worker.name})")





    print("   ±ï¸  Intervalle check: 10 secondes")





    print(f"   ðŸ“‹ Items en attente: {pending_count()}")





else:





    print("   Œ Worker non actif")








# Test 4: Informations systà¨me





print("\n[4] Configuration systà¨me:")





print("   ðŸ“ Base de donnà©es: roma.db")





print("   ðŸ“Š Table outbox: active")





print("   ²ï¸  Backoff: 15s †’ 30s †’ 60s †’ ... †’ 300s (max)")





print("   ðŸ”„ Batch size: 20 items/cycle")








print("\n" + "=" * 70)





print("ðŸ“Š Rà‰SUMà‰")





print("=" * 70)





print("œ… Worker: Actif")





print(f"ðŸ“‹ Outbox: {pending_count()} items en attente")





print(f"ðŸ”— Dernier envoi test: {test_id[:12]}...")








print("\nðŸ’¡ POUR TESTER LE MODE OFFLINE:")





print("   1. Coupe ta connexion internet (WiFi/Ethernet)")





print("   2. Lance: python -m tests.test_outbox_manual")





print("   3. Crà©e des envois †’ iront dans outbox")





print("   4. Observe le compteur augmenter")





print("   5. Reconnecte internet")





print("   6. Observe le compteur descendre automatiquement")





print("   7. Và©rifie Supabase: tous les envois sont synchronisà©s œ…")








print("\nðŸŽ¨ DANS L'UI:")





print("   - Barre de statut affiche: 'Supabase: Connectà© (Xms)'")





print("   - Si offline: 'Supabase: Hors-ligne | Sync en attente: N'")





print("   - Rafraà®chissement automatique toutes les 5 secondes")








print("=" * 70)


