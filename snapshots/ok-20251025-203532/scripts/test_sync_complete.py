




#!/usr/bin/env python3





"""





Test rapide de la synchronisation: crà©e un envoi et lance push/pull





"""





import pathlib
import sqlite3
import sys

from src.config import db_file
from src.sync.online_sync import OnlineSync
from src.sync.sync_helpers import create_with_sync


ROOT = pathlib.Path(__file__).resolve().parents[1]





sys.path.insert(0, str(ROOT))








def main():





    print("=" * 60)





    print("TEST DE SYNCHRONISATION")





    print("=" * 60)





    # 1. Crà©er un envoi de test





    print("\n1ï¸ƒ£ Crà©ation d'un envoi de test...")





    conn = sqlite3.connect(str(db_file()))





    envoi_id = create_with_sync(


        conn,


        {


            "reference": "SYNC-AUTO-TEST",


            "type": "Colis",


            "expediteur": "TestScript",


            "destinataire": "Supabase",


            "statut": "En transit",


            "date_envoi": "2025-10-22",


            "description": "Test automatique de synchronisation",


        },


    )





    conn.commit()





    # Và©rifier synced=0





    c = conn.execute("SELECT synced, updated_at FROM envois WHERE id=?", (envoi_id,))





    r = c.fetchone()





    print(f"   œ… Envoi crà©à©: {envoi_id[:8]}...")





    print(f"   ðŸ“ synced={r[0]}, updated_at={r[1]:.2f}")





    # 2. Synchroniser





    print("\n2ï¸ƒ£ Synchronisation (push + pull)...")





    try:





        sync = OnlineSync()





        result = sync.run_once()





        print(


            f"   œ… Rà©sultat: pushed={result.get('pushed', 0)}, pulled={result.get('pulled', 0)}"


        )





        # 3. Và©rifier synced=1





        c = conn.execute("SELECT synced FROM envois WHERE id=?", (envoi_id,))





        synced_after = c.fetchone()[0]





        if synced_after == 1:





            print("   œ… Envoi marquà© comme synchronisà© (synced=1)")





        else:





            print(f"   š ï¸  Envoi toujours non synchronisà© (synced={synced_after})")





    except Exception as e:





        print(f"   Œ Erreur: {e}")





        import traceback





        traceback.print_exc()





    finally:





        conn.close()





    print("\n" + "=" * 60)





    print("FIN DU TEST")





    print("=" * 60)





    print("\nVà©rifiez dans Supabase Table Editor †’ public.envois")





    print("L'envoi 'SYNC-AUTO-TEST' doit apparaà®tre aprà¨s refresh.")








if __name__ == "__main__":





    main()


