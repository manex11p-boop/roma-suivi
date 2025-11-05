#!/usr/bin/env python3
import sqlite3

conn = sqlite3.connect("roma.db")
cursor = conn.cursor()

print("=== ENVOIS CONFORME ===")
cursor.execute(
    """
SELECT id, ref, statut, quantite_prevue, qte_recue, ecart,
       etat_reception, commentaire_recp, admin_override
FROM envois
WHERE deleted_at IS NULL
AND statut = 'Conforme'
LIMIT 10
"""
)

for row in cursor.fetchall():
    print(f"{row}")

print("\n=== TOUS STATUTS ===")
cursor.execute("SELECT DISTINCT statut FROM envois WHERE deleted_at IS NULL")
for row in cursor.fetchall():
    print(f"Statut: '{row[0]}'")

conn.close()
