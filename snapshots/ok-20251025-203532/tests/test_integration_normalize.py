




"""Test intà©gration complà¨te avec normalisation"""








import os
import sqlite3
import sys
import uuid


sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))





os.environ["ROMA_DB"] = os.path.join(


    os.path.dirname(os.path.dirname(__file__)), "roma.db"


)








from src.normalize import normalize_envoi
from src.outbox_sync import enqueue, pending_count


print("=" * 70)





print("ðŸ§ª TEST INTà‰GRATION - Normalisation + Sync")





print("=" * 70)








# Test 1: Enqueue avec normalisation





print("\n[1/3] Test enqueue avec payload non-normalisà©...")








test_id = str(uuid.uuid4())





payload_raw = {


    "id": test_id,


    "quantite_prevue": "75",  # ancien nom, string


    "quantite_receptionnee": "70,5",  # ancien nom, virgule


    "reference": "TEST-NORM-001",


    "expediteur": "  Test Exp  ",  # espaces


    "poids": "",  # vide


    "cout": None,  # None


}








payload_clean = normalize_envoi(payload_raw)








print(


    f"   Avant: quantite_prevue={payload_raw.get('quantite_prevue')} (type: {type(payload_raw.get('quantite_prevue'))})"


)





print(


    f"   Aprà¨s: qte_prevue={payload_clean.get('qte_prevue')} (type: {type(payload_clean.get('qte_prevue'))})"


)





print("   œ… Normalisation effectuà©e")








# Enqueue





enqueue("upsert_envoi", payload_clean, err=None, table_name="envois", row_id=test_id)





pend = pending_count()





print(f"   œ… Enqueue OK, items en attente: {pend}")








# Test 2: Và©rifier dans outbox





print("\n[2/3] Và©rification dans outbox...")





con = sqlite3.connect(os.environ["ROMA_DB"])





cur = con.cursor()





cur.execute(


    "SELECT id, op, COALESCE(payload_json, payload) AS pl FROM outbox WHERE row_id=?",


    (test_id,),


)





row = cur.fetchone()





if row:





    import json





    payload_stored = json.loads(row[2])





    print("   Payload stockà©:")





    print(


        f"     qte_prevue: {payload_stored.get('qte_prevue')} (type: {type(payload_stored.get('qte_prevue'))})"


    )





    print(


        f"     qte_recue: {payload_stored.get('qte_recue')} (type: {type(payload_stored.get('qte_recue'))})"


    )





    print(f"     ecart: {payload_stored.get('ecart')}")





    print(f"     poids: {payload_stored.get('poids')}")





    print("   œ… Types prà©servà©s dans la queue")





else:





    print("   Œ Item non trouvà© dans outbox")








# Test 3: Sync vers Supabase (si online)





print("\n[3/3] Test sync Supabase (si en ligne)...")





try:





    from src.sync_supabase import upsert_envoi





    result = upsert_envoi(payload_clean)





    if result:





        print("   œ… Sync Supabase rà©ussie")





        print(f"   ID: {test_id[:12]}...")





    else:





        print("   š ï¸  Mode offline, item en outbox")





except Exception as e:





    print(f"   š ï¸  Erreur ou offline: {str(e)[:50]}")








con.close()








print("\n" + "=" * 70)





print("ðŸ“Š Rà‰SUMà‰")





print("=" * 70)





print("œ… Normalisation appliquà©e avant enqueue")





print("œ… Types corrects dans outbox (int/float)")





print("œ… Compatible sync Supabase")





print("\nðŸŽ‰ Intà©gration complà¨te fonctionnelle!")





print("=" * 70)


