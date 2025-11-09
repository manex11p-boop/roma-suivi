




import os
import sqlite3


DB = os.environ.get("ROMA_DB", "roma.db")





con = sqlite3.connect(DB)





cur = con.cursor()








print("=== NETTOYAGE TABLE OUTBOX ===\n")








# 1. Supprimer outbox_old (ancien systà¨me)





cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='outbox_old'")





if cur.fetchone():





    print("[1/2] Suppression de outbox_old (ancien systà¨me)...")





    cur.execute("DROP TABLE outbox_old")





    print("  œ… outbox_old supprimà©e")





else:





    print("[1/2] Pas de outbox_old à  supprimer")








# 2. Và©rifier que outbox est propre





cur.execute("SELECT COUNT(*) FROM outbox")





count = cur.fetchone()[0]





print(f"\n[2/2] Table outbox actuelle: {count} items")








if count > 0:





    print("  š ï¸ Attention: des items sont en attente")





    cur.execute("SELECT id, op, table_name, row_id FROM outbox LIMIT 5")





    for row in cur.fetchall():





        print(f"    - id={row[0]}, op={row[1]}, table={row[2]}, row_id={row[3]}")





else:





    print("  œ… Outbox vide et prête")








con.commit()





con.close()








print("\n=== NETTOYAGE TERMINà‰ ===")





print("Tu peux maintenant relancer l'application.")


