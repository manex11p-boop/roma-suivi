




"""





Script de test rapide pour valider la synchronisation avec envois_vue.











Usage:





    python scripts/sync_smoke.py











Và©rifie:





- Push (synced=0 †’ Supabase)





- Pull (envois_vue †’ local)





- Affiche compteurs push/pull





"""








import sys
from pathlib import Path

from src.sync.online_sync import OnlineSync


# Ajouter le rà©pertoire racine au path





ROOT = Path(__file__).parent.parent





sys.path.insert(0, str(ROOT))








def main():


    """Test de synchronisation unique (run_once)."""





    print("\n" + "=" * 60)





    print("ðŸ”„ Test de synchronisation avec envois_vue")





    print("=" * 60 + "\n")





    # Instancier OnlineSync (interval=0 dà©sactive le thread auto)





    sync = OnlineSync(interval=0)





    print("ðŸ“¡ Lancement de run_once() (push + pull)...")





    try:





        result = sync.run_once()





        print("\nœ… Synchronisation terminà©e:")





        print(f"   - Push: {result['pushed']} envoi(s)")





        print(f"   - Pull: {result['pulled']} envoi(s)")





        print()





    except Exception as e:





        print(f"\nŒ Erreur de synchronisation: {e}")





        import traceback





        traceback.print_exc()





        sys.exit(1)





    print("=" * 60)





    print("œ¨ Test terminà© avec succà¨s!")





    print("=" * 60 + "\n")








if __name__ == "__main__":





    main()


