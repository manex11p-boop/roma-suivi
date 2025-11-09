# fix_db_encoding.py
import os
import sys


sys.path.append(os.path.dirname(os.path.dirname(__file__)))
import sqlite3

from ui_text import fix_mojibake


DB = "envois.db"  # adapte si besoin

FIELDS = [
    "type",
    "description",
    "expediteur",
    "destinataire",
    "adresse",
    "etat_reception",
    "receptionnaire",
    "mode",
    "transporteur",
    "commentaire_reception",
    "statut",
]


def run():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [r[0] for r in c.fetchall() if "envoi" in r[0].lower() or "user" in r[0].lower()]
    for t in tables:
        # lire
        c.execute(f"SELECT rowid, * FROM {t}")
        rows = c.fetchall()
        cols = [d[0] for d in c.description]
        fixes = 0
        for r in rows:
            rowid = r[0]
            data = dict(zip(cols, r[1:]))
            changed = False
            for f in FIELDS:
                if f in data and isinstance(data[f], str):
                    newv = fix_mojibake(data[f])
                    if newv != data[f]:
                        data[f] = newv
                        changed = True
            if changed:
                sets = ", ".join([f"{k}=?" for k in FIELDS if k in data])
                params = [data[k] for k in FIELDS if k in data]
                params.append(rowid)
                c.execute(f"UPDATE {t} SET {sets} WHERE rowid=?", params)
                fixes += 1
        if fixes:
            print(f"Table {t}: {fixes} lignes corrigées")
    conn.commit()
    conn.close()


if __name__ == "__main__":
    run()
