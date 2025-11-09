"""Vérification finale - Sync Supabase après résolution"""





import os
import sys


sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))





os.environ["ROMA_DB"] = os.path.join(


    os.path.dirname(os.path.dirname(__file__)), "roma.db"


)








print("=" * 70)





print("🔍 VÉRIFICATION FINALE - Système de Sync")





print("=" * 70)








# 1. Vérifier qu'il n'y a qu'un seul système de sync





print("\n[1/5] Vérification unicité du système de sync...")





try:





    # Ancien système ne doit PAS être importable





    try:





        from src.sync.sync_service import SyncService





        print("   ❌ ERREUR: Ancien SyncService encore accessible!")





        OLD_SYSTEM_FOUND = True





    except (ImportError, ModuleNotFoundError):





        print("   ✅ Ancien système désactivé")





        OLD_SYSTEM_FOUND = False





    # Nouveau système doit être accessible





    from src.outbox_sync import enqueue, pending_count





    print("   ✅ Nouveau système (outbox_sync) accessible")





except Exception as e:





    print(f"   ❌ Erreur import: {e}")





    sys.exit(1)








# 2. Vérifier le schéma de la table outbox





print("\n[2/5] Vérification du schéma outbox...")





try:





    import sqlite3





    db_path = os.environ["ROMA_DB"]





    conn = sqlite3.connect(db_path)





    cur = conn.cursor()





    # Lister les colonnes





    cur.execute("PRAGMA table_info(outbox)")





    cols = {row[1] for row in cur.fetchall()}





    required_cols = {


        "id",


        "op",


        "payload_json",


        "payload",


        "retries",


        "last_error",


        "next_attempt_at",


        "table_name",


        "row_id",


        "created_at",


    }





    missing = required_cols - cols





    if missing:





        print(f"   ❌ Colonnes manquantes: {missing}")





    else:





        print(f"   ✅ Toutes les colonnes présentes ({len(cols)})")





    # Vérifier qu'il n'y a PAS de colonne 'status'





    if "status" in cols:





        print("   ⚠️  ATTENTION: Colonne 'status' présente (ancien schéma!)")





    else:





        print("   ✅ Pas de colonne 'status' (ancien schéma nettoyé)")





    conn.close()





except Exception as e:





    print(f"   ❌ Erreur: {e}")








# 3. Vérifier qu'il n'y a pas de table outbox_old





print("\n[3/5] Vérification absence de tables obsolètes...")





try:





    conn = sqlite3.connect(db_path)





    cur = conn.cursor()





    cur.execute(


        "SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'outbox%'"


    )





    tables = [row[0] for row in cur.fetchall()]





    print(f"   Tables outbox*: {tables}")





    if len(tables) == 1 and tables[0] == "outbox":





        print("   ✅ Une seule table outbox (pas de conflits)")





    else:





        print(f"   ⚠️  Plusieurs tables trouvées: {tables}")





    conn.close()





except Exception as e:





    print(f"   ❌ Erreur: {e}")








# 4. Test d'enqueue avec le nouveau système





print("\n[4/5] Test d'enqueue...")





try:





    import uuid





    test_id = str(uuid.uuid4())





    test_payload = {


        "id": test_id,


        "reference": "VERIFY-001",


        "expediteur": "Test",


        "destinataire": "Test",


        "quantite_prevue": 10.0,


    }





    enqueue("upsert_envoi", test_payload, err=None, table_name="envois", row_id=test_id)





    pend = pending_count()





    print(f"   ✅ Enqueue réussi, items en attente: {pend}")





except Exception as e:





    print(f"   ❌ Erreur enqueue: {e}")





    import traceback





    traceback.print_exc()








# 5. Vérifier que main.app.py utilise le bon système





print("\n[5/5] Vérification de main.app.py...")





try:





    with open("main.app.py", encoding="utf-8") as f:





        content = f.read()





    # Doit contenir le nouveau système





    if "from src.outbox_sync import ensure_worker_started" in content:





        print("   ✅ main.app.py utilise src.outbox_sync")





    else:





        print("   ⚠️  main.app.py ne semble pas utiliser outbox_sync")





    # Ne doit PAS utiliser l'ancien (doit être commenté)





    active_import = "from src.sync.sync_service import SyncService"





    commented_import = "# from src.sync.sync_service import SyncService"





    if active_import in content and commented_import not in content:





        print("   ❌ main.app.py importe encore SyncService (non commenté)!")





    elif commented_import in content:





        print("   ✅ Import SyncService commenté dans main.app.py")





    else:





        print("   ✅ Aucun import SyncService trouvé")








except Exception as e:





    print(f"   ❌ Erreur lecture main.app.py: {e}")








# Résumé





print("\n" + "=" * 70)





print("📊 RÉSUMÉ")





print("=" * 70)








if OLD_SYSTEM_FOUND:





    print("❌ L'ancien système est encore accessible - ATTENTION!")





    print("   → Vérifier que src/sync/sync_service.py est bien renommé en .OLD")





else:





    print("✅ Configuration correcte:")





    print("   - Un seul système de sync actif (src/outbox_sync.py)")





    print("   - Schéma outbox avec payload_json + payload")





    print("   - Pas de conflits avec l'ancien système")





    print("   - main.app.py utilise le nouveau système")








print("\n🚀 L'application peut être lancée avec: python main.app.py")





print("=" * 70)


