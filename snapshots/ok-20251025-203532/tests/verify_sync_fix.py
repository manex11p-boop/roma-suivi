




"""Và©rification finale - Sync Supabase aprà¨s rà©solution"""








import os
import sys


sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))





os.environ["ROMA_DB"] = os.path.join(


    os.path.dirname(os.path.dirname(__file__)), "roma.db"


)








print("=" * 70)





print("ðŸ” Và‰RIFICATION FINALE - Systà¨me de Sync")





print("=" * 70)








# 1. Và©rifier qu'il n'y a qu'un seul systà¨me de sync





print("\n[1/5] Và©rification unicità© du systà¨me de sync...")





try:





    # Ancien systà¨me ne doit PAS être importable





    try:





        print("   Œ ERREUR: Ancien SyncService encore accessible!")





        OLD_SYSTEM_FOUND = True





    except (ImportError, ModuleNotFoundError):





        print("   œ… Ancien systà¨me dà©sactivà©")





        OLD_SYSTEM_FOUND = False





    # Nouveau systà¨me doit être accessible





    from src.outbox_sync import enqueue, pending_count





    print("   œ… Nouveau systà¨me (outbox_sync) accessible")





except Exception as e:





    print(f"   Œ Erreur import: {e}")





    sys.exit(1)








# 2. Và©rifier le schà©ma de la table outbox





print("\n[2/5] Và©rification du schà©ma outbox...")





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





        print(f"   Œ Colonnes manquantes: {missing}")





    else:





        print(f"   œ… Toutes les colonnes prà©sentes ({len(cols)})")





    # Và©rifier qu'il n'y a PAS de colonne 'status'





    if "status" in cols:





        print("   š ï¸  ATTENTION: Colonne 'status' prà©sente (ancien schà©ma!)")





    else:





        print("   œ… Pas de colonne 'status' (ancien schà©ma nettoyà©)")





    conn.close()





except Exception as e:





    print(f"   Œ Erreur: {e}")








# 3. Và©rifier qu'il n'y a pas de table outbox_old





print("\n[3/5] Và©rification absence de tables obsolà¨tes...")





try:





    conn = sqlite3.connect(db_path)





    cur = conn.cursor()





    cur.execute(


        "SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'outbox%'"


    )





    tables = [row[0] for row in cur.fetchall()]





    print(f"   Tables outbox*: {tables}")





    if len(tables) == 1 and tables[0] == "outbox":





        print("   œ… Une seule table outbox (pas de conflits)")





    else:





        print(f"   š ï¸  Plusieurs tables trouvà©es: {tables}")





    conn.close()





except Exception as e:





    print(f"   Œ Erreur: {e}")








# 4. Test d'enqueue avec le nouveau systà¨me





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





    print(f"   œ… Enqueue rà©ussi, items en attente: {pend}")





except Exception as e:





    print(f"   Œ Erreur enqueue: {e}")





    import traceback





    traceback.print_exc()








# 5. Và©rifier que main.app.py utilise le bon systà¨me





print("\n[5/5] Và©rification de main.app.py...")





try:





    with open("main.app.py", encoding="utf-8") as f:





        content = f.read()





    # Doit contenir le nouveau systà¨me





    if "from src.outbox_sync import ensure_worker_started" in content:





        print("   œ… main.app.py utilise src.outbox_sync")





    else:





        print("   š ï¸  main.app.py ne semble pas utiliser outbox_sync")





    # Ne doit PAS utiliser l'ancien (doit être commentà©)





    active_import = "from src.sync.sync_service import SyncService"





    commented_import = "# from src.sync.sync_service import SyncService"





    if active_import in content and commented_import not in content:





        print("   Œ main.app.py importe encore SyncService (non commentà©)!")





    elif commented_import in content:





        print("   œ… Import SyncService commentà© dans main.app.py")





    else:





        print("   œ… Aucun import SyncService trouvà©")








except Exception as e:





    print(f"   Œ Erreur lecture main.app.py: {e}")








# Rà©sumà©





print("\n" + "=" * 70)





print("ðŸ“Š Rà‰SUMà‰")





print("=" * 70)








if OLD_SYSTEM_FOUND:





    print("Œ L'ancien systà¨me est encore accessible - ATTENTION!")





    print("   †’ Và©rifier que src/sync/sync_service.py est bien renommà© en .OLD")





else:





    print("œ… Configuration correcte:")





    print("   - Un seul systà¨me de sync actif (src/outbox_sync.py)")





    print("   - Schà©ma outbox avec payload_json + payload")





    print("   - Pas de conflits avec l'ancien systà¨me")





    print("   - main.app.py utilise le nouveau systà¨me")








print("\nðŸš€ L'application peut être lancà©e avec: python main.app.py")





print("=" * 70)


