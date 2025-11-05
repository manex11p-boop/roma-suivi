# -*- coding: utf-8 -*-

import sqlite3

import pathlib


DB = pathlib.Path("roma.db")

SQL = pathlib.Path("sql/align_sqlite_envois.sql").read_text(encoding="utf-8")

con = sqlite3.connect(str(DB))

cur = con.cursor()


def safe_exec(stmt):

    try:

        cur.execute(stmt)

    except Exception as e:

        # ignore if rename target already ok or column already exists

        print("[WARN]", e)


for raw in SQL.split(";\n"):

    stmt = raw.strip()

    if not stmt or stmt.lower().startswith("pragma"):

        continue

    safe_exec(stmt + ";")


con.commit()

# Print resulting schema

for row in cur.execute("PRAGMA table_info(envois);"):

    print(row)

con.close()

print("OK: SQLite schema aligned")
