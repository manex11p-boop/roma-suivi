




"""Test sans delai_calcule"""








from src.sync.sync_supabase import upsert_envoi


# Crà©ation





payload = {


    "type": "Test",


    "expediteur": "A",


    "destinataire": "B",


    "date_envoi": "2025-10-22",


    "qte_prevue": 50,


}








result = upsert_envoi(payload)





print(f"Crà©ation: {result}")








if result["status"] == "OK":





    test_id = result["id"]





    # Rà©ception SANS delai_calcule





    print("\nœ… Test mark_received SANS delai_calcule...")





    # Appeler upsert_envoi directement au lieu de mark_received





    update_payload = {


        "id": test_id,


        "qte_recue": 40.0,


        "receptionnaire": "Test",


        "date_reception": "2025-10-22",


        "statut": "Test",


    }





    result2 = upsert_envoi(update_payload)





    print(f"Rà©sultat: {result2}")


