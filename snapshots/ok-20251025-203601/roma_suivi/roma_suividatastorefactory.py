




from __future__ import annotations


"""Fabrique de stockage selon la configuration."""








from sqlite import SQLiteDataStore

from supabase import SupabaseDataStore

from ..config import Settings


try:





    from supabase import create_client





except Exception:  # pragma: no cover - dà©pendance optionnelle





    create_client = None








def create_datastore(settings: Settings):


    """Retourne l'implà©mentation de stockage adà©quate."""





    if settings.datastore == "supabase" and create_client and settings.supabase_url:





        client = create_client(settings.supabase_url, settings.supabase_anon_key)





        store = SupabaseDataStore(client)





    else:





        db_path = settings.data_dir / "db" / "roma.db"





        store = SQLiteDataStore(db_path)





    store.connect()





    return store


