




# tools/migrate_sqlite_envois.py





import os
import sqlite3
import sys
import textwrap


DB = os.environ.get("ROMA_DB", "roma.db")





TABLE = "envois"








def colnames(cur, table):





    cur.execute(f"PRAGMA table_info({table})")





    return [r[1] for r in cur.fetchall()]








def has_column(cur, table, name):





    return name in colnames(cur, table)








def try_rename(cur, table, old, new):





    try:





        cur.execute(f'ALTER TABLE {table} RENAME COLUMN "{old}" TO "{new}";')





        return True





    except sqlite3.DatabaseError:





        return False








def create_compat_view_if_wanted(cur, enabled=True):





    if not enabled:





        return





    cur.execute("DROP VIEW IF EXISTS envois_compat;")





    cur.execute(


        textwrap.dedent(


            """





        CREATE VIEW envois_compat AS





        SELECT





          id, type, description, expediteur, destinataire, adresse,





          date_envoi, statut,





          qte_prevue   AS quantite_prevue,





          qte_recue    AS quantite_receptionnee,





          ecart, delai_calcule, receptionnaire, date_reception, commentaire_reception,





          created_at, updated_at





        FROM envois;





    """


        )


    )








def migrate(create_compat_view=True):





    if not os.path.exists(DB):





        print(f"[MIGRATE] Base SQLite introuvable: {DB}")





        sys.exit(1)





    con = sqlite3.connect(DB)





    cur = con.cursor()





    cur.execute("PRAGMA foreign_keys=off;")





    # Table prà©sente ?





    cur.execute(


        "SELECT name FROM sqlite_master WHERE type='table' AND name=?;", (TABLE,)


    )





    row = cur.fetchone()





    if not row:





        print("[MIGRATE] Table 'envois' absente €” rien à  faire.")





        con.close()





        return





    before_cols = colnames(cur, TABLE)





    need_rebuild = False





    # Essayer de renommer (SQLite >= 3.25)





    if has_column(cur, TABLE, "quantite_receptionnee"):





        if not try_rename(cur, TABLE, "quantite_receptionnee", "qte_recue"):





            need_rebuild = True





    elif has_column(cur, TABLE, "quantite_recue"):





        if not try_rename(cur, TABLE, "quantite_recue", "qte_recue"):





            need_rebuild = True





    if has_column(cur, TABLE, "quantite_prevue"):





        if not try_rename(cur, TABLE, "quantite_prevue", "qte_prevue"):





            need_rebuild = True





    if need_rebuild:





        # Reconstruction propre





        cur.execute("BEGIN TRANSACTION;")





        cur.execute(


            """





            CREATE TABLE IF NOT EXISTS envois_new (





              id TEXT PRIMARY KEY,





              type TEXT, description TEXT, expediteur TEXT, destinataire TEXT, adresse TEXT,





              date_envoi TEXT, statut TEXT,





              qte_prevue REAL, qte_recue REAL, ecart REAL,





              delai_calcule INTEGER, receptionnaire TEXT, date_reception TEXT, commentaire_reception TEXT,





              created_at TEXT, updated_at TEXT





            );





        """


        )





        cols = colnames(cur, TABLE)





        sel_qte_prev = "qte_prevue" if "qte_prevue" in cols else "quantite_prevue"





        sel_qte_rec = (


            "qte_recue"


            if "qte_recue" in cols


            else (


                "quantite_recue"


                if "quantite_recue" in cols


                else "quantite_receptionnee"


            )


        )





        cur.execute(


            f"""





            INSERT INTO envois_new





            (id,type,description,expediteur,destinataire,adresse,date_envoi,statut,





             qte_prevue,qte_recue,ecart,delai_calcule,receptionnaire,date_reception,commentaire_reception,





             created_at,updated_at)





            SELECT





             id,type,description,expediteur,destinataire,adresse,date_envoi,statut,





             {sel_qte_prev},{sel_qte_rec},ecart,delai_calcule,receptionnaire,date_reception,commentaire_reception,





             created_at,updated_at





            FROM envois;





        """


        )





        cur.execute("ALTER TABLE envois RENAME TO envois_bak_legacy;")





        cur.execute("ALTER TABLE envois_new RENAME TO envois;")





        con.commit()





        print(


            "[MIGRATE] Table reconstruite †’ colonnes normalisà©es (qte_prevue/qte_recue)."


        )





    else:





        con.commit()





        print("[MIGRATE] Renames directs appliquà©s (qte_prevue/qte_recue).")





    # Vue de compat (optionnelle)





    create_compat_view_if_wanted(cur, enabled=create_compat_view)





    con.commit()





    after_cols = colnames(cur, "envois")





    cur.execute("SELECT COUNT(*) FROM envois;")





    cnt = cur.fetchone()[0]





    print("[MIGRATE] Lignes envois:", cnt)





    print("[MIGRATE] Avant  :", before_cols)





    print("[MIGRATE] Aprà¨s  :", after_cols)





    con.execute("PRAGMA foreign_keys=on;")





    con.close()








if __name__ == "__main__":





    # Par dà©faut, on crà©e la vue de compat. Passer NO_COMPAT dans l'env pour la dà©sactiver.





    create_compat = os.environ.get("NO_COMPAT", "0") not in ("1", "true", "TRUE")





    migrate(create_compat_view=create_compat)


