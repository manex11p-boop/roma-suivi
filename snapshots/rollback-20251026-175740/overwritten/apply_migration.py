




"""





Script d'application automatique de la migration Supabase





Applique 001_fix_updated_at_trigger.sql via l'API REST





"""








import os
import sys
from pathlib import Path

from dotenv import load_dotenv


# Charger .env





load_dotenv()








SUPABASE_URL = os.getenv("SUPABASE_URL")





SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY") or os.getenv(


    "SUPABASE_ANON_KEY"


)








if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:





    print("Œ ERREUR: Variables d'environnement manquantes")





    print("   Và©rifier .env: SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY")





    sys.exit(1)








# Lire le fichier SQL





migration_file = (


    Path(__file__).parent / "supabase" / "migrations" / "001_fix_updated_at_trigger.sql"


)








if not migration_file.exists():





    print(f"Œ Fichier migration introuvable: {migration_file}")





    sys.exit(1)








print(f"ðŸ“„ Lecture migration: {migration_file.name}")





sql_content = migration_file.read_text(encoding="utf-8")








print(f"ðŸ“ Taille: {len(sql_content)} caractà¨res")





print(f"ðŸ”— URL Supabase: {SUPABASE_URL}")








# Prà©parer requête





headers = {


    "apikey": SUPABASE_SERVICE_KEY,


    "Authorization": f"Bearer {SUPABASE_SERVICE_KEY}",


    "Content-Type": "application/json",


}








# Note: L'API REST de Supabase ne permet pas d'exà©cuter du SQL arbitraire directement





# Il faut soit:





# 1. Utiliser le Dashboard SQL Editor (recommandà©)





# 2. Utiliser Supabase CLI





# 3. Utiliser psycopg2 avec connection string PostgreSQL








print("\n" + "=" * 60)





print("š ï¸  IMPORTANT: Application via REST API non supportà©e")





print("=" * 60)





print("\nPour appliquer cette migration, utilisez:")





print("\nðŸ“Œ OPTION 1 (Recommandà©e): Dashboard Supabase")





print("   1. Ouvrir: https://supabase.com/dashboard/project/xsixsiibpixezqgxhmax/sql")





print("   2. Copier-coller le contenu de:")





print(f"      {migration_file}")





print("   3. Cliquer 'Run'")








print("\nðŸ“Œ OPTION 2: Supabase CLI")





print("   1. npm install -g supabase")





print("   2. supabase login")





print("   3. supabase link --project-ref xsixsiibpixezqgxhmax")





print("   4. supabase db execute -f supabase/migrations/001_fix_updated_at_trigger.sql")








print("\nðŸ“Œ OPTION 3: Connection PostgreSQL directe")





print("   1. Obtenir connection string depuis Supabase Dashboard")





print("   2. Utiliser psql ou psycopg2")





print("   3. Exà©cuter le SQL")








print("\n" + "=" * 60)








# Alternative: Afficher juste les commandes SQL clà©s





print("\nðŸ’¡ Commandes SQL critiques à  exà©cuter:")





print("-" * 60)





print(


    """





-- 1. Corriger le trigger updated_at





DROP TRIGGER IF EXISTS set_updated_at_trigger ON public.envois;











CREATE OR REPLACE FUNCTION public.set_updated_at_timestamp()





RETURNS TRIGGER AS $$





BEGIN





    NEW.updated_at = EXTRACT(EPOCH FROM NOW());





    RETURN NEW;





END;





$$ LANGUAGE plpgsql;











CREATE TRIGGER set_updated_at_trigger





    BEFORE UPDATE ON public.envois





    FOR EACH ROW





    EXECUTE FUNCTION public.set_updated_at_timestamp();











-- 2. Và©rifier le type de updated_at





SELECT column_name, data_type, udt_name





FROM information_schema.columns





WHERE table_name = 'envois' AND column_name = 'updated_at';





"""


)





print("-" * 60)








print("\nœ… Une fois appliquà©, tester avec:")





print("   python test_sync_quick.py")


