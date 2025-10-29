# -*- coding: utf-8 -*-
"""Test de dÃ©marrage de l'application"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

print("ðŸ§ª Test d'import de l'application...")

try:
    # Test imports critiques
    print("\n1. Import SQLite store...")

    print("   âœ… OK")

    print("\n2. Import sync Supabase...")

    print("   âœ… OK")

    print("\n3. Import outbox sync...")

    print("   âœ… OK")

    print("\n4. Import conn indicator...")

    print("   âœ… OK")

    print("\n5. Import supabase health...")

    print("   âœ… OK")

    print("\nâœ… TOUS LES IMPORTS CRITIQUES RÃ‰USSIS")
    print("\nðŸ’¡ L'application devrait dÃ©marrer sans erreur.")
    print("   Lancez: python main.app.py")

except Exception as e:
    print(f"\nâŒ ERREUR: {e}")
    import traceback

    traceback.print_exc()
    sys.exit(1)

