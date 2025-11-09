




"""Và©rifier le type SQL exact des colonnes dans Supabase"""








from src.supabase_client import get_client


client = get_client(service=True)








# Query system catalog pour obtenir les types





query = """





SELECT





    column_name,





    data_type,





    udt_name,





    is_nullable





FROM information_schema.columns





WHERE table_schema = 'public' AND table_name = 'envois'





ORDER BY ordinal_position;





"""








print("Exà©cution requête sur information_schema...")





try:





    # Use raw SQL via Supabase RPC or direct query





    # Malheureusement rest_select ne peut pas faire de query SQL arbitraire





    # On va essayer via l'API REST standard





    print("\nš ï¸  Cannot query information_schema via REST API directly.")





    print("Utilisons les mà©tadonnà©es des colonnes dà©tectà©es:\n")





    # Alternative: crà©er un envoi de test et voir quel champ pose problà¨me





    from src.sync.sync_supabase import upsert_envoi





    test_payload = {


        "id": "10554fda-8b0f-4f66-825a-5179d3a0b266",  # Existing


        "statut": "Test",


    }





    print(f"Test UPSERT minimal: {test_payload}")





    result = upsert_envoi(test_payload)





    print(f"Rà©sultat: {result}")








except Exception as e:





    print(f"Erreur: {e}")


