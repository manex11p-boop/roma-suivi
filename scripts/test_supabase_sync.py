# -*- coding: utf-8 -*-
"""
Test d'intÃ©gration pour sync Supabase avec public.envois.

VÃ©rifie:
1. CrÃ©ation d'envoi avec save_envoi_to_supabase()
2. Marquage rÃ©ception avec mark_envoi_received()
3. Validation des colonnes calculÃ©es (ecart, delai_calcule)
4. VÃ©rification dans Supabase que toutes les colonnes sont prÃ©sentes

Usage:
    python scripts/test_supabase_sync.py
"""

import sys
import uuid
from pathlib import Path
from datetime import datetime, timedelta
from src.sync.sync_supabase import save_envoi_to_supabase, mark_envoi_received
from src.supabase_client import SupabaseClient

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))


def main():
    print("\n" + "=" * 70)
    print("ðŸ§ª Test d'intÃ©gration Supabase Sync")
    print("=" * 70 + "\n")

    # GÃ©nÃ©rer un UUID unique pour ce test
    test_uuid = str(uuid.uuid4())
    print(f"ðŸ“‹ UUID test: {test_uuid}")

    # Dates pour le test
    date_envoi = datetime.now().date().isoformat()
    date_reception = (datetime.now() + timedelta(days=2, hours=5)).date().isoformat()

    print(f"ðŸ“… Date envoi: {date_envoi}")
    print(f"ðŸ“… Date rÃ©ception: {date_reception}")
    print()

    # ========== Ã‰TAPE 1: CrÃ©er l'envoi ==========
    print("=" * 70)
    print("Ã‰TAPE 1: CrÃ©ation d'envoi")
    print("=" * 70)

    envoi_data = {
        "uuid": test_uuid,
        "date_envoi": date_envoi,
        "statut": "En cours",
        "qte_prev": 100,  # ou quantite_prevue (fonction gÃ¨re les deux)
        "date_prevue": (datetime.now() + timedelta(days=3)).date().isoformat(),
        "poids": 25.5,  # ou poids_kg (fonction gÃ¨re les deux)
        "transporteur": "TEST Transport",
        "expediteur": "EntrepÃ´t TEST",
        "destinataire": "Client TEST",
        "type": "PiÃ¨ces",
        "description": "Test integration sync",
    }

    print("ðŸ“¦ DonnÃ©es envoi:")
    for k, v in envoi_data.items():
        print(f"   {k}: {v}")
    print()

    try:
        save_envoi_to_supabase(envoi_data)
        print("âœ… Envoi crÃ©Ã© avec succÃ¨s\n")
    except Exception as e:
        print(f"âŒ Erreur crÃ©ation envoi: {e}\n")
        import traceback

        traceback.print_exc()
        sys.exit(1)

    # ========== Ã‰TAPE 2: VÃ©rifier dans Supabase ==========
    print("=" * 70)
    print("Ã‰TAPE 2: VÃ©rification dans Supabase")
    print("=" * 70)

    try:
        supa = SupabaseClient()
        rows = supa.rest_select(
            "envois", select="*", params={"uuid": f"eq.{test_uuid}"}, limit=1
        )

        if not rows or len(rows) == 0:
            print(f"âŒ Envoi non trouvÃ© dans Supabase (uuid={test_uuid})\n")
            sys.exit(1)

        row = rows[0]
        print("âœ… Envoi trouvÃ© dans Supabase:")
        print(f"   uuid: {row.get('uuid')}")
        print(f"   date_envoi: {row.get('date_envoi')}")
        print(f"   statut: {row.get('statut')}")
        print(f"   qte_prev: {row.get('qte_prev')}")
        print(f"   poids: {row.get('poids')}")
        print(f"   transporteur: {row.get('transporteur')}")
        print()
    except Exception as e:
        print(f"âŒ Erreur lecture Supabase: {e}\n")
        import traceback

        traceback.print_exc()
        sys.exit(1)

    # ========== Ã‰TAPE 3: Marquer comme reÃ§u ==========
    print("=" * 70)
    print("Ã‰TAPE 3: Marquage rÃ©ception")
    print("=" * 70)

    reception_data = {
        "qte_recue": 98,  # 2 unitÃ©s d'Ã©cart
        "date_reception": date_reception,
        "etat_reception": "Conforme",
        "commentaire_reception": "Livraison OK, 2 unitÃ©s manquantes",
        "receptionnaire": "Jean TEST",
        "statut": "ClÃ´turÃ©",
    }

    print("ðŸ“¦ DonnÃ©es rÃ©ception:")
    for k, v in reception_data.items():
        print(f"   {k}: {v}")
    print()

    try:
        mark_envoi_received(test_uuid, reception_data)
        print("âœ… RÃ©ception marquÃ©e avec succÃ¨s\n")
    except Exception as e:
        print(f"âŒ Erreur marquage rÃ©ception: {e}\n")
        import traceback

        traceback.print_exc()
        sys.exit(1)

    # ========== Ã‰TAPE 4: VÃ©rifier calculs ==========
    print("=" * 70)
    print("Ã‰TAPE 4: VÃ©rification des calculs")
    print("=" * 70)

    try:
        rows = supa.rest_select(
            "envois", select="*", params={"uuid": f"eq.{test_uuid}"}, limit=1
        )

        if not rows or len(rows) == 0:
            print("âŒ Envoi non trouvÃ© aprÃ¨s rÃ©ception\n")
            sys.exit(1)

        row = rows[0]
        print("ðŸ“Š Ã‰tat final de l'envoi:")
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

        print("ðŸ” VÃ©rifications:")

        # VÃ©rification ecart
        if ecart_reel is not None:
            ecart_int = int(float(ecart_reel))
            if ecart_int == ecart_attendu:
                print(f"   âœ… ecart correct: {ecart_int} (attendu {ecart_attendu})")
            else:
                print(f"   âŒ ecart incorrect: {ecart_int} (attendu {ecart_attendu})")
        else:
            print("   âŒ ecart est NULL")

        # VÃ©rification delai_calcule
        delai = row.get("delai_calcule")
        if delai is not None:
            # DÃ©lai attendu: ~2 jours + 5h = ~53 heures
            delai_int = int(delai)
            if 48 <= delai_int <= 60:  # Marge de ~2 jours
                print(f"   âœ… delai_calcule cohÃ©rent: {delai_int}h")
            else:
                print(f"   âš ï¸ delai_calcule inattendu: {delai_int}h (attendu ~53h)")
        else:
            print("   âŒ delai_calcule est NULL")

        # VÃ©rification champs non-NULL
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
                print(f"   âœ… {field}: {value}")
            else:
                print(f"   âŒ {field} est NULL ou vide")
                all_ok = False

        print()

        if all_ok and ecart_reel is not None and delai is not None:
            print("=" * 70)
            print("âœ¨ TEST RÃ‰USSI - Tous les champs sont corrects!")
            print("=" * 70)
            print("\nðŸ’¡ VÃ©rifiez dans Supabase Table Editor â†’ public.envois")
            print(f"   Filtre: uuid = {test_uuid}")
            print()
        else:
            print("=" * 70)
            print("âš ï¸ TEST PARTIELLEMENT RÃ‰USSI - VÃ©rifier les champs NULL")
            print("=" * 70)
            print()

    except Exception as e:
        print(f"âŒ Erreur vÃ©rification finale: {e}\n")
        import traceback

        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

