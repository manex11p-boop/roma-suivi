"""





Test rapide de synchronisation Supabase.











Tests:





1. Créer envoi (qte_prevue=50)





2. Lire sur Supabase pour vérifier





3. Mark received (qte_recue=40)





4. Relire et vérifier calculs (ecart=-10, statut='Action requise')





"""





import sys
import uuid
from datetime import date
from pathlib import Path


# Ajouter le répertoire parent au path





sys.path.insert(0, str(Path(__file__).parent.parent))








from src.supabase_client import get_client, healthcheck
from src.sync.sync_supabase import mark_envoi_received, save_envoi_to_supabase


print("=" * 70)





print("🧪 TEST SYNC SUPABASE - Complet")





print("=" * 70)








# Variables pour rapport





success_count = 0





fail_count = 0





test_results = []








def test_step(name: str, condition: bool, details: str = ""):


    """Helper pour tester et logger"""





    global success_count, fail_count





    if condition:





        success_count += 1





        status = "✅ OK"





        test_results.append(f"  ✅ {name}")





    else:





        fail_count += 1





        status = "❌ FAIL"





        test_results.append(f"  ❌ {name}")





    msg = f"{status} - {name}"





    if details:





        msg += f" | {details}"





    print(msg)





    return condition








# Test 0: Healthcheck





print("\n[0/4] Healthcheck Supabase...")





ok, latency, error = healthcheck(use_service_role=True)





test_step(


    "Healthcheck connexion",


    ok,


    f"Latence: {latency:.1f}ms" if ok else error,


)








if not ok:





    print("\n❌ Impossible de continuer sans connexion Supabase")





    sys.exit(1)








# Test 1: Création envoi





print("\n[1/4] Création envoi (qte_prevue=50)...")





test_id = str(uuid.uuid4())





test_payload = {


    "id": test_id,


    "type": "Test",


    "expediteur": "Script Test",


    "destinataire": "Supabase",


    "date_envoi": date.today().isoformat(),


    "statut": "En transit",


    "qte_prevue": 50,


    "description": "Test automatique sync",


}








try:





    save_envoi_to_supabase(test_payload)





    result = {"status": "OK", "id": test_payload.get("id")}





except Exception as e:





    result = {"status": "ERROR", "error": str(e)}








test_step(


    "Création envoi",


    result["status"] == "OK" and result.get("id"),


    f"ID={result.get('id')[:8]}..." if result.get("id") else result.get("error"),


)








if result["status"] != "OK":





    print("\n❌ Échec création, arrêt des tests")





    sys.exit(1)








test_id = result["id"]








# Test 2: Lecture pour vérifier





print("\n[2/4] Lecture envoi depuis Supabase...")





try:





    client = get_client(service=True)





    rows = client.rest_select(


        "envois",


        select="id,qte_prevue,statut,expediteur",


        params={"id": f"eq.{test_id}"},


        limit=1,


    )





    if rows and len(rows) > 0:





        row = rows[0]





        test_step(


            "Lecture envoi créé",


            row.get("qte_prevue") == 50 and row.get("expediteur") == "Script Test",


            f"qte_prevue={row.get('qte_prevue')}, expediteur={row.get('expediteur')}",


        )





    else:





        test_step("Lecture envoi créé", False, "Envoi introuvable")








except Exception as e:





    test_step("Lecture envoi créé", False, str(e))








# Test 3: Mark received





print("\n[3/4] Mark received (qte_recue=40)...")





try:





    from datetime import datetime





    mark_envoi_received(


        test_id,


        {


            "qte_recue": 40,


            "date_reception": datetime.now().isoformat(),


            "receptionnaire": "Test Script",


            "commentaire_reception": "Test automatique réception",


        },


    )





    result_recep = {"status": "OK"}





except Exception as e:





    result_recep = {"status": "ERROR", "error": str(e)}








expected_ecart = -10  # 40 - 50





expected_statut = "Action requise"  # Car qte_recue != qte_prevue








test_step(


    "Mark received",


    result_recep["status"] == "OK",


    (


        "Réception enregistrée"


        if result_recep["status"] == "OK"


        else result_recep.get("error")


    ),


)








if result_recep["status"] != "OK":





    print(f"   Erreur: {result_recep.get('error')}")








# Test 4: Relecture pour vérifier calculs





print("\n[4/4] Relecture pour vérifier calculs...")





try:





    rows = client.rest_select(


        "envois",


        select="id,qte_prevue,qte_recue,ecart,statut,receptionnaire",


        params={"id": f"eq.{test_id}"},


        limit=1,


    )





    if rows and len(rows) > 0:





        row = rows[0]





        qte_recue = row.get("qte_recue")





        ecart = row.get("ecart")





        statut = row.get("statut")





        receptionnaire = row.get("receptionnaire")





        test_step(


            "Vérification qte_recue",


            qte_recue == 40,


            f"Attendu: 40, Reçu: {qte_recue}",


        )





        test_step(


            "Vérification ecart",


            ecart == -10,


            f"Attendu: -10, Reçu: {ecart}",


        )





        test_step(


            "Vérification statut",


            statut == "Action requise",


            f"Attendu: 'Action requise', Reçu: '{statut}'",


        )





        test_step(


            "Vérification receptionnaire",


            receptionnaire == "Test Script",


            f"Reçu: {receptionnaire}",


        )





    else:





        test_step("Relecture envoi", False, "Envoi introuvable après mark_received")








except Exception as e:





    test_step("Relecture envoi", False, str(e))








# Résumé





print("\n" + "=" * 70)





print("📊 RÉSUMÉ DES TESTS")





print("=" * 70)





print("\n".join(test_results))





print()





print(f"Total: {success_count} réussis, {fail_count} échoués")





print(f"Latence connexion: {latency:.1f}ms")





print(f"Envoi test ID: {test_id}")








if fail_count == 0:





    print("\n✅ TOUS LES TESTS PASSÉS - Sync Supabase fonctionnelle!")





    sys.exit(0)





else:





    print(f"\n❌ {fail_count} TEST(S) ÉCHOUÉ(S)")





    sys.exit(1)


