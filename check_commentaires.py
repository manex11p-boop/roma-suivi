#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sqlite3

conn = sqlite3.connect("data/roma.db")
cursor = conn.execute(
    "SELECT id, reference, commentaire_recp FROM envois WHERE commentaire_recp IS NOT NULL AND commentaire_recp != '' ORDER BY updated_at DESC LIMIT 5"
)
print("Derniers envois avec commentaire_recp:")
for row in cursor.fetchall():
    print(f'  ID: {row[0]}, Ref: {row[1]}, Commentaire: "{row[2]}"')
conn.close()
