# -*- coding: utf-8 -*-
"""
Script de diagnostic complet Supabase.
VÃ©rifie: connexion, credentials, table, colonnes, RLS, write permissions.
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
    print("âš ï¸  python-dotenv non installÃ©, tentative sans .env...")

print("=" * 80)
print("DIAGNOSTIC SUPABASE - VÃ©rification complÃ¨te")
print("=" * 80)

# 1. Check environment variables
print("\n[1/6] VÃ©rification des variables d'environnement...")
url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_ANON_KEY")
datastore = os.getenv("ROMA_DATASTORE")

print(f"  SUPABASE_URL: {url[:50] + '...' if url else 'âŒ MANQUANT'}")
print(
    f"  SUPABASE_ANON_KEY: {'âœ“ DÃ©fini (' + key[:20] + '...)' if key else 'âŒ MANQUANT'}"
)
print(f"  ROMA_DATASTORE: {datastore or '(non dÃ©fini - utilisera auto-detect)'}")

if not url or not key:
    print("\nâŒ ERREUR CRITIQUE: Variables Supabase manquantes!")
    print("\nActions requises:")
    print("  1. CrÃ©er un fichier .env Ã  la racine du projet avec:")
    print("     SUPABASE_URL=https://your-project.supabase.co")
    print("     SUPABASE_ANON_KEY=eyJ...")
    print("  2. OU ajouter dans config/config.yaml:")
    print("     supabase:")
    print("       url: https://your-project.supabase.co")
    print("       anon_key: eyJ...")
    sys.exit(2)

# 2. Test Supabase client creation
print("\n[2/6] CrÃ©ation du client Supabase...")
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

    print("  âœ“ Client crÃ©Ã© avec succÃ¨s")
    if not use_sdk:
        print("  â„¹ï¸  Mode fallback (requests) activÃ©")
except Exception as e:
    print(f"  âŒ ERREUR lors de la crÃ©ation du client: {e}")
    print("\nVÃ©rifiez que 'supabase' est installÃ©: pip install supabase")
    sys.exit(3)

# 3. Check table existence and columns
print("\n[3/6] VÃ©rification de la table 'envois'...")
try:
    # Test minimal select using rest_select
    rows = client_wrapper.rest_select("envois", select="id,reference,statut", limit=1)
    print("  âœ“ Table 'envois' accessible")
    print(f"  âœ“ Nombre de lignes (sample): {len(rows)}")
except Exception as e:
    print(f"  âŒ ERREUR d'accÃ¨s Ã  la table: {e}")
    print("\nActions requises:")
    print("  1. VÃ©rifier que la table 'envois' existe dans Supabase")
    print("  2. VÃ©rifier les politiques RLS (Row Level Security)")
    print("  3. ExÃ©cuter la migration SQL fournie")
    sys.exit(4)

# 4. Check critical columns
print("\n[4/6] VÃ©rification des colonnes critiques...")
critical_cols = "id,reference,qte_prevue,qte_receptionnee,statut"
try:
    rows = client_wrapper.rest_select("envois", select=critical_cols, limit=1)
    print(f"  âœ“ Toutes les colonnes critiques existent: {critical_cols}")
except Exception as e:
    print(f"  âŒ ERREUR: Certaines colonnes manquent: {e}")
    print("\nActions requises:")
    print("  ExÃ©cuter dans Supabase SQL Editor:")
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
print("\n[5/6] Test d'Ã©criture (UPSERT)...")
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
        print("  âœ“ UPSERT rÃ©ussi")
        print(f"    ID gÃ©nÃ©rÃ©: {test_id}")
        print(f"    RÃ©fÃ©rence: {test_ref}")

        # 6. Test UPDATE
        print("\n[6/6] Test de mise Ã  jour (UPDATE)...")
        update_payload = {
            "qte_receptionnee": 1,
            "etat_reception": "Conforme",
            "date_reception": time.time(),
            "statut": "ClÃ´turÃ©",
        }

        update_result = client_wrapper.rest_update(
            "envois", update_payload, filter=f"id=eq.{test_id}"
        )

        if update_result and len(update_result) > 0:
            print("  âœ“ UPDATE rÃ©ussi")
            print(f"    Lignes modifiÃ©es: {len(update_result)}")

            # Verify the data
            verify = client_wrapper.rest_select(
                "envois", select="*", params={"id": f"eq.{test_id}"}, limit=1
            )
            if verify and len(verify) > 0:
                row = verify[0]
                print("\n  VÃ©rification finale:")
                print(f"    - qte_prevue: {row.get('qte_prevue')}")
                print(f"    - qte_receptionnee: {row.get('qte_receptionnee')}")
                print(f"    - etat_reception: {row.get('etat_reception')}")
                print(f"    - statut: {row.get('statut')}")
        else:
            print("  âš ï¸  UPDATE retournÃ© 0 lignes (possible problÃ¨me RLS)")
    else:
        print("  âš ï¸  UPSERT retournÃ© 0 lignes (possible problÃ¨me RLS)")
        raise Exception("UPSERT did not return data")

except Exception as e:
    print(f"  âŒ ERREUR d'Ã©criture: {e}")
    print("\nActions requises:")
    print("  ProblÃ¨me probable: RLS (Row Level Security) bloque les Ã©critures")
    print("  Solution temporaire pour tester - ExÃ©cuter dans Supabase SQL Editor:")
    print(
        """
    ALTER TABLE public.envois ENABLE ROW LEVEL SECURITY;
    
    -- Politique permissive pour les tests (Ã  affiner en production)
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
print("âœ… DIAGNOSTIC TERMINÃ‰ AVEC SUCCÃˆS")
print("=" * 80)
print("\nRÃ©sumÃ©:")
print("  âœ“ Connexion Supabase OK")
print("  âœ“ Table 'envois' accessible")
print("  âœ“ Colonnes critiques prÃ©sentes")
print("  âœ“ Permissions d'Ã©criture OK")
print("\nâž¡ï¸  Vous pouvez maintenant tester la synchronisation avec:")
print("    python scripts/test_supabase_sync.py")

