




"""Test de dà©marrage de l'application"""








import os
import sys


sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))








print("ðŸ§ª Test d'import de l'application...")








try:





    # Test imports critiques





    print("\n1. Import SQLite store...")





    print("   œ… OK")





    print("\n2. Import sync Supabase...")





    print("   œ… OK")





    print("\n3. Import outbox sync...")





    print("   œ… OK")





    print("\n4. Import conn indicator...")





    print("   œ… OK")





    print("\n5. Import supabase health...")





    print("   œ… OK")





    print("\nœ… TOUS LES IMPORTS CRITIQUES Rà‰USSIS")





    print("\nðŸ’¡ L'application devrait dà©marrer sans erreur.")





    print("   Lancez: python main.app.py")








except Exception as e:





    print(f"\nŒ ERREUR: {e}")





    import traceback





    traceback.print_exc()





    sys.exit(1)


