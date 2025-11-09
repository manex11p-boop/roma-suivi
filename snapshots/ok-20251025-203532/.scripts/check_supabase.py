




import os

from dotenv import load_dotenv


load_dotenv()





print("ROMA_DATASTORE env:", os.getenv("ROMA_DATASTORE"))





print("SUPABASE_URL present:", bool(os.getenv("SUPABASE_URL")))





print("SUPABASE_ANON_KEY present:", bool(os.getenv("SUPABASE_ANON_KEY")))





_env_ds = os.getenv("ROMA_DATASTORE")





_sup_url = os.getenv("SUPABASE_URL")





_sup_key = os.getenv("SUPABASE_ANON_KEY")





ROMA_DATASTORE = (


    _env_ds if _env_ds else ("supabase" if (_sup_url and _sup_key) else "json")


)





print("Final ROMA_DATASTORE detection:", ROMA_DATASTORE)








try:





    import sys





    sys.path.insert(0, os.path.abspath(os.getcwd()))





    from src.supabase_client import SupabaseClient





    sc = SupabaseClient()





    print("SupabaseClient created OK")





    print("health_check:", sc.health_check())





except Exception as e:





    print("SupabaseClient init failed:", repr(e))








# Also print .env file content if exists (first 10 lines) but don't print secrets fully if present





envpath = os.path.join(os.getcwd(), ".env")





if os.path.exists(envpath):





    print("\n.env file detected at", envpath)





    with open(envpath, encoding="utf-8", errors="ignore") as f:





        for i, line in enumerate(f):





            if i >= 10:





                break





            print(line.strip())





else:





    print("\n.no .env file in project root")


