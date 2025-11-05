import sqlite3

print("=== VERIFICATION FINALE DES MIGRATIONS ===")

# Vérification datastore.sqlite
conn = sqlite3.connect("datastore.sqlite")
cursor = conn.cursor()
cursor.execute("PRAGMA table_info(envois)")
cols = [row[1] for row in cursor.fetchall()]
print(
    f'datastore.sqlite: {len(cols)} colonnes, commentaire_recp: {"✅" if "commentaire_recp" in cols else "❌"}'
)
conn.close()

# Vérification roma.db
conn = sqlite3.connect("roma.db")
cursor = conn.cursor()
cursor.execute("PRAGMA table_info(envois)")
cols = [row[1] for row in cursor.fetchall()]
print(
    f'roma.db: {len(cols)} colonnes, commentaire_recp: {"✅" if "commentaire_recp" in cols else "❌"}'
)
conn.close()

print("=== VERIFICATION COMPLETE ===")
