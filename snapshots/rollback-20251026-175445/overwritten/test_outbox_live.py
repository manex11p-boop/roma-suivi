




"""Test que l'outbox fonctionne avec l'application rà©elle"""








import os
import sys


# Configurer le chemin





sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))





os.environ["ROMA_DB"] = os.path.join(


    os.path.dirname(os.path.dirname(__file__)), "roma.db"


)








import uuid

from src.outbox_sync import _ensure_outbox_columns, enqueue, pending_count
from src.sync_supabase import upsert_envoi


print("=" * 70)





print("ðŸ§ª TEST OUTBOX LIVE - Application rà©elle")





print("=" * 70)








# 1. Và©rifier que les colonnes sont correctes





print("\n[1/3] Và©rification des colonnes...")





cols = _ensure_outbox_columns()





print(f"   Colonnes disponibles: {sorted(cols)}")





has_both = "payload_json" in cols and "payload" in cols





print(


    f"   {'œ…' if has_both else 'Œ'} Les deux colonnes payload existent: {has_both}"


)








# 2. Tester enqueue avec un payload rà©el





print("\n[2/3] Test d'enqueue...")





test_id = str(uuid.uuid4())





test_payload = {


    "id": test_id,


    "reference": "TEST-LIVE-001",


    "expediteur": "Test Expediteur",


    "destinataire": "Test Destinataire",


    "quantite_prevue": 100.0,


}








try:





    enqueue("upsert_envoi", test_payload, err=None, table_name="envois", row_id=test_id)





    print("   œ… Enqueue rà©ussi")





    pend = pending_count()





    print(f"   Items en attente: {pend}")





except Exception as e:





    print(f"   Œ Erreur enqueue: {e}")





    import traceback





    traceback.print_exc()








# 3. Tester l'upsert direct (si online)





print("\n[3/3] Test upsert Supabase (si en ligne)...")





try:





    upsert_envoi(test_payload)





    print(f"   œ… Upsert rà©ussi - Envoi crà©à©: {test_id[:12]}...")





    pend_after = pending_count()





    print(f"   Items en attente aprà¨s: {pend_after}")





except Exception as e:





    print(f"   š ï¸  Mode offline ou erreur: {str(e)[:100]}")








print("\n" + "=" * 70)





print("ðŸ“Š Rà‰SUMà‰")





print("=" * 70)





print(f"Test ID: {test_id}")





print(f"Items finaux en outbox: {pending_count()}")





print("\nœ… Si aucune erreur ci-dessus, le systà¨me fonctionne!")





print("=" * 70)


