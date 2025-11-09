import sqlite3


# Vérifier la version utilisée dans le repository
conn = sqlite3.connect("data/suivi.db")  # Utilise le chemin du repository
cursor = conn.cursor()

try:
    # Vérifier si la table existe
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='envois'")
    table_exists = cursor.fetchone()

    if table_exists:
        print("Table 'envois' trouvée dans data/suivi.db")

        # Vérifier le schéma
        cursor.execute("PRAGMA table_info(envois)")
        columns = cursor.fetchall()

        print("Colonnes disponibles:")
        for col in columns:
            pos, name, col_type, not_null, default, pk = col
            print(f"  {pos:2d}: {name} ({col_type})")

        # Vérifier si type_envoi existe
        type_envoi_exists = any(col[1] == "type_envoi" for col in columns)
        print(f"\nColonne 'type_envoi' existe: {type_envoi_exists}")
    else:
        print("Table 'envois' introuvable dans data/suivi.db")

except Exception as e:
    print(f"Erreur: {e}")

finally:
    conn.close()
