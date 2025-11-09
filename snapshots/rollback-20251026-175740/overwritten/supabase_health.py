




# src/tools/supabase_health.py





from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Literal


Status = Literal["online", "degraded", "offline"]








@dataclass


class HealthResult:





    status: Status





    ok: bool





    latency_ms: int | None = None





    error: str | None = None





    at: float = time.time()








def _try_select_ping():


    """Essaye une requête ultra-là©gà¨re via le client local si dispo."""





    try:





        from src.supabase_client import SupabaseClient





        client = SupabaseClient()





        t0 = time.perf_counter()





        # Utiliser rest_select si disponible (supporte les deux modes)





        if hasattr(client, "rest_select"):





            client.rest_select("envois", select="id", limit=1)





        elif hasattr(client, "client") and client.client:





            client.client.table("envois").select("id").limit(1).execute()





        else:





            # mode requests fallback





            import requests





            r = requests.get(


                f"{client._rest_base}/envois",


                params={"select": "id", "limit": "1"},


                headers=client._headers,


                timeout=3.0,


            )





            r.raise_for_status()





        dt = int((time.perf_counter() - t0) * 1000)





        return HealthResult("online", True, dt)





    except Exception as e:





        return HealthResult("offline", False, error=str(e), at=time.time())








def check_supabase_health(timeout_s: float = 3.0) -> HealthResult:


    """





    Politique:





      - Si requête OK < timeout -> ONLINE





      - Si exception mais message auth/rà©seau ambigà¼ -> DEGRADED (latence/erreurs transitoires)





      - Si nette erreur (DNS, connexion refusà©e, 40x rà©pà©tà©) -> OFFLINE





    """





    res = _try_select_ping()





    if res.ok:





        return res





    # heuristique "degraded" vs "offline"





    err = (res.error or "").lower()





    degraded_markers = (


        "timeout",


        "temporarily unavailable",


        "rate limit",


        "too many",


        "429",


        "503",


    )





    offline_markers = (


        "name or service not known",


        "nodename nor servname",


        "getaddrinfo failed",


        "connection refused",


        "network is unreachable",


        "ssl",


        "403",


        "invalid api key",


    )





    if any(k in err for k in degraded_markers):





        return HealthResult("degraded", False, error=res.error)





    if any(k in err for k in offline_markers):





        return HealthResult("offline", False, error=res.error)





    # par dà©faut: degraded





    return HealthResult("degraded", False, error=res.error)


