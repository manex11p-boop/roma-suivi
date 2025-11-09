




import os

from supabase import Client, create_client


try:





    from dotenv import dotenv_values, load_dotenv





    # Ensure .env values override any pre-set environment (e.g., VS Code shell)





    load_dotenv(override=True)





    # Fallback: if some keys are still missing due to host env quirks, pull directly





    vals = dotenv_values()





    if not os.getenv("SUPABASE_URL") and vals.get("SUPABASE_URL"):





        os.environ["SUPABASE_URL"] = vals.get("SUPABASE_URL") or ""





    # Client-side: use only ANON key, never service role





    if not os.getenv("SUPABASE_ANON_KEY") and vals.get("SUPABASE_ANON_KEY"):





        os.environ["SUPABASE_ANON_KEY"] = vals.get("SUPABASE_ANON_KEY") or ""





except Exception:





    pass








_SUPABASE_URL = os.getenv("SUPABASE_URL")





_SUPABASE_ANON = os.getenv("SUPABASE_ANON_KEY")  # client-side only








_client: Client | None = None








def get_client() -> Client:





    global _client





    if _client is None:





        # Validate env once before creating the client (soft)





        try:





            from configenv import _assert_env





            _assert_env()





        except Exception:





            pass





        if not _SUPABASE_URL or not _SUPABASE_ANON:





            raise RuntimeError("SUPABASE_URL/ANON_KEY non dà©finies")





        _client = create_client(_SUPABASE_URL, _SUPABASE_ANON)





    return _client


