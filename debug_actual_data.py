import sqlite3


conn = sqlite3.connect("suivi.db")
cursor = conn.cursor()

# Vérifier les 3 derniers envois avec tous les champs type
cursor.execute(
    "SELECT id, type, type_envoi, reference, description FROM envois ORDER BY rowid DESC LIMIT 3"
)
rows = cursor.fetchall()

print("3 derniers envois (base SQLite):")
print("ID           | Type DB | Type_Envoi DB | Reference   | Description")
print("-" * 80)

for row in rows:
    print(
        f"{row[0]:<12} | {row[1] or 'VIDE':<7} | {row[2] or 'VIDE':<13} | {row[3] or 'VIDE':<11} | {(row[4] or 'VIDE')[:20]}"
    )

conn.close()
