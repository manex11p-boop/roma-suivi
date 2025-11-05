# -*- coding: utf-8 -*-

import sqlite3


c = sqlite3.connect("roma.db").cursor()

c.execute("SELECT COUNT(*) FROM envois WHERE id LIKE 'SEED-%'")

print("SEED rows:", c.fetchone()[0])
