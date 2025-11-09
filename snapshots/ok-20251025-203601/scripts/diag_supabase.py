




"""





Script de diagnostic complet Supabase.





Và©rifie: connexion, credentials, table, colonnes, RLS, write permissions.





"""








import os
import sys
import time
from pathlib import Path


# Add project root to path





sys.path.insert(0, str(Path(__file__).parent.parent))








# Load .env file





try:





    from dotenv import load_dotenv





    load_dotenv()





except ImportError:





    print("š ï¸  python-dotenv non installà©, tentative sans .env...")








print("=" * 80)





print("DIAGNOSTIC SUPABASE - Và©rification complà¨te")





print("=" * 80)








# 1. Check environment variables





print("\n[1/6] Và©rification des variables d'environnement...")





url = os.getenv("SUPABASE_URL")





key = os.getenv("SUPABASE_ANON_KEY")





datastore = os.getenv("ROMA_DATASTORE")








print(f"  SUPABASE_URL: {url[:50] + '...' if url else 'Œ MANQUANT'}")





print(


    f"  SUPABASE_ANON_KEY: {'œ“ Dà©fini (' + key[:20] + '...)' if key else 'Œ MANQUANT'}"


)





print(f"  ROMA_DATASTORE: {datastore or '(non dà©fini - utilisera auto-detect)'}")








if not url or not key:





    print("\nŒ ERREUR CRITIQUE: Variables Supabase manquantes!")





    print("\nActions requises:")





    print("  1. Crà©er un fichier .env à  la racine du projet avec:")





    print("     SUPABASE_URL=https://your-project.supabase.co")





    print("     SUPABASE_ANON_KEY=eyJ...")





    print("  2. OU ajouter dans config/config.yaml:")





    print("     supabase:")





    print("       url: https://your-project.supabase.co")





    print("       anon_key: eyJ...")





    sys.exit(2)








# 2. Test Supabase client creation





print("\n[2/6] Crà©ation du client Supabase...")





try:





    from src.supabase_client import SupabaseClient





    client_wrapper = SupabaseClient()





    # Get underlying client or requests session





    if hasattr(client_wrapper, "client"):





        client = client_wrapper.client





        use_sdk = True





    else:





        # Fallback mode with requests





        client = client_wrapper





        use_sdk = False





    print("  œ“ Client crà©à© avec succà¨s")





    if not use_sdk:





        print("  „¹ï¸  Mode fallback (requests) activà©")





except Exception as e:





    print(f"  Œ ERREUR lors de la crà©ation du client: {e}")





    print("\nVà©rifiez que 'supabase' est installà©: pip install supabase")





    sys.exit(3)








# 3. Check table existence and columns





print("\n[3/6] Và©rification de la table 'envois'...")





try:





    # Test minimal select using rest_select





    rows = client_wrapper.rest_select("envois", select="id,reference,statut", limit=1)





    print("  œ“ Table 'envois' accessible")





    print(f"  œ“ Nombre de lignes (sample): {len(rows)}")





except Exception as e:





    print(f"  Œ ERREUR d'accà¨s à  la table: {e}")





    print("\nActions requises:")





    print("  1. Và©rifier que la table 'envois' existe dans Supabase")





    print("  2. Và©rifier les politiques RLS (Row Level Security)")





    print("  3. Exà©cuter la migration SQL fournie")





    sys.exit(4)








# 4. Check critical columns





print("\n[4/6] Và©rification des colonnes critiques...")





critical_cols = "id,reference,qte_prevue,qte_receptionnee,statut"





try:





    rows = client_wrapper.rest_select("envois", select=critical_cols, limit=1)





    print(f"  œ“ Toutes les colonnes critiques existent: {critical_cols}")





except Exception as e:





    print(f"  Œ ERREUR: Certaines colonnes manquent: {e}")





    print("\nActions requises:")





    print("  Exà©cuter dans Supabase SQL Editor:")





    print(


        """





    ALTER TABLE public.envois





      ADD COLUMN IF NOT EXISTS reference text,





      ADD COLUMN IF NOT EXISTS qte_prevue numeric,





      ADD COLUMN IF NOT EXISTS qte_receptionnee numeric,





      ADD COLUMN IF NOT EXISTS cout numeric,





      ADD COLUMN IF NOT EXISTS poids_kg numeric;





    """


    )





    sys.exit(5)








# 5. Test INSERT/UPSERT





print("\n[5/6] Test d'à©criture (UPSERT)...")





try:





    now = time.time()





    test_ref = f"DIAG-{int(now)}"





    payload = {


        "reference": test_ref,


        "type": "Colis",


        "statut": "En transit",


        "qte_prevue": 1,


        "date_envoi": now,


    }





    upsert_result = client_wrapper.rest_upsert("envois", payload, on_conflict="id")





    if upsert_result and len(upsert_result) > 0:





        test_id = upsert_result[0].get("id")





        print("  œ“ UPSERT rà©ussi")





        print(f"    ID gà©nà©rà©: {test_id}")





        print(f"    Rà©fà©rence: {test_ref}")





        # 6. Test UPDATE





        print("\n[6/6] Test de mise à  jour (UPDATE)...")





        update_payload = {


            "qte_receptionnee": 1,


            "etat_reception": "Conforme",


            "date_reception": time.time(),


            "statut": "Clà´turà©",


        }





        update_result = client_wrapper.rest_update(


            "envois", update_payload, filter=f"id=eq.{test_id}"


        )





        if update_result and len(update_result) > 0:





            print("  œ“ UPDATE rà©ussi")





            print(f"    Lignes modifià©es: {len(update_result)}")





            # Verify the data





            verify = client_wrapper.rest_select(


                "envois", select="*", params={"id": f"eq.{test_id}"}, limit=1


            )





            if verify and len(verify) > 0:





                row = verify[0]





                print("\n  Và©rification finale:")





                print(f"    - qte_prevue: {row.get('qte_prevue')}")





                print(f"    - qte_receptionnee: {row.get('qte_receptionnee')}")





                print(f"    - etat_reception: {row.get('etat_reception')}")





                print(f"    - statut: {row.get('statut')}")





        else:





            print("  š ï¸  UPDATE retournà© 0 lignes (possible problà¨me RLS)")





    else:





        print("  š ï¸  UPSERT retournà© 0 lignes (possible problà¨me RLS)")





        raise Exception("UPSERT did not return data")








except Exception as e:





    print(f"  Œ ERREUR d'à©criture: {e}")





    print("\nActions requises:")





    print("  Problà¨me probable: RLS (Row Level Security) bloque les à©critures")





    print("  Solution temporaire pour tester - Exà©cuter dans Supabase SQL Editor:")





    print(


        """





    ALTER TABLE public.envois ENABLE ROW LEVEL SECURITY;











    -- Politique permissive pour les tests (à  affiner en production)





    DROP POLICY IF EXISTS envois_select_all ON public.envois;





    DROP POLICY IF EXISTS envois_insert_all ON public.envois;





    DROP POLICY IF EXISTS envois_update_all ON public.envois;











    CREATE POLICY envois_select_all ON public.envois FOR SELECT TO anon USING (true);





    CREATE POLICY envois_insert_all ON public.envois FOR INSERT TO anon WITH CHECK (true);





    CREATE POLICY envois_update_all ON public.envois FOR UPDATE TO anon USING (true) WITH CHECK (true);





    """


    )





    sys.exit(6)








print("\n" + "=" * 80)





print("œ… DIAGNOSTIC TERMINà‰ AVEC SUCCàˆS")





print("=" * 80)





print("\nRà©sumà©:")





print("  œ“ Connexion Supabase OK")





print("  œ“ Table 'envois' accessible")





print("  œ“ Colonnes critiques prà©sentes")





print("  œ“ Permissions d'à©criture OK")





print("\nž¡ï¸  Vous pouvez maintenant tester la synchronisation avec:")





print("    python scripts/test_supabase_sync.py")


