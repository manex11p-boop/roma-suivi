#!/usr/bin/env python3





"""





Test rapide de la synchronisation: crée un envoi et lance push/pull





"""





import pathlib
import sys


ROOT = pathlib.Path(__file__).resolve().parents[1]





sys.path.insert(0, str(ROOT))








import sqlite3

from src.config import db_file
from src.sync.online_sync import OnlineSync
from src.sync.sync_helpers import create_with_sync


def main():





    print("=" * 60)





    print("TEST DE SYNCHRONISATION")





    print("=" * 60)





    # 1. Créer un envoi de test





    print("\n1️⃣ Création d'un envoi de test...")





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





    # Vérifier synced=0





    c = conn.execute("SELECT synced, updated_at FROM envois WHERE id=?", (envoi_id,))





    r = c.fetchone()





    print(f"   ✅ Envoi créé: {envoi_id[:8]}...")





    print(f"   📍 synced={r[0]}, updated_at={r[1]:.2f}")





    # 2. Synchroniser





    print("\n2️⃣ Synchronisation (push + pull)...")





    try:





        sync = OnlineSync()





        result = sync.run_once()





        print(


            f"   ✅ Résultat: pushed={result.get('pushed', 0)}, pulled={result.get('pulled', 0)}"


        )





        # 3. Vérifier synced=1





        c = conn.execute("SELECT synced FROM envois WHERE id=?", (envoi_id,))





        synced_after = c.fetchone()[0]





        if synced_after == 1:





            print("   ✅ Envoi marqué comme synchronisé (synced=1)")





        else:





            print(f"   ⚠️  Envoi toujours non synchronisé (synced={synced_after})")





    except Exception as e:





        print(f"   ❌ Erreur: {e}")





        import traceback





        traceback.print_exc()





    finally:





        conn.close()





    print("\n" + "=" * 60)





    print("FIN DU TEST")





    print("=" * 60)





    print("\nVérifiez dans Supabase Table Editor → public.envois")





    print("L'envoi 'SYNC-AUTO-TEST' doit apparaître après refresh.")








if __name__ == "__main__":





    main()


