




import json
import traceback

from supabase_client import debug_supabase_env, get_client


info = debug_supabase_env()





print(


    "🔎 ENV:",


    json.dumps(


        {


            "python": info["python"],


            "env_path": info["env_path"],


            "SUPABASE_URL_masked": info["SUPABASE_URL_masked"],


            "SUPABASE_ANON_KEY_present": info["SUPABASE_ANON_KEY_present"],


            "url_format_ok": info["url_format_ok"],


            "import_error": info["import_error"],


        },


        indent=2,


        ensure_ascii=False,


    ),


)








try:





    sb = get_client()





    r = sb.table("envois").select("id").limit(1).execute()





    print("✅ SELECT OK — sample:", getattr(r, "data", None))





except Exception:





    print("❌ Connexion/SELECT KO")





    traceback.print_exc()


