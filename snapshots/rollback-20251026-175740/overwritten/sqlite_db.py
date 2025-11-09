




import sqlite3
from pathlib import Path

from src.config import SQLITE_PATH


def get_conn():





    db_path = SQLITE_PATH





    # guard: if config accidentally points to a .py file, fall back to 'roma.db'





    try:





        if isinstance(db_path, (str, Path)) and str(db_path).lower().endswith(".py"):





            db_path = Path("roma.db")





    except Exception:





        db_path = Path("roma.db")





    conn = sqlite3.connect(str(db_path))





    conn.row_factory = sqlite3.Row





    return conn








def migrate():





    conn = get_conn()





    c = conn.cursor()





    # Table principale "envois" (schà©ma à©tendu pour couvrir toutes les colonnes visibles en UI)





    c.execute(


        """





    CREATE TABLE IF NOT EXISTS envois (





        id TEXT PRIMARY KEY,





        type TEXT,





        reference TEXT,





        description TEXT,





        expediteur TEXT,





        destinataire TEXT,





        adresse TEXT,





        date_envoi TEXT,





        statut TEXT,





        quantite_prevue REAL,





        quantite_recue REAL,





        ecart REAL,





        receptionnaire TEXT,





        date_reception TEXT,





        commentaire_reception TEXT,





        etat_reception TEXT,





        date_prevue TEXT,





        poids_kg REAL,





        poids REAL,





        transporteur TEXT,





        mode TEXT,





        cout_transport REAL,





        cout REAL,





        created_at TEXT,





        updated_at REAL





    )"""


    )





    # Si la table existe dà©jà  avec un ancien schà©ma minimal, ajouter les colonnes manquantes





    def _ensure_columns(table: str, cols: list[tuple[str, str]]):





        cur = conn.cursor()





        info = cur.execute(f"PRAGMA table_info({table})").fetchall()





        existing = {row[1] for row in info}  # row[1] = name





        for name, coltype in cols:





            if name not in existing:





                cur.execute(f"ALTER TABLE {table} ADD COLUMN {name} {coltype}")





    _ensure_columns(


        "envois",


        [


            ("type", "TEXT"),


            ("reference", "TEXT"),


            ("description", "TEXT"),


            ("expediteur", "TEXT"),


            ("destinataire", "TEXT"),


            ("adresse", "TEXT"),


            ("date_envoi", "TEXT"),


            ("statut", "TEXT"),


            ("quantite_prevue", "REAL"),


            ("quantite_recue", "REAL"),


            ("ecart", "REAL"),


            ("receptionnaire", "TEXT"),


            ("date_reception", "TEXT"),


            ("commentaire_reception", "TEXT"),


            ("etat_reception", "TEXT"),


            ("date_prevue", "TEXT"),


            ("poids_kg", "REAL"),


            ("poids", "REAL"),


            ("transporteur", "TEXT"),


            ("mode", "TEXT"),


            ("cout_transport", "REAL"),


            ("created_at", "TEXT"),


            ("cout", "REAL"),


            ("updated_at", "REAL"),


        ],


    )





    # Outbox





    c.execute(


        """





    CREATE TABLE IF NOT EXISTS outbox (





        id INTEGER PRIMARY KEY AUTOINCREMENT,





        op TEXT NOT NULL,





        payload_json TEXT NOT NULL,





        payload TEXT,





        table_name TEXT,





        last_error TEXT,





        next_attempt_at INTEGER NOT NULL DEFAULT (strftime('%s','now')),





        status TEXT NOT NULL DEFAULT 'queued',





        created_at INTEGER NOT NULL DEFAULT (strftime('%s','now')),





        updated_at INTEGER NOT NULL DEFAULT (strftime('%s','now')),





        retries INTEGER NOT NULL DEFAULT 0





    )"""


    )





    _ensure_columns(


        "outbox",


        [


            ("payload_json", "TEXT"),


            ("payload", "TEXT"),


            ("table_name", "TEXT"),


            ("last_error", "TEXT"),


            ("next_attempt_at", "INTEGER"),


            ("status", "TEXT"),


            ("created_at", "INTEGER"),


            ("updated_at", "INTEGER"),


            ("retries", "INTEGER"),


        ],


    )





    info_outbox = conn.cursor().execute("PRAGMA table_info(outbox)").fetchall()





    if any(row[1] == "count" for row in info_outbox) and not any(


        row[1] == "retries" for row in info_outbox


    ):





        try:





            conn.cursor().execute("ALTER TABLE outbox RENAME COLUMN count TO retries")





            # FIX: outbox count†’retries





        except Exception:





            pass





    # Archives: shipments archived after 3 days in status "Conforme"





    # Use TEXT PRIMARY KEY to reuse the envoi UUID as the archive id for traceability





    c.execute(


        """





    CREATE TABLE IF NOT EXISTS archives (





        id TEXT PRIMARY KEY,





        reference TEXT,





        expediteur TEXT,





        destinataire TEXT,





        statut TEXT,





        etat_reception TEXT,





        date_envoi TEXT,





        date_reception TEXT,





        date_archivage TEXT,





        poids REAL,





        transporteur TEXT,





        mode TEXT,





        cout_transport REAL,





        synced INTEGER DEFAULT 0





    )"""


    )





    # Index utiles





    c.execute("CREATE INDEX IF NOT EXISTS idx_outbox_status ON outbox(status)")





    c.execute("CREATE INDEX IF NOT EXISTS idx_envois_updated ON envois(updated_at)")





    c.execute("CREATE INDEX IF NOT EXISTS idx_envois_statut ON envois(statut)")





    c.execute(


        "CREATE INDEX IF NOT EXISTS idx_envois_date_prevue ON envois(date_prevue)"


    )





    c.execute("CREATE INDEX IF NOT EXISTS idx_archives_statut ON archives(statut)")





    c.execute(


        "CREATE INDEX IF NOT EXISTS idx_archives_date_archivage ON archives(date_archivage)"


    )





    conn.commit()





    conn.close()








if __name__ == "__main__":





    # exemple de point d€™entrà©e maintenance/migration





    try:





        migrate()





        print("Migrations SQLite exà©cutà©es.")





    except Exception:





        import traceback





        traceback.print_exc()


