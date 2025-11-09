




from models import EnvoiPayload
from supabase_client import get_client


def upsert_envoi(payload: EnvoiPayload):





    data = payload.to_dict()





    # on_conflict using 'reference' as requested





    return get_client().table("envois").upsert(data, on_conflict="reference").execute()








# sync/envois_sync.py





from datetime import datetime

from models import EnvoiPayload


def upsert_envoi(envoi_data: EnvoiPayload) -> dict:


    """





    Effectue un "upsert" (insert or update) d'un envoi dans la table 'envois' de Supabase.











    Args:





        envoi_data: Un objet EnvoiPayload contenant les données à envoyer.











    Returns:





        Un dictionnaire avec le statut de l'opération.





    """





    client = get_client()





    if not client:





        return {"status": "error", "message": "Client Supabase non initialisé."}





    # Mettre à jour le champ last_synced_at avant l'envoi





    envoi_data.last_synced_at = datetime.now().isoformat()





    data_to_upsert = envoi_data.to_dict()





    try:





        # 'upsert' est la méthode standard pour insérer ou mettre à jour





        # 'on_conflict' spécifie la colonne de conflit (clé primaire)





        response = (


            client.table("envois")


            .upsert(data_to_upsert, on_conflict="envoi_id")


            .execute()


        )





        # La réponse de Supabase contient les données insérées/mises à jour





        if response.data:





            print(f"Successfully upserted envoi_id: {envoi_data.envoi_id}")





            return {"status": "success", "data": response.data}





        # Gérer les erreurs potentielles retournées par l'API





        elif hasattr(response, "error") and response.error:





            print(


                f"Error upserting envoi_id {envoi_data.envoi_id}: {response.error.message}"


            )





            return {"status": "error", "message": response.error.message}





        else:





            # Cas inattendu





            return {"status": "error", "message": "Unknown error during upsert."}





    except Exception as e:





        print(f"An exception occurred during upsert: {e}")





        return {"status": "error", "message": str(e)}








if __name__ == "__main__":





    # --- Test de la fonction upsert_envoi ---





    print("--- Running Test for upsert_envoi ---")





    # 1. Créer une instance de EnvoiPayload pour le test





    # Assurez-vous que les variables d'environnement sont chargées





    from dotenv import load_dotenv





    load_dotenv()





    test_envoi = EnvoiPayload(


        envoi_id=f"TEST-SYNC-{datetime.now().strftime('%Y%m%d%H%M%S')}",


        site_code="SITEA",


        created_at=datetime.now().isoformat(),


        statut="En attente de synchro",


        destinataire="Destinataire Test",


        type_envoi="Test",


        date_statut=datetime.now().isoformat(),


        poids_kg=1.0,


    )





    print(f"Attempting to upsert: {test_envoi.to_dict()}")





    # 2. Appeler la fonction d'upsert





    result = upsert_envoi(test_envoi)





    # 3. Afficher le résultat





    print("\n--- Upsert Result ---")





    print(result)





    if result["status"] == "success":





        print("\n✅ Test passed: Envoi upserted successfully.")





    else:





        print("\n❌ Test failed.")





        print("Please check your .env file for SUPABASE_URL and SUPABASE_ANON_KEY.")





        print(


            "Also, ensure the 'envois' table exists in your Supabase project with 'envoi_id' as the primary key."


        )


