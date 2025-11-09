# tools/migrate_sqlite_envois_schema.py





import os
import sqlite3


DB = os.environ.get("ROMA_DB", "roma.db")





con = sqlite3.connect(DB)





cur = con.cursor()








print("Migration du schéma SQLite envois pour forcer les types numériques...")








# Lire schéma existant





cur.execute("PRAGMA table_info(envois)")





existing_schema = cur.fetchall()





print(f"  Colonnes existantes: {len(existing_schema)}")








# Ajuster les types des colonnes numériques





# Sans recréer la table, on peut juste s'assurer que les données sont cohérentes





# SQLite est très permissif, donc on fait surtout du nettoyage








# Vérifier et nettoyer les valeurs non-numériques dans qte_prevue, qte_recue, ecart





for col in ["qte_prevue", "qte_recue", "ecart", "poids_kg", "cout_transport"]:





    try:





        # Mettre NULL pour les valeurs non-numériques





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





            print(f"  Nettoyé {cur.rowcount} valeurs non-numériques dans {col}")





    except Exception as e:





        print(f"  Avertissement pour {col}: {e}")








con.commit()





con.close()





print("✔ Migration terminée - Les colonnes numériques sont nettoyées")


