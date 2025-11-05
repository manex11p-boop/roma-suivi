# -*- coding: utf-8 -*-

import sqlite3


con = sqlite3.connect("roma.db")

cur = con.cursor()

cur.execute("PRAGMA table_info(envois)")

print("COLONNES de la table envois:")

for r in cur.fetchall():

    print(f"  {r[1]}: {r[2]}")

con.close()
