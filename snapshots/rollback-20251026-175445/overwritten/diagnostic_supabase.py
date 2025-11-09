




from src.supabase_client import get_client


REQ_COLS = {


    "reference": "text",


    "type": "text",


    "description": "text",


    "expediteur": "text",


    "destinataire": "text",


    "adresse": "text",


    "date_envoi": "timestamptz",


    "statut": "text",


    "qte_prevue": "int4",


    "qte_recue": "int4",


    "ecart": "int4",


    "poids_kg": "float4",


    "transporteur": "text",


    "mode": "text",


    "cout_transport": "float4",


    "created_at": "timestamptz",


    "updated_at": "timestamptz",


}








def diagnose_supabase_schema():


    """Se connecte à  Supabase et và©rifie le schà©ma de la table 'envois'."""





    sb = get_client(is_service_key=True)





    if not sb:





        return





    # meta = (





    #     sb.table("envois")





    #     .select("*", count="exact")





    #     .limit(1)





    #     .execute()





    #     .model_dump_json(indent=2)





    # )





    # cols = sb.table("envois").select("*").limit(1).execute().model or []





    try:





        # Tenter une opà©ration simple pour và©rifier la connexion et les RLS





        sb.table("envois").select("id").limit(1).execute()





    except Exception as e:





        print(f"Erreur lors de la và©rification de la table 'envois' : {e}")





        return





    print("OK: table envois accessible")








if __name__ == "__main__":





    diagnose_supabase_schema()


