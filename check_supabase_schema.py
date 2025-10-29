# -*- coding: utf-8 -*-
"""VÃ©rifier les types de colonnes dans Supabase"""

from src.supabase_client import get_client

client = get_client(service=True)

# RÃ©cupÃ©rer un envoi existant pour voir les types
print("RÃ©cupÃ©ration d'un envoi existant...")
result = client.rest_select("envois", select="*", limit=1)

if result and len(result) > 0:
    envoi = result[0]
    print("\nðŸ“‹ Colonnes et valeurs:")
    for key, value in envoi.items():
        print(f"  {key:25} = {repr(value):50} (type Python: {type(value).__name__})")
else:
    print("Aucun envoi trouvÃ©")

