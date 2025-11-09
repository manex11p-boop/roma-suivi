import sqlite3


conn = sqlite3.connect("data/roma.db")
cursor = conn.cursor()

# Vérifier le schéma
cursor.execute("PRAGMA table_info(envois)")
columns = cursor.fetchall()

print("Colonnes dans data/roma.db:")
for col in columns:
    pos, name, col_type, not_null, default, pk = col
    print(f"{pos:2d}: {name} ({col_type})")

# Vérifier si type_envoi existe
type_envoi_exists = any(col[1] == "type_envoi" for col in columns)
print(f"\nColonne 'type_envoi' existe: {type_envoi_exists}")

conn.close()
