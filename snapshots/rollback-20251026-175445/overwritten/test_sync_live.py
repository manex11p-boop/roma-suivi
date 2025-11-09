




"""





Test d'intà©gration live Supabase - sans mocks.











Ce test:





1. Crà©e un envoi avec id=uuid4(), qte_prevue=50





2. Lit l'envoi via get_envoi() et và©rifie sa prà©sence





3. Mark received avec qte_recue=40





4. Relit et và©rifie: qte_recue=40, ecart=-10, statut="Action requise"





"""








import sys
from datetime import date
from pathlib import Path
from uuid import uuid4


# Ajouter le rà©pertoire parent au path





sys.path.insert(0, str(Path(__file__).parent.parent))








from src.sync_supabase import get_envoi, mark_received, upsert_envoi


print("=" * 70)





print("ðŸ§ª TEST SYNC SUPABASE LIVE - Intà©gration Complà¨te")





print("=" * 70)








# Variables de rapport





success_count = 0





fail_count = 0





test_results = []








def test_step(name: str, condition: bool, details: str = ""):


    """Enregistrer un rà©sultat de test."""





    global success_count, fail_count, test_results





    if condition:





        success_count += 1





        status = "œ… OK"





    else:





        fail_count += 1





        status = "Œ FAIL"





    test_results.append((status, name, details))





    print(f"{status} - {name} | {details}")








# Test 1: Crà©ation envoi





print("\n[1/4] Crà©ation envoi (qte_prevue=50)...")





test_id = str(uuid4())





test_payload = {


    "id": test_id,


    "type": "Test Live",


    "description": "Test intà©gration automatique",


    "expediteur": "Script Test Live",


    "destinataire": "Supabase Production",


    "date_envoi": date.today().isoformat(),


    "statut": "En transit",


    "qte_prevue": 50,


}








result_create = upsert_envoi(test_payload)





test_step(


    "Crà©ation envoi",


    result_create


    and hasattr(result_create, "data")


    and result_create.data


    and len(result_create.data) > 0


    and result_create.data[0].get("id") == test_id,


    f"ID={test_id[:8]}..., rows={len(result_create.data) if result_create and hasattr(result_create, 'data') and result_create.data else 0}",


)








if not (result_create and hasattr(result_create, "data") and result_create.data):





    print("\nŒ à‰chec crà©ation: Pas de donnà©es retournà©es")





    print("Arrêt des tests")





    sys.exit(1)








# Test 2: Lecture envoi crà©à©





print("\n[2/4] Lecture envoi depuis Supabase...")





result_read = get_envoi(test_id)





test_step(


    "Lecture envoi crà©à©",


    result_read and hasattr(result_read, "data") and result_read.data is not None,


    f"qte_prevue={result_read.data.get('qte_prevue') if result_read and hasattr(result_read, 'data') and result_read.data else 'N/A'}, "


    f"expediteur={result_read.data.get('expediteur') if result_read and hasattr(result_read, 'data') and result_read.data else 'N/A'}",


)








if not (result_read and hasattr(result_read, "data") and result_read.data):





    print("\nŒ Envoi introuvable: Pas de donnà©es retournà©es")





    print("Arrêt des tests")





    sys.exit(1)








# Và©rifier les donnà©es





envoi_data = result_read.data





test_step(


    "Và©rification qte_prevue",


    envoi_data.get("qte_prevue") == 50 or envoi_data.get("qte_prevue") == 50.0,


    f"Attendu: 50, Reà§u: {envoi_data.get('qte_prevue')}",


)








# Test 3: Mark received





print("\n[3/4] Mark received (qte_recue=40)...")





result_mark = mark_received(


    id=test_id,


    qte_recue=40,


    receptionnaire="Script Test Live",


    commentaire="Test automatique rà©ception live",


    date_reception=date.today().isoformat(),


)








expected_ecart = -10  # 40 - 50





expected_statut = "Action requise"  # Car qte_recue != qte_prevue








test_step(


    "Mark received",


    result_mark and hasattr(result_mark, "data") and result_mark.data,


    f"rows={len(result_mark.data) if result_mark and hasattr(result_mark, 'data') and result_mark.data else 0}",


)








if not (result_mark and hasattr(result_mark, "data") and result_mark.data):





    print("\nŒ Erreur mark_received: Pas de donnà©es retournà©es")





else:





    # Rà©cupà©rer les donnà©es retournà©es





    mark_data = result_mark.data[0] if result_mark.data else {}





    # Và©rifier les valeurs calculà©es retournà©es





    test_step(


        "Và©rification ecart retournà©",


        abs(mark_data.get("ecart", 0) - expected_ecart) < 0.001,


        f"Attendu: {expected_ecart}, Reà§u: {mark_data.get('ecart')}",


    )





    test_step(


        "Và©rification statut retournà©",


        mark_data.get("statut") == expected_statut,


        f"Attendu: '{expected_statut}', Reà§u: '{mark_data.get('statut')}'",


    )








# Test 4: Relecture pour và©rifier calculs persistà©s





print("\n[4/4] Relecture pour và©rifier calculs persistà©s...")





result_verify = get_envoi(test_id)








if result_verify and hasattr(result_verify, "data") and result_verify.data:





    envoi_final = result_verify.data





    test_step(


        "Và©rification qte_recue persistà©e",


        envoi_final.get("qte_recue") == 40 or envoi_final.get("qte_recue") == 40.0,


        f"Attendu: 40, Reà§u: {envoi_final.get('qte_recue')}",


    )





    test_step(


        "Và©rification ecart persistà©",


        abs((envoi_final.get("ecart") or 0) - expected_ecart) < 0.001,


        f"Attendu: {expected_ecart}, Reà§u: {envoi_final.get('ecart')}",


    )





    test_step(


        "Và©rification statut persistà©",


        envoi_final.get("statut") == expected_statut,


        f"Attendu: '{expected_statut}', Reà§u: '{envoi_final.get('statut')}'",


    )





    test_step(


        "Và©rification receptionnaire",


        envoi_final.get("receptionnaire") == "Script Test Live",


        f"Reà§u: {envoi_final.get('receptionnaire')}",


    )





else:





    test_step(


        "Relecture finale",


        False,


        "Erreur: Pas de donnà©es retournà©es",


    )








# Rà©sumà© final





print("\n" + "=" * 70)





print("ðŸ“Š Rà‰SUMà‰ DES TESTS")





print("=" * 70)








for status, name, details in test_results:





    print(f"  {status} - {name}")





    if details:





        print(f"       {details}")








print(f"\nTotal: {success_count} rà©ussis, {fail_count} à©chouà©s")





print(f"Envoi test ID: {test_id}")








# Code de sortie





if fail_count == 0:





    print("\nœ… TOUS LES TESTS PASSà‰S - Sync Supabase Live fonctionnelle!")





    sys.exit(0)





else:





    print(f"\nŒ {fail_count} TEST(S) à‰CHOUà‰(S)")





    sys.exit(1)


