import sqlite3


conn = sqlite3.connect("data/suivi.db")
cursor = conn.cursor()

# Vérifier le schéma de la table envois
cursor.execute("PRAGMA table_info(envois)")
columns = cursor.fetchall()

print("Schéma de la table 'envois':")
print("Pos | Nom colonne     | Type   | Null | Défaut | PK")
print("-" * 60)

for col in columns:
    pos, name, col_type, not_null, default, pk = col
    print(f"{pos:2d}  | {name:<15} | {col_type:<6} | {not_null}    | {default or 'NULL':<6} | {pk}")

# Vérifier les données du dernier envoi
cursor.execute("SELECT * FROM envois ORDER BY created_at DESC LIMIT 1")
row = cursor.fetchone()

if row:
    print(f"\nDernière ligne créée ({len(row)} colonnes):")
    for i, col in enumerate(columns):
        col_name = col[1]
        value = row[i] if i < len(row) else "N/A"
        print(f"{col_name}: {value}")

conn.close()
