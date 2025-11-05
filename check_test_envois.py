import sqlite3

conn = sqlite3.connect("roma.db")
cursor = conn.cursor()

# Vérifier les envois de test
cursor.execute("SELECT id, ref FROM envois WHERE ref LIKE 'TEST-%'")
test_envois = cursor.fetchall()

print("Envois de test trouvés:")
for envoi in test_envois:
    print(f"  ID: {envoi[0]}, Ref: {envoi[1]}")

print(f"\nNombre total d'envois de test: {len(test_envois)}")

# Nettoyer
cursor.execute("DELETE FROM envois WHERE ref LIKE 'TEST-%'")
conn.commit()
print("Envois de test supprimés")

conn.close()
