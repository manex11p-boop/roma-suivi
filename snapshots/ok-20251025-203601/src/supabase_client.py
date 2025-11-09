




"""Minimal Supabase wrapper for ROMA Logistics.











Requires python-dotenv to load .env and supabase client from supabase.





This module exposes a SupabaseClient class with basic CRUD used by the app,





and a shared, lazy-loaded client instance.





"""








import logging
import os
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv


load_dotenv()








# --- Constants and Setup ---





SUPABASE_URL = os.getenv("SUPABASE_URL")





SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY")





ENV = os.getenv("ENV", "dev")





logger = logging.getLogger(__name__)








try:





    from supabase import Client as SupabaseOfficialClient
    from supabase import create_client





    HAS_SUPABASE = True





except ImportError:





    HAS_SUPABASE = False








# --- Shared Client Instance ---





_client: Optional["SupabaseClient"] = None








def get_client() -> "SupabaseClient":


    """





    Returns a shared, lazy-loaded instance of the Supabase client.





    Initializes the client on first call.





    """





    global _client





    if _client is None:





        logger.info("Initializing shared Supabase client...")





        try:





            _client = SupabaseClient()





            logger.info("Supabase client initialized successfully.")





        except Exception as e:





            logger.error("Failed to initialize Supabase client: %s", e, exc_info=True)





            raise





    return _client








def supabase_is_online() -> bool:


    """





    Checks if the Supabase service is reachable and healthy.





    Uses the shared client instance.





    """





    if not HAS_SUPABASE:





        return False





    try:





        client = get_client()





        return client.health_check()





    except Exception as e:





        logger.warning("Supabase online check failed: %s", e)





        return False








# --- Main Client Class ---








class SupabaseClient:


    """





    A wrapper for Supabase interactions, with a fallback to raw requests if the





    official client fails to initialize (e.g., due to dependency conflicts).





    """





    def __init__(self):





        if not HAS_SUPABASE:





            raise RuntimeError("`supabase` package is not installed.")





        if not SUPABASE_URL or not SUPABASE_ANON_KEY:





            raise RuntimeError(


                "`SUPABASE_URL` or `SUPABASE_ANON_KEY` is not set in .env file."


            )





        self.client: Optional[SupabaseOfficialClient] = None





        self._use_requests = False





        try:





            # Attempt to initialize the official Supabase client





            self.client = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)





            logger.info("Using official `supabase-py` SDK.")





        except Exception as e:





            logger.warning(


                "Failed to initialize `supabase-py` client (%s). "


                "Falling back to `requests` for REST API calls.",


                e,


            )





            # Fallback to a requests-based implementation





            import requests





            self.requests = requests





            self._use_requests = True





            self._rest_base = f"{SUPABASE_URL.rstrip('/')}/rest/v1"





            self._headers = {


                "apikey": SUPABASE_ANON_KEY,


                "Authorization": f"Bearer {SUPABASE_ANON_KEY}",


                "Content-Type": "application/json",


            }





    def _repr_resp(self, resp: Any) -> str:


        """Safely represents a response object for logging."""





        try:





            if hasattr(resp, "json"):





                try:





                    return resp.json()





                except Exception:





                    pass





            if hasattr(resp, "data"):





                return getattr(resp, "data")





            if hasattr(resp, "text"):





                return getattr(resp, "text")





            return str(resp)





        except Exception:





            return repr(resp)





    def health_check(self) -> bool:


        """Performs a simple connectivity check."""





        logger.debug("Performing Supabase health check...")





        try:





            if self._use_requests:





                # REST check: fetch one row from a table (e.g., 'envois')





                self.rest_select("envois", select="id", limit=1)





            else:





                # SDK check





                if self.client:





                    res = self.client.table("envois").select("id").limit(1).execute()





                    if res.data is None and hasattr(res, "error") and res.error:





                        raise RuntimeError(f"Health check failed: {res.error.message}")





                else:





                    raise RuntimeError("Supabase client not initialized.")





            logger.debug("Health check successful.")





            return True





        except Exception as e:





            logger.warning("Health check failed: %s", e, exc_info=True)





            return False





    def rest_select(


        self,


        table: str,


        select: str = "*",


        limit: int = 100,


        offset: int = 0,


        params: Optional[Dict[str, Any]] = None,


    ) -> List[Dict[str, Any]]:


        """Generic SELECT using either SDK or requests."""





        if not self._use_requests:





            if not self.client:





                raise RuntimeError("Supabase client not initialized.")





            q = self.client.table(table).select(select).limit(limit).offset(offset)





            if params:





                for k, v in params.items():





                    q = q.eq(k, v)





            res = q.execute()





            if res.data is None and hasattr(res, "error") and res.error:





                raise RuntimeError(f"Supabase select error: {res.error.message}")





            return res.data





        # REST fallback





        import requests





        p = {"select": select, "limit": str(limit), "offset": str(offset)}





        if params:





            p.update(params)





        r = requests.get(f"{self._rest_base}/{table}", params=p, headers=self._headers)





        r.raise_for_status()





        return r.json()





    def rest_upsert(


        self,


        table: str,


        payload: List[Dict[str, Any]],


        on_conflict: str = "id",


    ) -> List[Dict[str, Any]]:


        """Generic UPSERT using either SDK or requests."""





        if not self._use_requests:





            if not self.client:





                raise RuntimeError("Supabase client not initialized.")





            res = (


                self.client.table(table)


                .upsert(payload, on_conflict=on_conflict)


                .execute()


            )





            if res.data is None and hasattr(res, "error") and res.error:





                raise RuntimeError(f"Supabase upsert error: {res.error.message}")





            return res.data





        # REST fallback





        import requests





        headers = {


            **self._headers,


            "Prefer": "return=representation,resolution=merge-duplicates",


        }





        r = requests.post(f"{self._rest_base}/{table}", json=payload, headers=headers)





        r.raise_for_status()





        return r.json()


