# -*- coding: utf-8 -*-

from supabase_client import supabase_is_online


print("✅ Connexion Supabase OK" if supabase_is_online() else "❌ Supabase hors-ligne")
