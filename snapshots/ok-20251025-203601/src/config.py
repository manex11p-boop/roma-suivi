




import logging
import os
import pathlib
import re
from pathlib import Path

from dotenv import dotenv_values, load_dotenv


SYNC_INTERVAL_SEC = 120





SQLITE_PATH = (


    Path("datastore_sqlite.py")


    if (Path("datastore_sqlite.py").exists())


    else Path("roma.db")


)





SUPABASE_TABLE_ENVOIS = "envois"





SUPABASE_TABLE_ARCHIVES = "archives"





LOG_PATH = Path("logs/sync.log")





LOG_PATH.parent.mkdir(parents=True, exist_ok=True)





DATE_FORMAT = "%Y-%m-%d"








def db_file() -> Path:


    """Return a Path to the SQLite database file.





    If SQLITE_PATH points to a .py by mistake, fallback to 'roma.db'.





    """





    try:





        p = SQLITE_PATH if isinstance(SQLITE_PATH, Path) else Path(str(SQLITE_PATH))





    except Exception:





        p = Path("roma.db")





    if str(p).lower().endswith(".py"):





        return Path("roma.db")





    return p








# --- archives config (idempotent) ---





ROOT_DIR = (


    pathlib.Path(__file__).resolve().parents[1]


)  # dossier 'src' parent = racine projet





DB_DIR = ROOT_DIR / "db"





DB_DIR.mkdir(parents=True, exist_ok=True)








# DB principale attendue (existant dà©jà  dans ton projet)





try:





    SQLITE_PATH  # ne rien à©craser si dà©jà  prà©sent





except NameError:





    SQLITE_PATH = str(DB_DIR / "roma.db")  # fallback doux








# DB d'archives locale





ARCHIVE_DB_PATH = str(DB_DIR / "archives.db")








# --- Supabase env validation ---





_URL_RE = re.compile(r"^https://[a-z0-9-]+\.supabase\.co$")








def _mask(k: str | None) -> str:





    if not k:





        return ""





    if len(k) <= 8:





        return "***"





    return f"{k[:4]}€¦{k[-4:]}"








def assert_supabase_env() -> bool:


    """Validate Supabase env when Supabase is intended.











    Checks SUPABASE_URL format (no trailing slash, correct host), trims spaces,





    and that SUPABASE_ANON_KEY is present. Logs masked values. Never raises,





    returns True if the env looks OK, False otherwise.





    """





    try:





        load_dotenv(override=True)





    except Exception:





        pass





    log = logging.getLogger(__name__)





    url = os.getenv("SUPABASE_URL")





    key = os.getenv("SUPABASE_ANON_KEY")





    if not url or not key:





        # soft fallback: try to read from file for shells that ignore load_dotenv





        try:





            vals = dotenv_values()





            url = url or vals.get("SUPABASE_URL")





            key = key or vals.get("SUPABASE_ANON_KEY")





        except Exception:





            pass





    ok = True





    if not url:





        log.info("[supabase-env] URL missing")





        ok = False





    else:





        url2 = url.strip().rstrip("/")





        if url != url2:





            os.environ["SUPABASE_URL"] = url2





            url = url2





        if not _URL_RE.match(url):





            log.warning(


                "[supabase-env] URL format invalid (expected https://<ref>.supabase.co): %s",


                url,


            )





            ok = False





    if not key or not key.strip():





        log.info("[supabase-env] ANON key missing/empty")





        ok = False





    # masked echo





    log.info(


        "[supabase-env] URL_OK=%s, KEY_OK=%s (%s)", bool(url), bool(key), _mask(key)


    )





    return ok


