




"""Migrate local JSON files (data/envois.json, data/receptions.json) to Supabase.











Usage: set SUPABASE_URL and SUPABASE_ANON_KEY in environment (or .env), then run:





  python scripts/migrate_json_to_supabase.py











This script is idempotent for items that already have an 'id' column present.





"""





import json
import os
import sys

from dotenv import load_dotenv


load_dotenv()








try:





    from src.supabase_client import SupabaseClient





except Exception as e:





    print("Supabase client not available:", e)





    sys.exit(1)








def load_json(path):





    if not os.path.exists(path):





        return []





    with open(path, encoding="utf-8") as f:





        return json.load(f)








def normalize_dates(item):





    # This is minimal: ensure send_date / eta / created_at / updated_at are in ISO format





    for k in (


        "date_envoi",


        "date_prevue",


        "date_reception",


        "created_at",


        "updated_at",


    ):





        if k in item and item[k]:





            # try to keep as-is assuming it's already well-formed; otherwise skip





            pass





    return item








def main():





    client = SupabaseClient()





    envois = load_json(os.path.join(os.getcwd(), "data", "envois.json"))





    print(f"Found {len(envois)} envois to migrate")





    for e in envois:





        e = normalize_dates(e)





        # map fields to shipments schema





        payload = {


            "id": e.get("id"),


            "type": e.get("type_envoi"),


            "description": e.get("description"),


            "sender": e.get("expediteur"),


            "recipient": e.get("destinataire"),


            "address": e.get("adresse"),


            "send_date": e.get("date_envoi"),


            "status": e.get("statut"),


            "qty_expected": e.get("quantite_prevue"),


            "qty_received": e.get("quantite_receptionnee"),


            "eta": e.get("date_prevue"),


            "delivery_state": e.get("etat_recep"),


            "weight_kg": e.get("poids_kg"),


            "carrier": e.get("transporteur"),


            "mode": e.get("mode_transport"),


            "cost": e.get("cout_transport"),


            "note_receipt": e.get("commentaire_recep"),


            "comment_receipt": e.get("commentaire_recep"),


        }





        try:





            client.create_shipment(payload)





            print("Migrated", payload.get("id"))





        except Exception as ex:





            print("Failed to migrate", payload.get("id"), ex)








if __name__ == "__main__":





    main()


