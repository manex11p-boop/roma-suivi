# -*- coding: utf-8 -*-

from dotenv import load_dotenv

import os


load_dotenv(override=False)


def get_datastore_type() -> str:

    v = (os.getenv("ROMA_DATASTORE") or "").strip().lower()

    return v if v in ("sqlite", "supabase") else "sqlite"


def get_site_code() -> str:

    return (os.getenv("SITE_CODE") or "SITE").strip()
