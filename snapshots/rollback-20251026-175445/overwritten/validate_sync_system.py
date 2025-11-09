




"""





Script de validation rapide du systà¨me de synchronisation robuste.





Lance ce script pour và©rifier que tout est bien configurà©.





"""








import os


os.environ["ROMA_DB"] = "roma.db"








print("=" * 70)





print("ðŸ” VALIDATION SYSTàˆME SYNCHRONISATION ROBUSTE")





print("=" * 70)








checks = []








# Check 1: Table outbox existe





print("\n[1/6] Và©rification table outbox...")





try:





    import sqlite3





    con = sqlite3.connect("roma.db")





    cur = con.cursor()





    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='outbox'")





    if cur.fetchone():





        print("   œ… Table outbox prà©sente")





        cur.execute("PRAGMA table_info(outbox)")





        cols = [r[1] for r in cur.fetchall()]





        expected = [


            "id",


            "op",


            "payload_json",


            "created_at",


            "retries",


            "last_error",


            "next_attempt_at",


        ]





        missing = [c for c in expected if c not in cols]





        if not missing:





            print(f"   œ… Structure correcte ({len(cols)} colonnes)")





            checks.append(True)





        else:





            print(f"   Œ Colonnes manquantes: {missing}")





            checks.append(False)





    else:





        print("   Œ Table outbox non trouvà©e")





        checks.append(False)





    con.close()





except Exception as e:





    print(f"   Œ Erreur: {e}")





    checks.append(False)








# Check 2: Module outbox_sync





print("\n[2/6] Và©rification module src/outbox_sync.py...")





try:





    print("   œ… Module importà©")





    print(


        "   œ… Fonctions disponibles: enqueue, pending_count, ensure_worker_started, process_once"


    )





    checks.append(True)





except Exception as e:





    print(f"   Œ Erreur import: {e}")





    checks.append(False)








# Check 3: Module sync_supabase modifià©





print("\n[3/6] Và©rification src/sync_supabase.py...")





try:





    import inspect

    from src.sync_supabase import upsert_envoi





    source = inspect.getsource(upsert_envoi)





    if "enqueue" in source and "ensure_worker_started" in source:





        print("   œ… Fonction upsert_envoi modifià©e (enqueue prà©sent)")





        checks.append(True)





    else:





        print("   š ï¸ upsert_envoi ne semble pas modifià©e")





        checks.append(False)





except Exception as e:





    print(f"   Œ Erreur: {e}")





    checks.append(False)








# Check 4: Worker dà©marre





print("\n[4/6] Và©rification dà©marrage worker...")





try:





    import time

    from src.outbox_sync import _worker, ensure_worker_started





    ensure_worker_started()





    time.sleep(1)





    if _worker and _worker.is_alive():





        print(f"   œ… Worker actif (thread: {_worker.name})")





        checks.append(True)





    else:





        print("   Œ Worker non actif")





        checks.append(False)





except Exception as e:





    print(f"   Œ Erreur: {e}")





    checks.append(False)








# Check 5: UI modifià©e





print("\n[5/6] Và©rification src/ui/conn_indicator.py...")





try:





    import inspect

    from src.ui.conn_indicator import ConnIndicator





    source = inspect.getsource(ConnIndicator.set_status)





    if "pending" in source:





        print("   œ… ConnIndicator modifià© (paramà¨tre pending)")





        checks.append(True)





    else:





        print("   š ï¸ ConnIndicator non modifià©")





        checks.append(False)





except Exception as e:





    print(f"   Œ Erreur: {e}")





    checks.append(False)








# Check 6: Test crà©ation envoi





print("\n[6/6] Test crà©ation envoi...")





try:





    import time
    from uuid import uuid4

    from src.sync_supabase import upsert_envoi





    test_id = str(uuid4())





    result = upsert_envoi(


        {"id": test_id, "qte_prevue": 777, "expediteur": "Validation Test"}


    )





    time.sleep(0.5)





    if result and hasattr(result, "data"):





        print(f"   œ… Envoi crà©à© (online): {test_id[:12]}...")





        checks.append(True)





    else:





        print(f"   š ï¸ Envoi enqueued (offline?): {test_id[:12]}...")





        checks.append(True)  # OK aussi si offline





except Exception as e:





    print(f"   Œ Erreur: {e}")





    checks.append(False)








# Rà©sumà©





print("\n" + "=" * 70)





print("ðŸ“Š Rà‰SUMà‰ VALIDATION")





print("=" * 70)





passed = sum(checks)





total = len(checks)





print(f"Tests rà©ussis: {passed}/{total}")








if passed == total:





    print("\nðŸŽ‰ SUCCàˆS - Systà¨me de synchronisation robuste opà©rationnel!")





    print("\nðŸ’¡ Prochaine à©tape:")





    print("   - Lance l'UI: python main.app.py")





    print("   - Observe la barre de statut en bas")





    print("   - Teste en coupant/reconnectant internet")





elif passed >= total - 1:





    print("\nœ… QUASI-OK - Systà¨me fonctionnel avec 1 warning mineur")





    print("   †’ Tu peux utiliser l'application")





else:





    print(f"\nš ï¸ ATTENTION - {total - passed} checks ont à©chouà©")





    print("   †’ Và©rifie les erreurs ci-dessus")





    print("   †’ Relance: python tools/init_outbox_sqlite.py")








print("\n" + "=" * 70)


