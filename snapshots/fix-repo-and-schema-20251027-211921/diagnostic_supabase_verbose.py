# -*- coding: utf-8 -*-

import json

import traceback

from supabase_client import env_info, get_client


print("🔎", json.dumps(env_info(), indent=2, ensure_ascii=False))

try:

    r = get_client().table("envois").select("id").limit(1).execute()

    print("✅ SELECT OK:", getattr(r, "data", None))

except Exception:

    print("❌ SELECT KO:")

    traceback.print_exc()
