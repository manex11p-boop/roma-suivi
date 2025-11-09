




import os

from dotenv import load_dotenv


load_dotenv()





_sup_url = os.getenv("SUPABASE_URL")





_sup_key = os.getenv("SUPABASE_ANON_KEY")





if not _sup_url or not _sup_key:





    print("Missing SUPABASE_URL or SUPABASE_ANON_KEY in environment")





    raise SystemExit(1)





import requests


base = _sup_url.rstrip("/") + "/rest/v1"





headers = {"apikey": _sup_key, "Authorization": f"Bearer {_sup_key}"}





url = base + "/shipments"





params = {"select": "id", "limit": 1}





print("GET", url, "params=", params)





try:





    r = requests.get(url, params=params, headers=headers, timeout=10)





    print("status_code=", r.status_code)





    print("response_text=", r.text[:1000])





except Exception as e:





    print("request failed:", repr(e))


