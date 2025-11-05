# -*- coding: utf-8 -*-
# datastore_sqlite.py €” Offline€‘first (SQLite) avec file de synchro Supabase (optionnelle)
# -*- coding: utf-8 -*-

from __future__ import annotations
import os
import json
import sqlite3
import threading
import time
import secrets
import hashlib
from datetime import datetime
from typing import Any, Dict, List, Tuple, Optional

try:
    from supabase import create_client  # supabase-py v2
except Exception:
    create_client = None  # facultatif

# ---------------------- Utilitaires ----------------------


def utc_now_str() -> str:
    return datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")


_DEF_HEADERS = [
    "ID",
    "Type",
    "Description",
    "Expà©diteur",
    "Destinataire",
    "Adresse",
    "Date d'envoi",
    "Statut",
    "Qtà© prà©vue",
    "Qtà© reà§ue",
    "à‰cart",
    "Dà©lai (calculà©)",
    "Rà©ceptionnaire",
    "Date de rà©ception",
    "Commentaire rà©ception",
    "à‰tat rà©ception",
    "Date prà©vue",
    "Poids (kg)",
    "Transporteur",
    "Mode",
    "Coà»t transport",
]

# Correspondance champs API interne <-> colonnes SQLite
_COLS = [
    ("id", "TEXT PRIMARY KEY"),
    ("type_envoi", "TEXT"),
    ("description", "TEXT"),
    ("expediteur", "TEXT"),
    ("destinataire", "TEXT"),
    ("adresse", "TEXT"),
    ("date_envoi", "TEXT"),
    ("statut", "TEXT"),
    ("quantite_prevue", "INTEGER"),
    ("qte_recue", "INTEGER"),
    ("ecart", "INTEGER"),
    ("receptionnaire", "TEXT"),
    ("date_reception", "TEXT"),
    ("commentaire_recep", "TEXT"),
    ("etat_recep", "TEXT"),
    ("date_prevue", "TEXT"),
    ("poids_kg", "REAL"),
    ("transporteur", "TEXT"),
    ("mode_transport", "TEXT"),
    ("cout_transport", "REAL"),
    ("updated_at", "TEXT NOT NULL"),
]

_SQLITE_ENVOIS_ORDER_FOR_UI = [
    # Ordre des colonnes retournà©es pour matcher _DEF_HEADERS
    "id",
    "type_envoi",
    "description",
    "expediteur",
    "destinataire",
    "adresse",
    "date_envoi",
    "statut",
    "quantite_prevue",
    "qte_recue",
    "ecart",
    # "Dà©lai (calculà©)" (placeholder vide)
    "receptionnaire",
    "date_reception",
    "commentaire_recep",
    "etat_recep",
    "date_prevue",
    "poids_kg",
    "transporteur",
    "mode_transport",
    "cout_transport",
]

_USER_COLS = [
    ("username", "TEXT PRIMARY KEY"),
    ("pwd_hash", "TEXT NOT NULL"),
    ("salt", "TEXT NOT NULL"),
    ("level", "INTEGER NOT NULL"),
    ("created", "TEXT NOT NULL"),
]

_QUEUE_COLS = [
    ("qid", "TEXT PRIMARY KEY"),
    ("op", "TEXT NOT NULL"),  # CREATE / UPDATE / UPSERT / DELETE
    ("table_name", "TEXT NOT NULL"),  # envois | users
    ("ref_id", "TEXT"),
    ("payload", "TEXT"),
    ("created_at", "TEXT NOT NULL"),
    ("synced", "INTEGER NOT NULL DEFAULT 0"),
    ("attempts", "INTEGER NOT NULL DEFAULT 0"),
    ("last_error", "TEXT"),
]

_META_COLS = [("key", "TEXT PRIMARY KEY"), ("value", "TEXT")]

# ---------------------- DataStore ----------------------


class DataStore:
    """Stockage local SQLite + file de synchro vers Supabase (si configurà©).

    API utilisà©e par votre UI:
      - get_all_envois() -> (rows, headers)
      - create_envoi(payload) -> (ok, err)
      - update_envoi(id, updates) -> (ok, err)
      - delete_envoi(id) -> (ok, err)
      - get_users() -> List[[username, level, created]]
      - create_user(username, pwd, level) -> (ok, err)
      - update_user(username, new_pwd, new_level) -> (ok, err)
      - delete_user(username) -> (ok, err)
      - check_login(username, pwd) -> (ok, level)
      - start_sync() / stop_sync()
      - sync_state() -> dict(status=..., queue=..., last_push=..., last_pull=...)
    """

    def __init__(self, db_path: str):
        self.db_path = db_path
        self._lock = threading.RLock()
        self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._init_schema()

        # Supabase (optionnel)
        self.sb = None
        self._online = False
        self._sync_thread: Optional[threading.Thread] = None
        self._stop_evt = threading.Event()
        self._last_push_ok = None
        self._last_pull_ok = None

        url = os.getenv("SUPABASE_URL", "").strip()
        key = os.getenv("SUPABASE_ANON_KEY", "").strip()
        if create_client and url.startswith("https://") and len(key.split(".")) == 3:
            try:
                self.sb = create_client(url, key)
            except Exception:
                self.sb = None

    # ---------------- Schema ----------------
    def _init_schema(self):
        cur = self._conn.cursor()
        # envois
        cols_sql = ",".join([f"{n} {t}" for n, t in _COLS])
        cur.execute(f"CREATE TABLE IF NOT EXISTS envois ({cols_sql})")
        # users
        cols_user_sql = ",".join([f"{n} {t}" for n, t in _USER_COLS])
        cur.execute(f"CREATE TABLE IF NOT EXISTS users ({cols_user_sql})")
        # queue
        cols_q_sql = ",".join([f"{n} {t}" for n, t in _QUEUE_COLS])
        cur.execute(f"CREATE TABLE IF NOT EXISTS ops_queue ({cols_q_sql})")
        # meta
        cols_m_sql = ",".join([f"{n} {t}" for n, t in _META_COLS])
        cur.execute(f"CREATE TABLE IF NOT EXISTS meta ({cols_m_sql})")
        # 🛑 MIGRATION CRITIQUE : Ajout colonne commentaire_recp pour résolution administrative
        self._migrate_add_commentaire_recp_column(cur)

        # index là©gers (après migration des colonnes)
        try:
            cur.execute(
                "CREATE INDEX IF NOT EXISTS idx_envois_updated ON envois(updated_at)"
            )
        except sqlite3.OperationalError:
            # Ignore si la colonne updated_at n'existe pas encore
            pass
        cur.execute("CREATE INDEX IF NOT EXISTS idx_queue_synced ON ops_queue(synced)")

        self._conn.commit()

    def _migrate_add_commentaire_recp_column(self, cursor):
        """
        🛑 MIGRATION CRITIQUE : Ajoute la colonne commentaire_recp si elle n'existe pas.
        Cette fonction résout définitivement l'erreur 'no such column commentaire_recp'.
        """
        try:
            # Tentative d'ajout de la colonne commentaire_recp
            cursor.execute("ALTER TABLE envois ADD COLUMN commentaire_recp TEXT NULL")
            print("[MIGRATION DB OK] Colonne 'commentaire_recp' ajoutée avec succès.")
        except sqlite3.OperationalError as e:
            error_msg = str(e).lower()
            if "duplicate column name" in error_msg or "already exists" in error_msg:
                print("[MIGRATION DB SKIP] Colonne 'commentaire_recp' existe déjà.")
            else:
                print(
                    f"[MIGRATION DB WARNING] Erreur lors de l'ajout de la colonne: {e}"
                )
        except Exception as e:
            print(
                f"[MIGRATION DB ERROR] Erreur critique lors de l'ajout de commentaire_recp: {e}"
            )

        # Vérification finale que la colonne existe bien
        try:
            cursor.execute("PRAGMA table_info(envois)")
            columns = [row[1] for row in cursor.fetchall()]
            if "commentaire_recp" in columns:
                print(
                    "[MIGRATION DB VALIDATION] Colonne commentaire_recp confirmée présente."
                )
            else:
                print(
                    "[MIGRATION DB FAILED] Colonne commentaire_recp toujours manquante !"
                )
        except Exception as e:
            print(f"[MIGRATION DB ERROR] Impossible de vérifier la colonne: {e}")

    # ---------------- Utilities ----------------
    def close(self):
        try:
            self.stop_sync()
        finally:
            self._conn.close()

    def _hash_pwd(self, pwd: str, salt: str) -> str:
        return hashlib.sha256((salt + pwd).encode("utf-8")).hexdigest()

    def _enqueue(
        self, op: str, table: str, ref_id: str, payload: Optional[Dict[str, Any]] = None
    ):
        qid = secrets.token_hex(12)
        with self._lock:
            self._conn.execute(
                "INSERT INTO ops_queue(qid, op, table_name, ref_id, payload, created_at, synced, attempts) VALUES(?,?,?,?,?,?,0,0)",
                (qid, op, table, ref_id, json.dumps(payload or {}), utc_now_str()),
            )
            self._conn.commit()

    def _get_meta(self, key: str, default: str = "") -> str:
        with self._lock:
            cur = self._conn.execute("SELECT value FROM meta WHERE key=?", (key,))
            row = cur.fetchone()
            return row[0] if row else default

    def _set_meta(self, key: str, value: str):
        with self._lock:
            self._conn.execute(
                "INSERT INTO meta(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                (key, value),
            )
            self._conn.commit()

    # ---------------- Users ----------------
    def get_users(self) -> List[List[Any]]:
        with self._lock:
            cur = self._conn.execute(
                "SELECT username, level, created FROM users ORDER BY username ASC"
            )
            return [[r[0], int(r[1]), r[2]] for r in cur.fetchall()]

    def create_user(
        self, username: str, pwd: str, level: int
    ) -> Tuple[bool, Optional[str]]:
        if not username or not pwd:
            return False, "Identifiant et mot de passe requis"
        salt = secrets.token_hex(8)
        pwd_hash = self._hash_pwd(pwd, salt)
        created = utc_now_str()
        try:
            with self._lock:
                self._conn.execute(
                    "INSERT INTO users(username, pwd_hash, salt, level, created) VALUES(?,?,?,?,?)",
                    (username, pwd_hash, salt, int(level or 0), created),
                )
                self._conn.commit()
            # (optionnel) file de sync users si souhaità© plus tard
            return True, None
        except sqlite3.IntegrityError:
            return False, "Utilisateur dà©jà  existant"
        except Exception as e:
            return False, str(e)

    def update_user(
        self, username: str, new_pwd: str, new_level: int
    ) -> Tuple[bool, Optional[str]]:
        try:
            with self._lock:
                if new_pwd:
                    salt = secrets.token_hex(8)
                    pwd_hash = self._hash_pwd(new_pwd, salt)
                    self._conn.execute(
                        "UPDATE users SET pwd_hash=?, salt=?, level=? WHERE username=?",
                        (pwd_hash, salt, int(new_level or 0), username),
                    )
                else:
                    self._conn.execute(
                        "UPDATE users SET level=? WHERE username=?",
                        (int(new_level or 0), username),
                    )
                self._conn.commit()
            return True, None
        except Exception as e:
            return False, str(e)

    def delete_user(self, username: str) -> Tuple[bool, Optional[str]]:
        try:
            with self._lock:
                self._conn.execute("DELETE FROM users WHERE username=?", (username,))
                self._conn.commit()
            return True, None
        except Exception as e:
            return False, str(e)

    def check_login(self, username: str, pwd: str) -> Tuple[bool, int]:
        with self._lock:
            cur = self._conn.execute(
                "SELECT pwd_hash, salt, level FROM users WHERE username=?", (username,)
            )
            row = cur.fetchone()
            if not row:
                return False, 0
            ok = self._hash_pwd(pwd, row[1]) == row[0]
            return (True, int(row[2])) if ok else (False, 0)

    # ---------------- Envois ----------------
    def get_all_envois(self) -> Tuple[List[List[Any]], List[str]]:
        """Retourne (rows, headers) €” rows dans l'ordre attendu par l'UI (_DEF_HEADERS)."""
        with self._lock:
            cur = self._conn.execute(
                "SELECT "
                + ",".join(_SQLITE_ENVOIS_ORDER_FOR_UI)
                + ", updated_at FROM envois ORDER BY date_envoi DESC"
            )
            out: List[List[Any]] = []
            for r in cur.fetchall():
                # Insà¨re une colonne vide pour "Dà©lai (calculà©)" à  l'index 11
                row = [
                    r["id"],
                    r["type_envoi"],
                    r["description"],
                    r["expediteur"],
                    r["destinataire"],
                    r["adresse"],
                    r["date_envoi"],
                    r["statut"],
                    r["quantite_prevue"],
                    r["qte_recue"],
                    r["ecart"],
                    "",  # dà©lai calculà© par l'UI
                    r["receptionnaire"],
                    r["date_reception"],
                    r["commentaire_recep"],
                    r["etat_recep"],
                    r["date_prevue"],
                    r["poids_kg"],
                    r["transporteur"],
                    r["mode_transport"],
                    r["cout_transport"],
                ]
                out.append(row)
            return out, list(_DEF_HEADERS)

    def create_envoi(self, payload: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
        p = dict(payload)
        if not p.get("id"):
            return False, "ID manquant"
        p.setdefault("date_envoi", utc_now_str())
        p.setdefault("statut", "En attente")
        # Normalisation défensive
        if "quantite_receptionnee" in p and "qte_recue" not in p:
            p["qte_recue"] = p.pop("quantite_receptionnee")

        p.setdefault("quantite_prevue", 0)
        p.setdefault("qte_recue", 0)
        p.setdefault(
            "ecart",
            int(p.get("quantite_prevue", 0)) - int(p.get("qte_recue", 0)),
        )
        p["updated_at"] = utc_now_str()
        try:
            with self._lock:
                cols = [c[0] for c in _COLS]
                vals = [p.get(c) for c in cols]
                qmarks = ",".join(["?"] * len(cols))
                self._conn.execute(
                    f"INSERT INTO envois({','.join(cols)}) VALUES({qmarks})", vals
                )
                self._conn.commit()
            self._enqueue("UPSERT", "envois", p["id"], p)
            return True, None
        except sqlite3.IntegrityError:
            # existe dà©jà  †’ on fait un upsert local
            try:
                self.update_envoi(p["id"], p)
                return True, None
            except Exception as e:
                return False, str(e)
        except Exception as e:
            return False, str(e)

    def update_envoi(
        self, envoi_id: str, updates: Dict[str, Any]
    ) -> Tuple[bool, Optional[str]]:
        if not envoi_id:
            return False, "ID requis"
        updates = dict(updates)
        updates["updated_at"] = utc_now_str()
        try:
            with self._lock:
                # construit SET dynamique
                allowed = set(c[0] for c in _COLS if c[0] != "id")
                sets = []
                vals: List[Any] = []
                for k, v in updates.items():
                    if k in allowed:
                        sets.append(f"{k}=?")
                        vals.append(v)
                if not sets:
                    return True, None
                vals.append(envoi_id)
                sql = f"UPDATE envois SET {', '.join(sets)} WHERE id=?"
                self._conn.execute(sql, vals)
                self._conn.commit()
            # file de synchro
            ups = dict(updates)
            ups["id"] = envoi_id
            self._enqueue("UPSERT", "envois", envoi_id, ups)
            return True, None
        except Exception as e:
            return False, str(e)

    def delete_envoi(self, envoi_id: str) -> Tuple[bool, Optional[str]]:
        try:
            with self._lock:
                self._conn.execute("DELETE FROM envois WHERE id=?", (envoi_id,))
                self._conn.commit()
            self._enqueue("DELETE", "envois", envoi_id, {"id": envoi_id})
            return True, None
        except Exception as e:
            return False, str(e)

    def get_commentaire_recp_by_id(self, envoi_id: str) -> Optional[str]:
        """
        Récupère uniquement le commentaire de réception pour un envoi spécifique.
        Utilisé pour la priorité administrative dans le calcul de statut.
        """
        if not envoi_id:
            return None
        try:
            with self._lock:
                cur = self._conn.execute(
                    "SELECT commentaire_recp FROM envois WHERE id=?", (envoi_id,)
                )
                row = cur.fetchone()
                return row[0] if row and row[0] else None
        except Exception as e:
            print(
                f"Erreur lors de la récupération de commentaire_recp pour {envoi_id}: {e}"
            )
            return None

    # ---------------- Sync ----------------
    def start_sync(self):
        if self._sync_thread and self._sync_thread.is_alive():
            return
        self._stop_evt.clear()
        self._sync_thread = threading.Thread(target=self._sync_loop, daemon=True)
        self._sync_thread.start()

    def stop_sync(self):
        self._stop_evt.set()
        if self._sync_thread and self._sync_thread.is_alive():
            self._sync_thread.join(timeout=1.5)

    def sync_state(self) -> Dict[str, Any]:
        with self._lock:
            cur = self._conn.execute("SELECT COUNT(*) FROM ops_queue WHERE synced=0")
            q = cur.fetchone()[0]
        return {
            "online": bool(self.sb) and self._online,
            "queue": int(q),
            "last_push": self._last_push_ok,
            "last_pull": self._last_pull_ok,
        }

    def _sync_loop(self):
        # cadence là©gà¨re pour à©viter de gêner l'UI
        while not self._stop_evt.is_set():
            try:
                if not self.sb:
                    self._online = False
                    time.sleep(2.0)
                    continue
                self._push_queue()
                self._pull_changes()
                self._online = True
            except Exception:
                self._online = False
            finally:
                time.sleep(2.0)

    def _push_queue(self):
        with self._lock:
            cur = self._conn.execute(
                "SELECT qid, op, table_name, ref_id, payload, attempts FROM ops_queue WHERE synced=0 ORDER BY created_at ASC LIMIT 50"
            )
            rows = cur.fetchall()
        if not rows:
            return
        for r in rows:
            qid, op, table_name, ref_id, payload_json, attempts = r
            try:
                payload = json.loads(payload_json) if payload_json else {}
                if table_name == "envois":
                    tbl = self.sb.table("envois")
                else:
                    # on ne synchronise pas encore les users (à©tape 1)
                    self._mark_queue(
                        qid, ok=False, err="Table non supportà©e pour sync"
                    )
                    continue

                if op in ("CREATE", "UPDATE", "UPSERT"):
                    # upsert (id) €” nà©cessite que la table supabase ait 'id' PRIMARY KEY et 'updated_at'
                    tbl.upsert(payload, on_conflict="id").execute()
                elif op == "DELETE":
                    tbl.delete().eq("id", ref_id).execute()
                else:
                    raise RuntimeError(f"Op inconnu: {op}")

                self._mark_queue(qid, ok=True)
                self._last_push_ok = utc_now_str()
            except Exception as e:
                self._mark_queue(qid, ok=False, err=str(e))

    def _mark_queue(self, qid: str, ok: bool, err: Optional[str] = None):
        with self._lock:
            if ok:
                self._conn.execute(
                    "UPDATE ops_queue SET synced=1, last_error=NULL WHERE qid=?", (qid,)
                )
            else:
                self._conn.execute(
                    "UPDATE ops_queue SET attempts=attempts+1, last_error=? WHERE qid=?",
                    (err, qid),
                )
            self._conn.commit()

    def _pull_changes(self):
        # Optionnel : rà©cupà©rer les envois modifià©s cà´tà© cloud depuis la dernià¨re fois
        last_pull = self._get_meta("last_pull_at", "1970-01-01 00:00:00")
        try:
            res = (
                self.sb.table("envois")
                .select("*")
                .gt("updated_at", last_pull)
                .limit(1000)
                .execute()
            )
            data = getattr(res, "data", None) or []
        except Exception:
            # pas en ligne
            return
        if not data:
            self._last_pull_ok = utc_now_str()
            self._set_meta("last_pull_at", self._last_pull_ok)
            return

        with self._lock:
            for it in data:
                # it est un dict dont les clà©s doivent correspondre aux colonnes SQLite
                envoi_id = it.get("id")
                if not envoi_id:
                    continue
                # Compare updated_at
                cur = self._conn.execute(
                    "SELECT updated_at FROM envois WHERE id=?", (envoi_id,)
                )
                r = cur.fetchone()
                if r and str(r[0]) >= str(it.get("updated_at", "")):
                    continue  # local plus rà©cent
                # upsert local
                cols = [c[0] for c in _COLS]
                vals = [it.get(c) for c in cols]
                qmarks = ",".join(["?"] * len(cols))
                self._conn.execute(
                    f"INSERT INTO envois({','.join(cols)}) VALUES({qmarks})\n"
                    f"ON CONFLICT(id) DO UPDATE SET {', '.join([f'{c}=excluded.{c}' for c in cols if c != 'id'])}",
                    vals,
                )
            self._conn.commit()
        self._last_pull_ok = utc_now_str()
        self._set_meta("last_pull_at", self._last_pull_ok)


# ---------------------- PATCHS main.py (rappel rapide) ----------------------
# 1) LoginDialog._do_login : remplacer toute la mà©thode par :
#
#    def _do_login(self):
#        user = self.in_user.text().strip()
#        pwd  = self.in_pass.text().strip()
#        ok, level = self.fb.check_login(user, pwd)
#        if not ok:
#            self.lab_error.setText("Identifiants invalides.")
#            return
#        self.user_level = int(level or 0)
#        self.username = user
#        if self.chk_rem.isChecked():
#            QSettings("ROMA", "GestionEnvois").setValue("last_user", user)
#        self.accept()
#
# 2) Dans main() juste aprà¨s la crà©ation de MainWindow, dà©marrer la sync :
#
#    mw = MainWindow(fb, dlg.user_level, dlg.username)
#    fb.start_sync()   # thread de synchro (si SUPABASE_URL/KEY configurà©s)
#    mw.show()
#
# 3) (Optionnel) Badge rà©seau :
#    - Dans MainWindow._inject_topbar(), ajoute :
#        self.net_badge = QLabel("Hors-ligne")
#        self.net_badge.setProperty("secondary", True)
#        tb.addSeparator(); tb.addWidget(self.net_badge)
#    - Dans MainWindow.__init__, aprà¨s self._rt_timer, ajoute :
#        self._net_timer = QTimer(self)
#        self._net_timer.timeout.connect(self._tick_net)
#        self._net_timer.start(1200)
#    - Ajoute la mà©thode :
#        def _tick_net(self):
#            st = self.fb.sync_state()
#            q = st.get("queue", 0)
#            if st.get("online"):
#                self.net_badge.setText(f"En ligne €” file: {q}")
#            else:
#                self.net_badge.setText(f"Hors-ligne €” en attente: {q}")


def ensure_envois_schema(conn):
    """
    Ensures the 'envois' table has the correct schema, creating it if necessary
    and adding any missing columns.
    """
    cur = conn.cursor()

    # Create table if it doesn't exist
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS envois (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            reference TEXT NOT NULL UNIQUE,
            type TEXT,
            description TEXT,
            expediteur TEXT,
            destinataire TEXT,
            adresse TEXT,
            date_envoi TEXT,
            statut TEXT,
            qte_prevue INTEGER,
            poids_kg REAL,
            transporteur TEXT,
            mode TEXT,
            cout_transport REAL
        )
    """
    )

    # Add missing columns by checking PRAGMA table_info
    cur.execute("PRAGMA table_info('envois')")
    existing_columns = {row[1] for row in cur.fetchall()}

    columns_to_add = {
        "date_reception": "ALTER TABLE envois ADD COLUMN date_reception TEXT",
        "etat_reception": "ALTER TABLE envois ADD COLUMN etat_reception TEXT",
        "qte_recue": "ALTER TABLE envois ADD COLUMN qte_recue INTEGER",
        "ecart": "ALTER TABLE envois ADD COLUMN ecart INTEGER",
        "commentaire_recp": "ALTER TABLE envois ADD COLUMN commentaire_recp TEXT",
        # Colonnes supplémentaires utilisées par l'application
        "type_envoi": "ALTER TABLE envois ADD COLUMN type_envoi TEXT",
        "commentaire_recep": "ALTER TABLE envois ADD COLUMN commentaire_recep TEXT",
        "date_prevue": "ALTER TABLE envois ADD COLUMN date_prevue TEXT",
        "quantite_prevue": "ALTER TABLE envois ADD COLUMN quantite_prevue INTEGER",
        "etat_recep": "ALTER TABLE envois ADD COLUMN etat_recep TEXT",
        "receptionnaire": "ALTER TABLE envois ADD COLUMN receptionnaire TEXT",
        "updated_at": "ALTER TABLE envois ADD COLUMN updated_at TEXT",
        "mode_transport": "ALTER TABLE envois ADD COLUMN mode_transport TEXT",
    }

    for col_name, ddl_statement in columns_to_add.items():
        if col_name not in existing_columns:
            cur.execute(ddl_statement)
            print(f"Added missing column '{col_name}' to 'envois' table.")

    # Create index for faster lookups by reference
    cur.execute("CREATE INDEX IF NOT EXISTS idx_envois_reference ON envois(reference)")

    conn.commit()


def get_db_connection():
    """Establishes a connection to the SQLite database."""
    conn = sqlite3.connect("datastore.sqlite")
    # Ensure schema is up-to-date on every connection
    ensure_envois_schema(conn)
    return conn


def get_db_schema_version(db_path: str) -> int:
    """Retourne la version du schà©ma de la base de donnà©es."""
    try:
        con = sqlite3.connect(db_path)
        cur = con.cursor()
        cur.execute("PRAGMA user_version")
        version = cur.fetchone()[0]
        con.close()
        return version
    except Exception as e:
        print(f"Erreur lors de la lecture de la version du schà©ma: {e}")
        return 0


def get_last_sync_timestamp(db_path="roma.db"):
    """
    Rà©cupà¨re le timestamp de la dernià¨re synchronisation rà©ussie depuis la table _sync_log.
    """
    sql = "SELECT last_successful_sync FROM _sync_log ORDER BY id DESC LIMIT 1"
    try:
        with sqlite3.connect(db_path) as con:
            cur = con.cursor()
            cur.execute(sql)
            result = cur.fetchone()
            return result[0] if result else 0
    except Exception as e:
        print(f"Erreur en rà©cupà©rant le last_sync_timestamp: {e}")
        return 0


def update_last_sync_timestamp(timestamp, db_path="roma.db"):
    """
    Met à  jour le timestamp de la dernià¨re synchronisation rà©ussie dans la table _sync_log.
    """
    sql = """
    INSERT INTO _sync_log (last_successful_sync) VALUES (?)
    """
    try:
        with sqlite3.connect(db_path) as con:
            cur = con.cursor()
            cur.execute(sql, (timestamp,))
            con.commit()
    except Exception as e:
        print(f"Erreur en mettant à  jour le last_sync_timestamp: {e}")
