# -*- coding: utf-8 -*-
# tools/migrate_sqlite_envois_schema.py
import sqlite3
import os

DB = os.environ.get("ROMA_DB", "roma.db")
con = sqlite3.connect(DB)
cur = con.cursor()

print("Migration du schÃ©ma SQLite envois pour forcer les types numÃ©riques...")

# Lire schÃ©ma existant
cur.execute("PRAGMA table_info(envois)")
existing_schema = cur.fetchall()
print(f"  Colonnes existantes: {len(existing_schema)}")

# Ajuster les types des colonnes numÃ©riques
# Sans recrÃ©er la table, on peut juste s'assurer que les donnÃ©es sont cohÃ©rentes
# SQLite est trÃ¨s permissif, donc on fait surtout du nettoyage

# VÃ©rifier et nettoyer les valeurs non-numÃ©riques dans qte_prevue, qte_recue, ecart
for col in ["qte_prevue", "qte_recue", "ecart", "poids_kg", "cout_transport"]:
    try:
        # Mettre NULL pour les valeurs non-numÃ©riques
        cur.execute(
            f"""
            UPDATE envois 
            SET {col} = NULL 
            WHERE {col} IS NOT NULL 
              AND CAST({col} AS TEXT) NOT IN ('0', '1', '2', '3', '4', '5', '6', '7', '8', '9')
              AND CAST({col} AS TEXT) NOT LIKE '%[0-9]%'
        """
        )
        if cur.rowcount > 0:
            print(f"  NettoyÃ© {cur.rowcount} valeurs non-numÃ©riques dans {col}")
    except Exception as e:
        print(f"  Avertissement pour {col}: {e}")

con.commit()
con.close()
print("âœ” Migration terminÃ©e - Les colonnes numÃ©riques sont nettoyÃ©es")

