# -*- coding: utf-8 -*-
updated_at TEXT
);
"""
),


# Table des utilisateurs (optionnelle, pour rôles/app)
(
"utilisateurs",
"""
CREATE TABLE IF NOT EXISTS utilisateurs (
id TEXT PRIMARY KEY,
nom TEXT NOT NULL,
role TEXT, -- admin / agent / viewer
email TEXT,
telephone TEXT,
actif INTEGER NOT NULL DEFAULT 1,
created_at TEXT DEFAULT (datetime('now')),
updated_at TEXT
);
"""
),


# Table de métadonnées (pour versionner le schéma)
(
"meta",
"""
CREATE TABLE IF NOT EXISTS meta (
key TEXT PRIMARY KEY,
value TEXT
);
"""
),
]


SQL_INDEXES = [
("idx_envois_statut", "CREATE INDEX IF NOT EXISTS idx_envois_statut ON envois(statut)"),
("idx_envois_date_prevue", "CREATE INDEX IF NOT EXISTS idx_envois_date_prevue ON envois(date_prevue)"),
("idx_envois_dest", "CREATE INDEX IF NOT EXISTS idx_envois_dest ON envois(destinataire)"),
("idx_envois_date_envoi", "CREATE INDEX IF NOT EXISTS idx_envois_date_envoi ON envois(date_envoi)")
]


# --- Fonctions utilitaires --------------------------------------------------


def _exec_many(cur: sqlite3.Cursor, statements: list[tuple[str, str]] | list[tuple[str, str, str]]):
for name, sql in statements:
cur.execute(sql)




def apply_schema(db_path: Path | str | None = None) -> Path:
"""Crée/Met à niveau le schéma dans la base SQLite locale."""
path = Path(db_path) if db_path else db_file()
path.parent.mkdir(parents=True, exist_ok=True)


with sqlite3.connect(path) as conn:
cur = conn.cursor()
# Journal WAL pour meilleures perfs en écriture simultanée
cur.execute("PRAGMA journal_mode=WAL;")
cur.execute("PRAGMA foreign_keys=ON;")


# Tables
_exec_many(cur, SQL_CREATE_TABLES)


# Index
for name, sql in SQL_INDEXES:
cur.execute(sql)


# Version de schéma
cur.execute("INSERT OR REPLACE INTO meta(key, value) VALUES(?, ?)", ("schema_version", str(SCHEMA_VERSION)))
cur.execute("INSERT OR REPLACE INTO meta(key, value) VALUES(?, ?)", ("updated_at", datetime.utcnow().isoformat(timespec='seconds')))


conn.commit()


return path




if __name__ == "__main__":
db_path = apply_schema()
print("[schema] Schéma appliqué sur:", db_path)