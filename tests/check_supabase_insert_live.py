# -*- coding: utf-8 -*-

from src.clients.supabase_client import get_client


cli = get_client()

row = {
    "type": "Test Live",
    "reference": "SVCode-Live",
    "description": "check direct",
}

resp = cli.table("envois").insert(row).execute()

print("error:", getattr(resp, "error", None))

print("data:", getattr(resp, "data", None))
