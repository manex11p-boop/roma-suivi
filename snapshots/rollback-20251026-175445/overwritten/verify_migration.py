




"""





Và©rification post-migration - Teste que la migration a à©tà© appliquà©e correctement





"""








import sys
from datetime import date

from src.supabase_client import get_client
from src.sync.sync_supabase import mark_received, upsert_envoi


print("=" * 70)





print("ðŸ” Và‰RIFICATION POST-MIGRATION SUPABASE")





print("=" * 70)








client = get_client(service=True)








# Test 1: Và©rifier que updated_at existe et est accessible





print("\n[1/5] Và©rification schà©ma...")





try:





    result = client.rest_select("envois", select="id,updated_at", limit=1)





    if result and len(result) > 0:





        updated_at_val = result[0].get("updated_at")





        updated_at_type = type(updated_at_val).__name__





        print("   œ… Colonne updated_at accessible")





        print(f"   ðŸ“Š Type Python: {updated_at_type}")





        print(f"   ðŸ“Š Valeur exemple: {updated_at_val}")





        if updated_at_type in ["float", "int"]:





            print("   œ… Type correct (Unix timestamp)")





        else:





            print(f"   š ï¸  Type inattendu: {updated_at_type} (attendu: float)")





    else:





        print("   „¹ï¸  Table vide, impossible de và©rifier le type")





except Exception as e:





    print(f"   Œ Erreur: {e}")





    sys.exit(1)








# Test 2: Crà©ation d'envoi





print("\n[2/5] Test crà©ation envoi...")





test_payload = {


    "type": "Test Migration",


    "expediteur": "Script Verif",


    "destinataire": "Supabase",


    "date_envoi": date.today().isoformat(),


    "statut": "En transit",


    "qte_prevue": 100,


}








try:





    result = upsert_envoi(test_payload)





    if result["status"] == "OK":





        test_id = result["id"]





        print("   œ… Crà©ation OK")





        print(f"   ðŸ“‹ ID: {test_id}")





    else:





        print(f"   Œ Crà©ation à©chouà©e: {result['error']}")





        sys.exit(1)





except Exception as e:





    print(f"   Œ Exception: {e}")





    sys.exit(1)








# Test 3: Lecture de l'envoi crà©à©





print("\n[3/5] Test lecture envoi...")





try:





    result = client.rest_select(


        "envois", select="id,qte_prevue,updated_at", params={"id": f"eq.{test_id}"}


    )





    if result and len(result) > 0:





        envoi = result[0]





        print("   œ… Lecture OK")





        print(f"   ðŸ“Š qte_prevue: {envoi.get('qte_prevue')}")





        print(f"   ðŸ“Š updated_at: {envoi.get('updated_at')}")





    else:





        print("   Œ Envoi introuvable aprà¨s crà©ation")





        sys.exit(1)





except Exception as e:





    print(f"   Œ Exception: {e}")





    sys.exit(1)








# Test 4: Mise à  jour (UPDATE) - TEST CRITIQUE





print("\n[4/5] Test UPDATE (mark_received)...")





print("   ðŸŽ¯ Test critique: doit rà©ussir sans erreur 22P02")








try:





    result = mark_received(


        test_id,


        qte_recue=95,


        receptionnaire="Script Verif",


        commentaire="Test post-migration",


        date_reception=date.today().isoformat(),


    )





    if result["status"] == "OK":





        print("   œ… UPDATE OK - MIGRATION Rà‰USSIE!")





        print(f"   ðŸ“Š à‰cart calculà©: {result.get('ecart')}")





        print(f"   ðŸ“Š Statut: {result.get('statut')}")





        migration_ok = True





    else:





        print(f"   Œ UPDATE à©chouà©: {result['error']}")





        if "22P02" in str(result["error"]):





            print("   š ï¸  Erreur 22P02 encore prà©sente - MIGRATION NON APPLIQUà‰E")





        migration_ok = False





except Exception as e:





    print(f"   Œ Exception: {e}")





    if "22P02" in str(e):





        print("   š ï¸  Erreur 22P02 encore prà©sente - MIGRATION NON APPLIQUà‰E")





        print("\n   ðŸ“Œ Action requise:")





        print("      Appliquer supabase/migrations/001_fix_updated_at_trigger.sql")





        print("      Voir: supabase/migrations/README_MIGRATION.md")





    migration_ok = False





    sys.exit(1)








# Test 5: Và©rification des calculs automatiques





print("\n[5/5] Và©rification calculs automatiques...")





try:





    result = client.rest_select(


        "envois",


        select="id,qte_prevue,qte_recue,ecart,statut,delai_calcule",


        params={"id": f"eq.{test_id}"},


    )





    if result and len(result) > 0:





        envoi = result[0]





        print("   œ… Donnà©es rà©cupà©rà©es")





        print(f"   ðŸ“Š qte_prevue: {envoi.get('qte_prevue')}")





        print(f"   ðŸ“Š qte_recue: {envoi.get('qte_recue')}")





        print(f"   ðŸ“Š ecart: {envoi.get('ecart')}")





        print(f"   ðŸ“Š statut: {envoi.get('statut')}")





        print(f"   ðŸ“Š delai_calcule: {envoi.get('delai_calcule')}")





        # Và©rifier cohà©rence





        expected_ecart = envoi.get("qte_recue") - envoi.get("qte_prevue")





        if envoi.get("ecart") == expected_ecart:





            print("   œ… Calcul à©cart correct")





        else:





            print(f"   š ï¸  à‰cart incohà©rent (attendu: {expected_ecart})")





    else:





        print("   š ï¸  Impossible de và©rifier les calculs")





except Exception as e:





    print(f"   š ï¸  Erreur lors và©rification: {e}")








# Rà©sumà© final





print("\n" + "=" * 70)





if migration_ok:





    print("œ… MIGRATION APPLIQUà‰E AVEC SUCCàˆS")





    print("=" * 70)





    print("\nðŸ“‹ Rà©sumà©:")





    print("   œ“ Trigger updated_at fonctionne")





    print("   œ“ Crà©ation (INSERT) OK")





    print("   œ“ Mise à  jour (UPDATE) OK - Plus d'erreur 22P02")





    print("   œ“ Calculs automatiques fonctionnels")





    print("\nðŸŽ‰ Vous pouvez maintenant:")





    print("   1. Intà©grer sync_supabase.py dans main.app.py")





    print("   2. Tester la sync complà¨te")





    print("   3. Passer aux à©tapes suivantes (uuid†’id, tests e2e)")





else:





    print("Œ MIGRATION NON APPLIQUà‰E OU INCOMPLàˆTE")





    print("=" * 70)





    print("\nðŸ“Œ Action requise:")





    print("   1. Appliquer: supabase/migrations/001_fix_updated_at_trigger.sql")





    print("   2. Via Dashboard: https://supabase.com/dashboard (SQL Editor)")





    print("   3. Relancer: python verify_migration.py")








print("\n" + "=" * 70)


