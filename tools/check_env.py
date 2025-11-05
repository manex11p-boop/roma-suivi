import os

import re

from dotenv import load_dotenv


load_dotenv()

url, anon = (
    os.getenv("SUPABASE_URL", "").strip(),
    os.getenv("SUPABASE_ANON_KEY", "").strip(),
)

ok = True

if not url or not re.match(r"^https?://[a-z0-9-]+\.supabase\.co$", url):

    print("❌ SUPABASE_URL manquant/invalide")

    ok = False

if not anon or len(anon) < 20:

    print("❌ SUPABASE_ANON_KEY manquante")

    ok = False

print("✅ .env OK" if ok else "⚠️ .env incomplet")

exit(0 if ok else 1)
