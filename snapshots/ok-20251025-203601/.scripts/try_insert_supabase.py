




import json
import os

from dotenv import load_dotenv


load_dotenv()





import sys


sys.path.insert(0, os.path.abspath(os.getcwd()))





from src.supabase_client import SupabaseClient


sc = SupabaseClient()





print("Using requests fallback:", getattr(sc, "_use_requests", False))





print("Health check:", sc.health_check())








# Minimal payload using French names (targeting table 'envois')





payload = {


    "type": "Pià¨ces",


    "description": "test-insert-copilot",


    "expediteur": "test-user",


    "destinataire": "dest-user",


    "adresse": "adresse test",


    "date_envoi": "2025-10-09 12:00:00",


    "statut": "En attente",


    "quantite_prevue": 1,


    "poids": 0.5,


    "transporteur": "test",


    "mode": "Route",


    "cout": 1.0,


}








try:





    # attempt using rest_insert on 'envois'





    res = sc.rest_insert("envois", payload, return_representation=True)





    print("Insert returned:", json.dumps(res, indent=2, ensure_ascii=False))





except Exception as e:





    print("Insert exception:", repr(e))





    # Also try on 'shipments' to compare





    try:





        res2 = sc.rest_insert("shipments", payload, return_representation=True)





        print(


            "Insert on shipments returned:",


            json.dumps(res2, indent=2, ensure_ascii=False),


        )





    except Exception as e2:





        print("Insert on shipments exception:", repr(e2))


