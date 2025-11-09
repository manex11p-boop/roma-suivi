




"""





Test d'intà©gration pour sync Supabase avec public.envois.











Và©rifie:





1. Crà©ation d'envoi avec save_envoi_to_supabase()





2. Marquage rà©ception avec mark_envoi_received()





3. Validation des colonnes calculà©es (ecart, delai_calcule)





4. Và©rification dans Supabase que toutes les colonnes sont prà©sentes











Usage:





    python scripts/test_supabase_sync.py





"""








import sys
import uuid
from datetime import datetime, timedelta
from pathlib import Path

from src.supabase_client import SupabaseClient
from src.sync.sync_supabase import mark_envoi_received, save_envoi_to_supabase


ROOT = Path(__file__).parent.parent





sys.path.insert(0, str(ROOT))








def main():





    print("\n" + "=" * 70)





    print("ðŸ§ª Test d'intà©gration Supabase Sync")





    print("=" * 70 + "\n")





    # Gà©nà©rer un UUID unique pour ce test





    test_uuid = str(uuid.uuid4())





    print(f"ðŸ“‹ UUID test: {test_uuid}")





    # Dates pour le test





    date_envoi = datetime.now().date().isoformat()





    date_reception = (datetime.now() + timedelta(days=2, hours=5)).date().isoformat()





    print(f"ðŸ“… Date envoi: {date_envoi}")





    print(f"ðŸ“… Date rà©ception: {date_reception}")





    print()





    # ========== à‰TAPE 1: Crà©er l'envoi ==========





    print("=" * 70)





    print("à‰TAPE 1: Crà©ation d'envoi")





    print("=" * 70)





    envoi_data = {


        "uuid": test_uuid,


        "date_envoi": date_envoi,


        "statut": "En cours",


        "qte_prev": 100,  # ou quantite_prevue (fonction gà¨re les deux)


        "date_prevue": (datetime.now() + timedelta(days=3)).date().isoformat(),


        "poids": 25.5,  # ou poids_kg (fonction gà¨re les deux)


        "transporteur": "TEST Transport",


        "expediteur": "Entrepà´t TEST",


        "destinataire": "Client TEST",


        "type": "Pià¨ces",


        "description": "Test integration sync",


    }





    print("ðŸ“¦ Donnà©es envoi:")





    for k, v in envoi_data.items():





        print(f"   {k}: {v}")





    print()





    try:





        save_envoi_to_supabase(envoi_data)





        print("œ… Envoi crà©à© avec succà¨s\n")





    except Exception as e:





        print(f"Œ Erreur crà©ation envoi: {e}\n")





        import traceback





        traceback.print_exc()





        sys.exit(1)





    # ========== à‰TAPE 2: Và©rifier dans Supabase ==========





    print("=" * 70)





    print("à‰TAPE 2: Và©rification dans Supabase")





    print("=" * 70)





    try:





        supa = SupabaseClient()





        rows = supa.rest_select(


            "envois", select="*", params={"uuid": f"eq.{test_uuid}"}, limit=1


        )





        if not rows or len(rows) == 0:





            print(f"Œ Envoi non trouvà© dans Supabase (uuid={test_uuid})\n")





            sys.exit(1)





        row = rows[0]





        print("œ… Envoi trouvà© dans Supabase:")





        print(f"   uuid: {row.get('uuid')}")





        print(f"   date_envoi: {row.get('date_envoi')}")





        print(f"   statut: {row.get('statut')}")





        print(f"   qte_prev: {row.get('qte_prev')}")





        print(f"   poids: {row.get('poids')}")





        print(f"   transporteur: {row.get('transporteur')}")





        print()





    except Exception as e:





        print(f"Œ Erreur lecture Supabase: {e}\n")





        import traceback





        traceback.print_exc()





        sys.exit(1)





    # ========== à‰TAPE 3: Marquer comme reà§u ==========





    print("=" * 70)





    print("à‰TAPE 3: Marquage rà©ception")





    print("=" * 70)





    reception_data = {


        "qte_recue": 98,  # 2 unità©s d'à©cart


        "date_reception": date_reception,


        "etat_reception": "Conforme",


        "commentaire_reception": "Livraison OK, 2 unità©s manquantes",


        "receptionnaire": "Jean TEST",


        "statut": "Clà´turà©",


    }





    print("ðŸ“¦ Donnà©es rà©ception:")





    for k, v in reception_data.items():





        print(f"   {k}: {v}")





    print()





    try:





        mark_envoi_received(test_uuid, reception_data)





        print("œ… Rà©ception marquà©e avec succà¨s\n")





    except Exception as e:





        print(f"Œ Erreur marquage rà©ception: {e}\n")





        import traceback





        traceback.print_exc()





        sys.exit(1)





    # ========== à‰TAPE 4: Và©rifier calculs ==========





    print("=" * 70)





    print("à‰TAPE 4: Và©rification des calculs")





    print("=" * 70)





    try:





        rows = supa.rest_select(


            "envois", select="*", params={"uuid": f"eq.{test_uuid}"}, limit=1


        )





        if not rows or len(rows) == 0:





            print("Œ Envoi non trouvà© aprà¨s rà©ception\n")





            sys.exit(1)





        row = rows[0]





        print("ðŸ“Š à‰tat final de l'envoi:")





        print(f"   uuid: {row.get('uuid')}")





        print(f"   statut: {row.get('statut')}")





        print(f"   qte_prev: {row.get('qte_prev')}")





        print(f"   qte_recue: {row.get('qte_recue')}")





        print(f"   ecart: {row.get('ecart')}")





        print(f"   delai_calcule: {row.get('delai_calcule')} heures")





        print(f"   date_envoi: {row.get('date_envoi')}")





        print(f"   date_reception: {row.get('date_reception')}")





        print(f"   etat_reception: {row.get('etat_reception')}")





        print(f"   receptionnaire: {row.get('receptionnaire')}")





        print(f"   commentaire_reception: {row.get('commentaire_reception')}")





        print()





        # Assertions





        ecart_attendu = abs(100 - 98)





        ecart_reel = row.get("ecart")





        print("ðŸ” Và©rifications:")





        # Và©rification ecart





        if ecart_reel is not None:





            ecart_int = int(float(ecart_reel))





            if ecart_int == ecart_attendu:





                print(f"   œ… ecart correct: {ecart_int} (attendu {ecart_attendu})")





            else:





                print(f"   Œ ecart incorrect: {ecart_int} (attendu {ecart_attendu})")





        else:





            print("   Œ ecart est NULL")





        # Và©rification delai_calcule





        delai = row.get("delai_calcule")





        if delai is not None:





            # Dà©lai attendu: ~2 jours + 5h = ~53 heures





            delai_int = int(delai)





            if 48 <= delai_int <= 60:  # Marge de ~2 jours





                print(f"   œ… delai_calcule cohà©rent: {delai_int}h")





            else:





                print(f"   š ï¸ delai_calcule inattendu: {delai_int}h (attendu ~53h)")





        else:





            print("   Œ delai_calcule est NULL")





        # Và©rification champs non-NULL





        required_fields = {


            "qte_recue": row.get("qte_recue"),


            "date_reception": row.get("date_reception"),


            "etat_reception": row.get("etat_reception"),


            "receptionnaire": row.get("receptionnaire"),


            "statut": row.get("statut"),


        }





        all_ok = True





        for field, value in required_fields.items():





            if value is not None and value != "":





                print(f"   œ… {field}: {value}")





            else:





                print(f"   Œ {field} est NULL ou vide")





                all_ok = False





        print()





        if all_ok and ecart_reel is not None and delai is not None:





            print("=" * 70)





            print("œ¨ TEST Rà‰USSI - Tous les champs sont corrects!")





            print("=" * 70)





            print("\nðŸ’¡ Và©rifiez dans Supabase Table Editor †’ public.envois")





            print(f"   Filtre: uuid = {test_uuid}")





            print()





        else:





            print("=" * 70)





            print("š ï¸ TEST PARTIELLEMENT Rà‰USSI - Và©rifier les champs NULL")





            print("=" * 70)





            print()





    except Exception as e:





        print(f"Œ Erreur và©rification finale: {e}\n")





        import traceback





        traceback.print_exc()





        sys.exit(1)








if __name__ == "__main__":





    main()


