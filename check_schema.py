import sqlite3

conn = sqlite3.connect("suivi.db")
cursor = conn.cursor()

# Vérifier les tables disponibles
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
print("Tables disponibles:")
for table in tables:
    print(f"  {table[0]}")

# Vérifier le schéma de la table envois
cursor.execute("PRAGMA table_info(envois)")
columns = cursor.fetchall()
print("\nColonnes table envois:")
for col in columns:
    print(f"  {col[1]} ({col[2]})")

conn.close()
