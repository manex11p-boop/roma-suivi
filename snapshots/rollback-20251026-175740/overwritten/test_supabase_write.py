"""





Test d'écriture bout-à-bout vers Supabase avec normalisation.





Valide que les colonnes critiques sont correctement typées et acceptées.





"""





import time
import uuid

from src.sync_supabase import get_envoi, upsert_envoi


print("=" * 80)





print("TEST D'ÉCRITURE SUPABASE - Validation des colonnes")





print("=" * 80)








# 1. Créer un payload avec tous les types de données





test_id = str(uuid.uuid4())





reference = f"TEST-AUDIT-{int(time.time())}"








payload = {


    "id": test_id,


    "reference": reference,


    # Colonnes numériques critiques (avec différents formats)


    "qte_prevue": "100",  # String → devrait être converti en int


    "qte_recue": "85,5",  # Comma decimal → devrait être converti en int (85)


    "poids_kg": "25,7",  # Mapping vers 'poids' + comma → float


    "cout_transport": 450.50,  # Mapping vers 'cout'


    # Colonnes texte


    "expediteur": "  Expéditeur Test  ",  # Espaces à trimmer


    "destinataire": "Destinataire Test",


    "statut": "En cours",


    "type": "Colis",


    "transporteur": "DHL",


    "mode": "Express",


    # Dates


    "date_envoi": "2025-01-15",


    # Optionnel


    "commentaire_reception": None,


}








print("\n1️⃣  Payload AVANT normalisation:")





print(


    f"   qte_prevue: {payload.get('qte_prevue')} (type: {type(payload.get('qte_prevue')).__name__})"


)





print(


    f"   qte_recue: {payload.get('qte_recue')} (type: {type(payload.get('qte_recue')).__name__})"


)





print(


    f"   poids_kg: {payload.get('poids_kg')} (type: {type(payload.get('poids_kg')).__name__})"


)





print(


    f"   cout_transport: {payload.get('cout_transport')} (type: {type(payload.get('cout_transport')).__name__})"


)








# 2. Upsert (qui normalise automatiquement)





print("\n2️⃣  Envoi vers Supabase...")





success = upsert_envoi(payload)








if not success:





    print("❌ Échec de l'upsert - probablement en outbox")





    print("   Vérifiez la connectivité Supabase et les politiques RLS")





    exit(1)








print(f"✅ Upsert réussi - ID: {test_id[:12]}...")








# 3. Vérifier par re-lecture





print("\n3️⃣  Vérification par re-lecture...")





time.sleep(0.5)  # Petite pause pour la réplication








result = get_envoi(test_id)








if result and hasattr(result, "data") and result.data:





    envoi = result.data





    print("\n📦 Envoi récupéré de Supabase:")





    print("=" * 80)





    print(f"  ID: {envoi.get('id', 'N/A')[:12]}...")





    print(f"  Reference: {envoi.get('reference', 'N/A')}")





    print(


        f"  qte_prevue: {envoi.get('qte_prevue')} (type: {type(envoi.get('qte_prevue')).__name__})"


    )





    print(


        f"  qte_recue: {envoi.get('qte_recue')} (type: {type(envoi.get('qte_recue')).__name__})"


    )





    print(f"  ecart: {envoi.get('ecart')} (type: {type(envoi.get('ecart')).__name__})")





    print(f"  poids: {envoi.get('poids')} (type: {type(envoi.get('poids')).__name__})")





    print(f"  cout: {envoi.get('cout')} (type: {type(envoi.get('cout')).__name__})")





    print(f"  expediteur: '{envoi.get('expediteur')}' (trimmed)")





    print(f"  statut: {envoi.get('statut')}")





    # 4. Validations





    print("\n4️⃣  Validations:")





    checks = []





    # Vérifier types





    checks.append(("qte_prevue is int", isinstance(envoi.get("qte_prevue"), int)))





    checks.append(("qte_recue is int", isinstance(envoi.get("qte_recue"), int)))





    checks.append(("ecart is int", isinstance(envoi.get("ecart"), int)))





    checks.append(("poids is float", isinstance(envoi.get("poids"), (int, float))))





    checks.append(("cout is float", isinstance(envoi.get("cout"), (int, float))))





    # Vérifier valeurs





    checks.append(("qte_prevue == 100", envoi.get("qte_prevue") == 100))





    checks.append(("qte_recue == 85", envoi.get("qte_recue") == 85))  # 85,5 → 85





    checks.append(("ecart == -15", envoi.get("ecart") == -15))  # 85 - 100





    checks.append(("poids ~= 25.7", abs(envoi.get("poids", 0) - 25.7) < 0.1))





    checks.append(("cout == 450.50", envoi.get("cout") == 450.50))





    # Vérifier trimming





    checks.append(("expediteur trimmed", envoi.get("expediteur") == "Expéditeur Test"))





    all_pass = True





    for check_name, result in checks:





        status = "✅" if result else "❌"





        print(f"  {status} {check_name}")





        if not result:





            all_pass = False





    print("\n" + "=" * 80)





    if all_pass:





        print("✅ TOUS LES TESTS PASSENT - Écriture Supabase OK!")





        print("   Les colonnes sont correctement typées et acceptées.")





    else:





        print("❌ CERTAINS TESTS ONT ÉCHOUÉ")





        print("   Vérifiez les politiques RLS et les types de colonnes Supabase")





else:





    print("❌ Envoi non trouvé après insertion")





    print("   Problème possible:")





    print("   - Politiques RLS bloquent la lecture")





    print("   - ID non retourné par l'insert")





    print("   - Délai de réplication")








print("\n" + "=" * 80)





print("FIN DU TEST")





print("=" * 80)


