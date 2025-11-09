# supabase_client.py





# -*- coding: utf-8 -*-





import os
import re
import sys
from typing import Optional

from dotenv import find_dotenv, load_dotenv


def _load_env():





    # Charge le .env le plus proche **et** remonte jusqu’à la racine





    env_path = find_dotenv(usecwd=True)





    load_dotenv(env_path, override=False)





    return env_path or "<not-found>"








try:





    from supabase import Client, create_client





except Exception as e:





    create_client = None  # type: ignore





    Client = object  # type: ignore





    _IMPORT_ERROR = e





else:





    _IMPORT_ERROR = None








_sb: Optional["Client"] = None








def _mask(v: str, keep: int = 6) -> str:





    if not v:





        return ""





    return v[:keep] + "…" + v[-keep:] if len(v) > keep * 2 else "***"








def debug_supabase_env() -> dict:





    path = _load_env()





    url = (os.getenv("SUPABASE_URL") or "").strip()





    key = (os.getenv("SUPABASE_ANON_KEY") or "").strip()





    return {


        "python": sys.executable,


        "env_path": path,


        "SUPABASE_URL": url,


        "SUPABASE_URL_masked": _mask(url, 8),


        "SUPABASE_ANON_KEY_present": bool(key),


        "SUPABASE_ANON_KEY_masked": _mask(key, 8),


        "import_error": repr(_IMPORT_ERROR) if _IMPORT_ERROR else None,


        "url_format_ok": bool(re.match(r"^https?://[a-z0-9-]+\.supabase\.co$", url)),


    }








def get_client() -> "Client":





    if create_client is None:





        raise RuntimeError(f"Librairie supabase non disponible: {_IMPORT_ERROR!r}")





    _load_env()





    url = (os.getenv("SUPABASE_URL") or "").strip()





    key = (os.getenv("SUPABASE_ANON_KEY") or "").strip()





    if not url:





        raise RuntimeError("SUPABASE_URL manquante dans .env")





    if not key:





        raise RuntimeError("SUPABASE_ANON_KEY manquante dans .env")





    global _sb





    if _sb is None:





        _sb = create_client(url, key)





    return _sb








def supabase_is_online() -> bool:





    try:





        get_client().table("envois").select("id").limit(1).execute()





        return True





    except Exception:





        return False








# supabase_client.py





# -*- coding: utf-8 -*-





from typing import Optional


try:





    from supabase import Client, create_client





except Exception as e:





    create_client = None  # type: ignore





    Client = object  # type: ignore





    _IMPORT_ERROR = e





else:





    _IMPORT_ERROR = None








_sb: Optional["Client"] = None








def _load_env():





    load_dotenv(override=False)








def get_client() -> "Client":





    if create_client is None:





        raise RuntimeError(f"Librairie supabase non disponible: {_IMPORT_ERROR!r}")





    _load_env()





    url = (os.getenv("SUPABASE_URL") or "").strip()





    key = (os.getenv("SUPABASE_ANON_KEY") or "").strip()





    if not url or not key:





        raise RuntimeError("SUPABASE_URL / SUPABASE_ANON_KEY manquants dans .env")





    global _sb





    if _sb is None:





        _sb = create_client(url, key)





    return _sb








def supabase_is_online() -> bool:





    try:





        c = get_client()





        c.table("envois").select("id").limit(1).execute()





        return True





    except Exception:





        return False








if __name__ == "__main__":





    # Test de la connexion





    print("Checking Supabase connection...")





    if supabase_is_online():





        client = get_client()





        if client:





            print("Supabase client created successfully.")





            # Vous pouvez ajouter ici un test simple, comme lister les tables





            # Note: lister les tables peut nécessiter des droits spécifiques.





            # Un test plus simple est de vérifier la réponse du health check.





    else:





        print("Could not connect to Supabase.")


