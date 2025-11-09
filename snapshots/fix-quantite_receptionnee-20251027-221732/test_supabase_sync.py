"""





Test d'intégration pour sync Supabase avec public.envois.











Vérifie:





1. Création d'envoi avec save_envoi_to_supabase()





2. Marquage réception avec mark_envoi_received()





3. Validation des colonnes calculées (ecart, delai_calcule)





4. Vérification dans Supabase que toutes les colonnes sont présentes











Usage:





    python scripts/test_supabase_sync.py





"""





import sys
import uuid
from datetime import datetime, timedelta
from pathlib import Path


ROOT = Path(__file__).parent.parent





sys.path.insert(0, str(ROOT))








from src.supabase_client import SupabaseClient
from src.sync.sync_supabase import mark_envoi_received, save_envoi_to_supabase


def main():





    print("\n" + "=" * 70)





    print("🧪 Test d'intégration Supabase Sync")





    print("=" * 70 + "\n")





    # Générer un UUID unique pour ce test





    test_uuid = str(uuid.uuid4())





    print(f"📋 UUID test: {test_uuid}")





    # Dates pour le test





    date_envoi = datetime.now().date().isoformat()





    date_reception = (datetime.now() + timedelta(days=2, hours=5)).date().isoformat()





    print(f"📅 Date envoi: {date_envoi}")





    print(f"📅 Date réception: {date_reception}")





    print()





    # ========== ÉTAPE 1: Créer l'envoi ==========





    print("=" * 70)





    print("ÉTAPE 1: Création d'envoi")





    print("=" * 70)





    envoi_data = {


        "uuid": test_uuid,


        "date_envoi": date_envoi,


        "statut": "En cours",


        "qte_prev": 100,  # ou quantite_prevue (fonction gère les deux)


        "date_prevue": (datetime.now() + timedelta(days=3)).date().isoformat(),


        "poids": 25.5,  # ou poids_kg (fonction gère les deux)


        "transporteur": "TEST Transport",


        "expediteur": "Entrepôt TEST",


        "destinataire": "Client TEST",


        "type": "Pièces",


        "description": "Test integration sync",


    }





    print("📦 Données envoi:")





    for k, v in envoi_data.items():





        print(f"   {k}: {v}")





    print()





    try:





        save_envoi_to_supabase(envoi_data)





        print("✅ Envoi créé avec succès\n")





    except Exception as e:





        print(f"❌ Erreur création envoi: {e}\n")





        import traceback





        traceback.print_exc()





        sys.exit(1)





    # ========== ÉTAPE 2: Vérifier dans Supabase ==========





    print("=" * 70)





    print("ÉTAPE 2: Vérification dans Supabase")





    print("=" * 70)





    try:





        supa = SupabaseClient()





        rows = supa.rest_select(


            "envois", select="*", params={"uuid": f"eq.{test_uuid}"}, limit=1


        )





        if not rows or len(rows) == 0:





            print(f"❌ Envoi non trouvé dans Supabase (uuid={test_uuid})\n")





            sys.exit(1)





        row = rows[0]





        print("✅ Envoi trouvé dans Supabase:")





        print(f"   uuid: {row.get('uuid')}")





        print(f"   date_envoi: {row.get('date_envoi')}")





        print(f"   statut: {row.get('statut')}")





        print(f"   qte_prev: {row.get('qte_prev')}")





        print(f"   poids: {row.get('poids')}")





        print(f"   transporteur: {row.get('transporteur')}")





        print()





    except Exception as e:





        print(f"❌ Erreur lecture Supabase: {e}\n")





        import traceback





        traceback.print_exc()





        sys.exit(1)





    # ========== ÉTAPE 3: Marquer comme reçu ==========





    print("=" * 70)





    print("ÉTAPE 3: Marquage réception")





    print("=" * 70)





    reception_data = {


        "qte_recue": 98,  # 2 unités d'écart


        "date_reception": date_reception,


        "etat_reception": "Conforme",


        "commentaire_reception": "Livraison OK, 2 unités manquantes",


        "receptionnaire": "Jean TEST",


        "statut": "Clôturé",


    }





    print("📦 Données réception:")





    for k, v in reception_data.items():





        print(f"   {k}: {v}")





    print()





    try:





        mark_envoi_received(test_uuid, reception_data)





        print("✅ Réception marquée avec succès\n")





    except Exception as e:





        print(f"❌ Erreur marquage réception: {e}\n")





        import traceback





        traceback.print_exc()





        sys.exit(1)





    # ========== ÉTAPE 4: Vérifier calculs ==========





    print("=" * 70)





    print("ÉTAPE 4: Vérification des calculs")





    print("=" * 70)





    try:





        rows = supa.rest_select(


            "envois", select="*", params={"uuid": f"eq.{test_uuid}"}, limit=1


        )





        if not rows or len(rows) == 0:





            print("❌ Envoi non trouvé après réception\n")





            sys.exit(1)





        row = rows[0]





        print("📊 État final de l'envoi:")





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





        print("🔍 Vérifications:")





        # Vérification ecart





        if ecart_reel is not None:





            ecart_int = int(float(ecart_reel))





            if ecart_int == ecart_attendu:





                print(f"   ✅ ecart correct: {ecart_int} (attendu {ecart_attendu})")





            else:





                print(f"   ❌ ecart incorrect: {ecart_int} (attendu {ecart_attendu})")





        else:





            print("   ❌ ecart est NULL")





        # Vérification delai_calcule





        delai = row.get("delai_calcule")





        if delai is not None:





            # Délai attendu: ~2 jours + 5h = ~53 heures





            delai_int = int(delai)





            if 48 <= delai_int <= 60:  # Marge de ~2 jours





                print(f"   ✅ delai_calcule cohérent: {delai_int}h")





            else:





                print(f"   ⚠️ delai_calcule inattendu: {delai_int}h (attendu ~53h)")





        else:





            print("   ❌ delai_calcule est NULL")





        # Vérification champs non-NULL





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





                print(f"   ✅ {field}: {value}")





            else:





                print(f"   ❌ {field} est NULL ou vide")





                all_ok = False





        print()





        if all_ok and ecart_reel is not None and delai is not None:





            print("=" * 70)





            print("✨ TEST RÉUSSI - Tous les champs sont corrects!")





            print("=" * 70)





            print("\n💡 Vérifiez dans Supabase Table Editor → public.envois")





            print(f"   Filtre: uuid = {test_uuid}")





            print()





        else:





            print("=" * 70)





            print("⚠️ TEST PARTIELLEMENT RÉUSSI - Vérifier les champs NULL")





            print("=" * 70)





            print()





    except Exception as e:





        print(f"❌ Erreur vérification finale: {e}\n")





        import traceback





        traceback.print_exc()





        sys.exit(1)








if __name__ == "__main__":





    main()


