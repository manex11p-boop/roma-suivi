# -*- coding: utf-8 -*-

import os

import sys


sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.db.sqlite_db import migrate, get_conn


migrate()

conn = get_conn()

c = conn.cursor()

res = c.execute(
    "SELECT name FROM sqlite_master WHERE type='table' AND name='archives'"
).fetchall()

print("archives table present:", bool(res), res)
