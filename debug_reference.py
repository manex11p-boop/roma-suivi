import sqlite3


conn = sqlite3.connect("data/suivi.db")
cursor = conn.cursor()

# Vérifier les 10 derniers envois
cursor.execute(
    "SELECT id, type_envoi, reference, ref, description FROM envois ORDER BY created_at DESC LIMIT 10"
)
rows = cursor.fetchall()

print("ID | Type | Reference | Ref | Description")
print("-" * 80)

for row in rows:
    ref_val = row[2] if row[2] else "VIDE"
    old_ref = row[3] if row[3] else "VIDE"
    desc = (row[4][:30] + "...") if row[4] and len(row[4]) > 30 else (row[4] or "VIDE")
    print(f"{row[0]:<3} | {row[1]:<8} | {ref_val:<12} | {old_ref:<4} | {desc}")

conn.close()
print("\nAnalyse terminée.")
