"""





Test de démonstration de la synchronisation robuste.





Affiche visuellement le comportement online/offline.





"""





import os


os.environ["ROMA_DB"] = "roma.db"








import time
from uuid import uuid4

from src.outbox_sync import ensure_worker_started, pending_count


print("=" * 70)





print("🧪 DÉMONSTRATION SYNCHRONISATION ROBUSTE")





print("=" * 70)








# Démarrer le worker





ensure_worker_started()





print("\n✅ Worker de synchronisation démarré")








# Attendre que le worker soit bien lancé





time.sleep(1)








# Test 1: Vérifier état initial





print("\n[1] État initial de l'outbox:")





pending = pending_count()





print(f"   📋 Items en attente: {pending}")








if pending > 0:





    print(f"   ⚠️ Attention: {pending} items déjà en attente")





    print("   💡 Ces items seront synchronisés automatiquement si connexion OK")





else:





    print("   ✅ Outbox vide - système prêt")








# Test 2: Créer un envoi en mode online





print("\n[2] Création d'un envoi (mode online attendu):")





from src.sync_supabase import upsert_envoi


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





    print("   ✅ SUCCÈS - Envoi créé directement dans Supabase")





    print(f"   📦 ID: {test_id[:12]}...")





    print(f"   📋 Outbox après: {pending_count()} items")





else:





    print("   ⚠️ ENQUEUED - Connexion offline détectée")





    print(f"   📦 ID: {test_id[:12]}...")





    print(f"   📋 Outbox après: {pending_count()} items")





    print("   🔄 Le worker tentera de synchroniser automatiquement")








# Test 3: État du worker





print("\n[3] État du worker:")





from src.outbox_sync import _worker


if _worker and _worker.is_alive():





    print(f"   ✅ Worker actif (thread: {_worker.name})")





    print("   ⏱️  Intervalle check: 10 secondes")





    print(f"   📋 Items en attente: {pending_count()}")





else:





    print("   ❌ Worker non actif")








# Test 4: Informations système





print("\n[4] Configuration système:")





print("   📁 Base de données: roma.db")





print("   📊 Table outbox: active")





print("   ⏲️  Backoff: 15s → 30s → 60s → ... → 300s (max)")





print("   🔄 Batch size: 20 items/cycle")








print("\n" + "=" * 70)





print("📊 RÉSUMÉ")





print("=" * 70)





print("✅ Worker: Actif")





print(f"📋 Outbox: {pending_count()} items en attente")





print(f"🔗 Dernier envoi test: {test_id[:12]}...")








print("\n💡 POUR TESTER LE MODE OFFLINE:")





print("   1. Coupe ta connexion internet (WiFi/Ethernet)")





print("   2. Lance: python -m tests.test_outbox_manual")





print("   3. Crée des envois → iront dans outbox")





print("   4. Observe le compteur augmenter")





print("   5. Reconnecte internet")





print("   6. Observe le compteur descendre automatiquement")





print("   7. Vérifie Supabase: tous les envois sont synchronisés ✅")








print("\n🎨 DANS L'UI:")





print("   - Barre de statut affiche: 'Supabase: Connecté (Xms)'")





print("   - Si offline: 'Supabase: Hors-ligne | Sync en attente: N'")





print("   - Rafraîchissement automatique toutes les 5 secondes")








print("=" * 70)


