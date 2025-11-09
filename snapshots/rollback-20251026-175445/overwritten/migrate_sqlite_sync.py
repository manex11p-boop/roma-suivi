




#!/usr/bin/env python3





"""





Migration SQLite pour activer offline-first:





- Ajoute colonnes: synced, updated_at, deleted_at, device_id





- Crà©e triggers pour marquer synced=0 automatiquement sur INSERT/UPDATE





- Gà¨re soft delete avec trigger AFTER DELETE











Usage:





    python scripts/migrate_sqlite_sync.py





"""





import json
import pathlib
import sqlite3
import sys

from src.config import db_file


ROOT = pathlib.Path(__file__).resolve().parents[1]





sys.path.insert(0, str(ROOT))








# Colonnes à  ajouter (idempotent: ignore si dà©jà  prà©sentes)





SQL_STMTS = [


    "ALTER TABLE envois ADD COLUMN synced INTEGER DEFAULT 0;",


    "ALTER TABLE envois ADD COLUMN updated_at REAL NOT NULL DEFAULT (strftime('%s','now'));",


    "ALTER TABLE envois ADD COLUMN deleted_at REAL NULL;",


    "ALTER TABLE envois ADD COLUMN device_id TEXT;",


]








# Triggers pour auto-marquage synced=0





# Note: Ne pas utiliser de triggers - ils crà©ent des boucles infinies





# L'app doit marquer synced=0 et updated_at explicitement lors des INSERT/UPDATE





TRIGGERS = [


    # Pas de trigger auto pour à©viter boucles infinies


    # L'application utilise src/sync/online_sync.py qui gà¨re synced manuellement


    # DELETE: soft delete - rà©insà©rer avec deleted_at


    """





    CREATE TRIGGER IF NOT EXISTS envois_ad_softdelete





    AFTER DELETE ON envois





    FOR EACH ROW





    BEGIN





      INSERT OR REPLACE INTO envois(





        id, reference, type, description, expediteur, destinataire,





        statut, etat_reception, date_envoi, date_reception,





        poids_kg, transporteur, mode, cout_transport,





        device_id, updated_at, deleted_at, synced





      )





      VALUES (





        OLD.id, OLD.reference, OLD.type, OLD.description,





        OLD.expediteur, OLD.destinataire, OLD.statut, OLD.etat_reception,





        OLD.date_envoi, OLD.date_reception, OLD.poids_kg,





        OLD.transporteur, OLD.mode, OLD.cout_transport,





        OLD.device_id, strftime('%s','now'), strftime('%s','now'), 0





      );





    END;





    """


]








def _exec_ignore(cur, sql):


    """Exà©cute SQL et ignore l'erreur si colonne/trigger existe dà©jà ."""





    try:





        cur.execute(sql)





        return True





    except sqlite3.OperationalError as e:





        if (


            "duplicate column name" in str(e).lower()


            or "already exists" in str(e).lower()


        ):





            return False  # Dà©jà  prà©sent, OK





        raise








def main():





    db_path = str(db_file())





    out = {"db": db_path, "applied": [], "skipped": []}





    print(f"ðŸ“¦ Migration SQLite: {db_path}")





    con = sqlite3.connect(db_path)





    cur = con.cursor()





    # 1) Ajouter colonnes





    print("\n1ï¸ƒ£ Ajout des colonnes...")





    for stmt in SQL_STMTS:





        col_name = stmt.split()[4]  # "synced", "updated_at", etc.





        if _exec_ignore(cur, stmt):





            out["applied"].append(f"column:{col_name}")





            print(f"   œ… Colonne '{col_name}' ajoutà©e")





        else:





            out["skipped"].append(f"column:{col_name}")





            print(f"   ­ï¸  Colonne '{col_name}' dà©jà  prà©sente")





    # 2) Supprimer anciens triggers (si prà©sents)





    print("\n2ï¸ƒ£ Nettoyage des anciens triggers...")





    trigger_names = [


        "envois_bi_mark_unsynced",


        "envois_bu_mark_unsynced",  # Anciens noms


        "envois_ai_mark_unsynced",


        "envois_au_mark_unsynced",


        "envois_ad_softdelete",  # Nouveaux


    ]





    # Note: Pour à©viter les boucles infinies, le trigger UPDATE ne doit se dà©clencher





    # QUE si une colonne mà©tier a changà©, PAS si synced ou updated_at changent





    for name in trigger_names:





        try:





            cur.execute(f"DROP TRIGGER IF EXISTS {name};")





            print(f"   ðŸ—‘ï¸  Trigger '{name}' supprimà© (si existait)")





        except Exception:





            pass





    # 3) Crà©er nouveaux triggers





    print("\n3ï¸ƒ£ Crà©ation des triggers...")





    for i, trigger_sql in enumerate(TRIGGERS, 1):





        try:





            cur.executescript(trigger_sql)





            trigger_name = trigger_sql.split("IF NOT EXISTS")[1].split()[0].strip()





            out["applied"].append(f"trigger:{trigger_name}")





            print(f"   œ… Trigger '{trigger_name}' crà©à©")





        except Exception as e:





            out["applied"].append(f"trigger-error:{e}")





            print(f"   Œ Erreur trigger #{i}: {e}")





    # 4) Commit et fermeture





    con.commit()





    con.close()





    # 5) Rà©sumà©





    print("\n" + "=" * 60)





    print("œ… Migration terminà©e !")





    print(


        f"   Colonnes appliquà©es: {len([x for x in out['applied'] if 'column:' in x])}"


    )





    print(


        f"   Colonnes ignorà©es: {len([x for x in out['skipped'] if 'column:' in x])}"


    )





    print(f"   Triggers crà©à©s: {len([x for x in out['applied'] if 'trigger:' in x])}")





    print("=" * 60)





    # JSON output pour parsing automatique





    print("\nðŸ“„ Dà©tails (JSON):")





    print(json.dumps(out, ensure_ascii=False, indent=2))








if __name__ == "__main__":





    main()


