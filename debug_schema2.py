import sqlite3


# Essayons avec suivi.db
conn = sqlite3.connect("suivi.db")
cursor = conn.cursor()

# Vérifier le schéma de la table envois
cursor.execute("PRAGMA table_info(envois)")
columns = cursor.fetchall()

print("Schéma de la table 'envois' dans suivi.db:")
print("Pos | Nom colonne     | Type   | Null | Défaut | PK")
print("-" * 60)

for col in columns:
    pos, name, col_type, not_null, default, pk = col
    print(f"{pos:2d}  | {name:<15} | {col_type:<6} | {not_null}    | {default or 'NULL':<6} | {pk}")

# Vérifier les données du dernier envoi
cursor.execute(
    "SELECT id, type, reference, description FROM envois ORDER BY created_at DESC LIMIT 3"
)
rows = cursor.fetchall()

print("\n3 derniers envois:")
for row in rows:
    print(
        f"ID: {row[0]}, Type: {row[1] or 'VIDE'}, Ref: {row[2] or 'VIDE'}, Desc: {(row[3] or 'VIDE')[:30]}"
    )

conn.close()
