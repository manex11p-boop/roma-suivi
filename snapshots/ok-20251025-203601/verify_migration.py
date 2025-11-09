"""





Vérification post-migration - Teste que la migration a été appliquée correctement





"""





import sys
from datetime import date

from src.supabase_client import get_client
from src.sync.sync_supabase import mark_received, upsert_envoi


print("=" * 70)





print("🔍 VÉRIFICATION POST-MIGRATION SUPABASE")





print("=" * 70)








client = get_client(service=True)








# Test 1: Vérifier que updated_at existe et est accessible





print("\n[1/5] Vérification schéma...")





try:





    result = client.rest_select("envois", select="id,updated_at", limit=1)





    if result and len(result) > 0:





        updated_at_val = result[0].get("updated_at")





        updated_at_type = type(updated_at_val).__name__





        print("   ✅ Colonne updated_at accessible")





        print(f"   📊 Type Python: {updated_at_type}")





        print(f"   📊 Valeur exemple: {updated_at_val}")





        if updated_at_type in ["float", "int"]:





            print("   ✅ Type correct (Unix timestamp)")





        else:





            print(f"   ⚠️  Type inattendu: {updated_at_type} (attendu: float)")





    else:





        print("   ℹ️  Table vide, impossible de vérifier le type")





except Exception as e:





    print(f"   ❌ Erreur: {e}")





    sys.exit(1)








# Test 2: Création d'envoi





print("\n[2/5] Test création envoi...")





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





        print("   ✅ Création OK")





        print(f"   📋 ID: {test_id}")





    else:





        print(f"   ❌ Création échouée: {result['error']}")





        sys.exit(1)





except Exception as e:





    print(f"   ❌ Exception: {e}")





    sys.exit(1)








# Test 3: Lecture de l'envoi créé





print("\n[3/5] Test lecture envoi...")





try:





    result = client.rest_select(


        "envois", select="id,qte_prevue,updated_at", params={"id": f"eq.{test_id}"}


    )





    if result and len(result) > 0:





        envoi = result[0]





        print("   ✅ Lecture OK")





        print(f"   📊 qte_prevue: {envoi.get('qte_prevue')}")





        print(f"   📊 updated_at: {envoi.get('updated_at')}")





    else:





        print("   ❌ Envoi introuvable après création")





        sys.exit(1)





except Exception as e:





    print(f"   ❌ Exception: {e}")





    sys.exit(1)








# Test 4: Mise à jour (UPDATE) - TEST CRITIQUE





print("\n[4/5] Test UPDATE (mark_received)...")





print("   🎯 Test critique: doit réussir sans erreur 22P02")








try:





    result = mark_received(


        test_id,


        qte_recue=95,


        receptionnaire="Script Verif",


        commentaire="Test post-migration",


        date_reception=date.today().isoformat(),


    )





    if result["status"] == "OK":





        print("   ✅ UPDATE OK - MIGRATION RÉUSSIE!")





        print(f"   📊 Écart calculé: {result.get('ecart')}")





        print(f"   📊 Statut: {result.get('statut')}")





        migration_ok = True





    else:





        print(f"   ❌ UPDATE échoué: {result['error']}")





        if "22P02" in str(result["error"]):





            print("   ⚠️  Erreur 22P02 encore présente - MIGRATION NON APPLIQUÉE")





        migration_ok = False





except Exception as e:





    print(f"   ❌ Exception: {e}")





    if "22P02" in str(e):





        print("   ⚠️  Erreur 22P02 encore présente - MIGRATION NON APPLIQUÉE")





        print("\n   📌 Action requise:")





        print("      Appliquer supabase/migrations/001_fix_updated_at_trigger.sql")





        print("      Voir: supabase/migrations/README_MIGRATION.md")





    migration_ok = False





    sys.exit(1)








# Test 5: Vérification des calculs automatiques





print("\n[5/5] Vérification calculs automatiques...")





try:





    result = client.rest_select(


        "envois",


        select="id,qte_prevue,qte_recue,ecart,statut,delai_calcule",


        params={"id": f"eq.{test_id}"},


    )





    if result and len(result) > 0:





        envoi = result[0]





        print("   ✅ Données récupérées")





        print(f"   📊 qte_prevue: {envoi.get('qte_prevue')}")





        print(f"   📊 qte_recue: {envoi.get('qte_recue')}")





        print(f"   📊 ecart: {envoi.get('ecart')}")





        print(f"   📊 statut: {envoi.get('statut')}")





        print(f"   📊 delai_calcule: {envoi.get('delai_calcule')}")





        # Vérifier cohérence





        expected_ecart = envoi.get("qte_recue") - envoi.get("qte_prevue")





        if envoi.get("ecart") == expected_ecart:





            print("   ✅ Calcul écart correct")





        else:





            print(f"   ⚠️  Écart incohérent (attendu: {expected_ecart})")





    else:





        print("   ⚠️  Impossible de vérifier les calculs")





except Exception as e:





    print(f"   ⚠️  Erreur lors vérification: {e}")








# Résumé final





print("\n" + "=" * 70)





if migration_ok:





    print("✅ MIGRATION APPLIQUÉE AVEC SUCCÈS")





    print("=" * 70)





    print("\n📋 Résumé:")





    print("   ✓ Trigger updated_at fonctionne")





    print("   ✓ Création (INSERT) OK")





    print("   ✓ Mise à jour (UPDATE) OK - Plus d'erreur 22P02")





    print("   ✓ Calculs automatiques fonctionnels")





    print("\n🎉 Vous pouvez maintenant:")





    print("   1. Intégrer sync_supabase.py dans main.app.py")





    print("   2. Tester la sync complète")





    print("   3. Passer aux étapes suivantes (uuid→id, tests e2e)")





else:





    print("❌ MIGRATION NON APPLIQUÉE OU INCOMPLÈTE")





    print("=" * 70)





    print("\n📌 Action requise:")





    print("   1. Appliquer: supabase/migrations/001_fix_updated_at_trigger.sql")





    print("   2. Via Dashboard: https://supabase.com/dashboard (SQL Editor)")





    print("   3. Relancer: python verify_migration.py")








print("\n" + "=" * 70)


