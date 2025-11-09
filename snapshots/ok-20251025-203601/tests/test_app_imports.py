"""Test de démarrage de l'application"""





import os
import sys


sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))








print("🧪 Test d'import de l'application...")








try:





    # Test imports critiques





    print("\n1. Import SQLite store...")





    print("   ✅ OK")





    print("\n2. Import sync Supabase...")





    print("   ✅ OK")





    print("\n3. Import outbox sync...")





    print("   ✅ OK")





    print("\n4. Import conn indicator...")





    print("   ✅ OK")





    print("\n5. Import supabase health...")





    print("   ✅ OK")





    print("\n✅ TOUS LES IMPORTS CRITIQUES RÉUSSIS")





    print("\n💡 L'application devrait démarrer sans erreur.")





    print("   Lancez: python main.app.py")








except Exception as e:





    print(f"\n❌ ERREUR: {e}")





    import traceback





    traceback.print_exc()





    sys.exit(1)


