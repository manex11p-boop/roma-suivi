# Snapshot of main_app.py before modifications





# --- BEGIN FILE ---





# -*- coding: utf-8 -*-








"""





Application PyQt5 – Gestion des Envois (ROMA)





→ Version clean & autonome (local par défaut, Firestore/Firebase optionnel)





"""








# --- Standard Library Imports ---





import hashlib
import json
import logging
import os
import sys
from datetime import datetime

import matplotlib

# --- Third-party Library Imports ---
from dotenv import load_dotenv
from PyQt5.QtWidgets import (
    QMainWindow,
)


matplotlib.use("Qt5Agg")  # Must be set before importing pyplot








# --- Optional Third-party Imports ---





try:





    import firebase_admin
    from firebase_admin import credentials, firestore





    HAS_FIREBASE = True





except ImportError:





    firebase_admin = None





    credentials = None





    firestore = None





    HAS_FIREBASE = False








# --- Local Application Imports ---





from configenv import get_datastore_type
from datastore_sqlite import ensure_envois_schema, get_db_connection


# --- Supabase related imports (optional) ---





try:





    from models import EnvoiPayload
    from supabase_client import get_client, supabase_is_online
    from sync.envois_sync import upsert_envoi





    HAS_SUPABASE_LIBS = True





except ImportError:





    supabase_is_online = None





    get_client = None





    upsert_envoi = None





    EnvoiPayload = None





    HAS_SUPABASE_LIBS = False








try:





    from src.supabase_client import SupabaseClient





except ImportError:





    SupabaseClient = None  # Define a fallback





try:





    from src.rbac import apply_permissions





except ImportError:





    def apply_permissions(window, level):





        pass  # Define a fallback








try:





    from src.permissions import can_create_user_level





except ImportError:





    def can_create_user_level(current_level: int, new_level: int) -> bool:





        try:





            return int(current_level) in (1, 2) or (


                int(current_level) == 3 and int(new_level) == 4


            )





        except (ValueError, TypeError):





            return False








# --- Initializations ---





load_dotenv()








# ROMA datastore selector: json | sqlite | supabase





# If SUPABASE credentials are present we prefer supabase unless explicitly overridden





_env_ds = os.getenv("ROMA_DATASTORE")





_sup_url = os.getenv("SUPABASE_URL")





_sup_key = os.getenv("SUPABASE_ANON_KEY")





if _env_ds:





    ROMA_DATASTORE = _env_ds





else:





    ROMA_DATASTORE = "supabase" if (_sup_url and _sup_key) else "json"








# logger for this module





LOG_LEVEL = os.getenv("ROMA_LOG_LEVEL", "INFO").upper()





logging.basicConfig(level=getattr(logging, LOG_LEVEL, logging.INFO))





logger = logging.getLogger(__name__)








# Firebase (optionnel)





# All Firebase imports moved to the top








# Permissions helper (user creation rules)





# All permissions imports moved to the top








# ----------------------------- Utils -----------------------------





CURRENCY = "USD $"





DEFAULT_ALERT_COST_PER_KG = 2000.0








def to_float(x, default=0.0):





    try:





        if x is None or str(x).strip() == "":





            return default





        return float(str(x).replace(",", "."))





    except Exception:





        return default








def safe_int(x, default=0):





    try:





        return int(str(x))





    except Exception:





        return default








def fmt_money(v):





    try:





        # two decimals, space as thousands sep





        s = f"{float(v):,.2f}".replace(",", " ")





        return f"{s} {CURRENCY}"





    except Exception:





        return f"{v} {CURRENCY}"








def format_currency_two(v):





    try:





        return f"{float(v):,.2f}".replace(",", " ") + f" {CURRENCY}"





    except Exception:





        return f"{v} {CURRENCY}"








def _parse_dt(s):





    if not s:





        return None





    s = str(s).strip()





    for fmt in (


        "%Y-%m-%d %H:%M:%S",


        "%Y-%m-%d",


        "%Y-%m-%dT%H:%M:%S",


        "%Y-%m-%dT%H:%M:%S.%fZ",


    ):





        try:





            return datetime.strptime(s, fmt)





        except Exception:





            continue





    try:





        return datetime.fromisoformat(s)





    except Exception:





        return None








def is_overdue(date_envoi_str, date_prev_str):





    try:





        if not date_envoi_str or not date_prev_str:





            return False





        # accept multiple formats





        def _parse(s):





            if not s:





                return None





            for fmt in (


                "%Y-%m-%d %H:%M:%S",


                "%Y-%m-%d",


                "%Y-%m-%dT%H:%M:%S",


                "%Y-%m-%dT%H:%M:%S.%fZ",


            ):





                try:





                    return datetime.strptime(str(s), fmt)





                except Exception:





                    continue





            try:





                return datetime.fromisoformat(str(s))





            except Exception:





                return None





        date_prev = _parse(date_prev_str)





        if not date_prev:





            return False





        return datetime.now() > date_prev





    except Exception:





        return False








# ----------------------------- Firestore / Local ----------------------------








class FirebaseManager:





    def __init__(self):





        self.db = None





        self._local_users = {}





        self._local_envois = []





        # fichier local pour persister les utilisateurs lorsque Firebase n'est pas utilisé





        self._users_file = os.path.join(os.getcwd(), "data", "users.json")





        # charger les utilisateurs locaux s'ils existent





        self._load_local_users()





        # --- Guard: ensure there's always an 'admin' user with niveau_acces == 1





        try:





            admin = self._local_users.get("admin")





            if not admin:





                # create default admin with password 'admin' (hashed)





                self._local_users["admin"] = {


                    "password": hashlib.sha256(b"admin").hexdigest(),


                    "niveau_acces": 1,


                    "creation_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),


                }





                try:





                    self._save_local_users()





                except Exception:





                    pass





            else:





                try:





                    if int(admin.get("niveau_acces", 0)) != 1:





                        admin["niveau_acces"] = 1





                        try:





                            self._save_local_users()





                        except Exception:





                            pass





                except Exception:





                    # keep going even if conversion fails





                    pass





        except Exception:





            pass





        if HAS_FIREBASE:





            try:





                if os.path.exists("firebase-key.json"):





                    cred = credentials.Certificate("firebase-key.json")





                    if not firebase_admin._apps:





                        firebase_admin.initialize_app(cred)





                    self.db = firestore.client()





            except Exception as e:





                logger.warning("[Firebase] connexion impossible: %s", e)





        # paths used by the manual save feature (can be changed via "Enregistrer sous...")





        self._data_dir = os.path.join(os.getcwd(), "data")





        self._envois_path = os.path.join(self._data_dir, "envois.json")





        self._receptions_path = os.path.join(self._data_dir, "receptions.json")





        # --- ROMA_DATASTORE=sqlite specific init





        if ROMA_DATASTORE == "sqlite":





            try:





                # Ensure the schema is created on startup





                conn = get_db_connection()





                ensure_envois_schema(conn)





                conn.close()





                logger.info("SQLite datastore schema checked/created successfully.")





            except Exception as e:





                logger.error(f"Fatal error initializing SQLite database: {e}")





                # In a real app, you might want to show a message box and exit





                sys.exit(1)





    def _sync_envoi_to_supabase(self, envoi_id: str):


        """





        Récupère un envoi depuis la DB locale et le pousse vers Supabase.





        """





        if not HAS_SUPABASE_LIBS or not supabase_is_online():





            logger.warning("Supabase non disponible, synchronisation annulée.")





            return





        conn = get_db_connection()





        try:





            cursor = conn.cursor()





            cursor.execute("SELECT * FROM envois WHERE id = ?", (envoi_id,))





            row = cursor.fetchone()





            if not row:





                logger.error(


                    f"Impossible de trouver l'envoi {envoi_id} pour la synchronisation."


                )





                return





            # Créer un EnvoiPayload à partir des données de la DB





            payload = EnvoiPayload(


                envoi_id=row["id"],


                site_code=os.getenv("SITE_CODE", "UNKNOWN"),


                created_at=row["created_at"],


                statut=row["statut"],


                destinataire=row["destinataire"],


                type_envoi=row["type_envoi"],


                date_statut=row["date_statut"] or datetime.now().isoformat(),


                poids_kg=row["poids_kg"],


                coli_id=row["id"],  # ou un autre champ si disponible


            )





            logger.info(f"Synchronisation de l'envoi {envoi_id} vers Supabase...")





            result = upsert_envoi(payload)





            if result.get("status") == "success":





                logger.info(f"Succès de la synchronisation pour l'envoi {envoi_id}.")





            else:





                logger.error(


                    f"Échec de la synchronisation pour {envoi_id}: {result.get('message')}"


                )





        except Exception as e:





            logger.exception(


                f"Erreur lors de la synchronisation de l'envoi {envoi_id}: {e}"


            )





        finally:





            conn.close()





    def _col(self, name):





        return self.db.collection(name) if self.db else None





    def get_all_envois(self):





        headers = [


            "ID",


            "Type",


            "Référence",


            "Description",


            "Expéditeur",


            "Destinataire",


            "Adresse",


            "Date d'envoi",


            "Statut",


            "Qté prévue",


            "Qté reçue",


            "Écart",


            "Délai (calculé)",


            "Réceptionnaire",


            "Date de réception",


            "Commentaire réception",


            "État réception",


            "Date prévue",


            "Poids (kg)",


            "Transporteur",


            "Mode",


            "Coût transport",


        ]





        rows = []





        if self.db:





            try:





                for d in self._col("envois").stream():





                    x = d.to_dict()





                    rows.append(


                        [


                            d.id,


                            x.get("type_envoi", ""),


                            x.get("reference", ""),


                            x.get("description", ""),


                            x.get("expediteur", ""),


                            x.get("destinataire", ""),


                            x.get("adresse", ""),


                            x.get("date_envoi", ""),


                            x.get("statut", ""),


                            x.get("quantite_prevue", 0),


                            x.get("quantite_receptionnee", 0),


                            x.get("ecart", 0),


                            "",


                            x.get("receptionnaire", ""),


                            x.get("date_reception", ""),


                            x.get("commentaire_recep", ""),


                            x.get("etat_recep", ""),


                            x.get("date_prevue", ""),


                            x.get("poids_kg", 0.0),


                            x.get("transporteur", ""),


                            x.get("mode_transport", ""),


                            x.get("cout_transport", 0.0),


                        ]


                    )





            except Exception as e:





                logger.exception("get_all_envois: %s", e)





        else:





            for x in self._local_envois:





                rows.append(


                    [


                        x.get("id", ""),


                        x.get("type_envoi", ""),


                        x.get("reference", ""),


                        x.get("description", ""),


                        x.get("expediteur", ""),


                        x.get("destinataire", ""),


                        x.get("adresse", ""),


                        x.get("date_envoi", ""),


                        x.get("statut", ""),


                        x.get("quantite_prevue", 0),


                        x.get("quantite_receptionnee", 0),


                        x.get("ecart", 0),


                        "",


                        x.get("receptionnaire", ""),


                        x.get("date_reception", ""),


                        x.get("commentaire_recep", ""),


                        x.get("etat_recep", ""),


                        x.get("date_prevue", ""),


                        x.get("poids_kg", 0.0),


                        x.get("transporteur", ""),


                        x.get("mode_transport", ""),


                        x.get("cout_transport", 0.0),


                    ]


                )





        return rows, headers





    def create_envoi(self, payload):





        if self.db:





            try:





                self._col("envois").document(payload["id"]).set(payload)





                return True, None





            except Exception as e:





                logger.exception("create_envoi (firebase) failed: %s", e)





                return False, str(e)





        else:





            self._local_envois.append(payload)





            return True, None





    def update_envoi(self, envoi_id, updates):





        # Ne pas autoriser la modification du champ 'expediteur' via les mises à jour





        if isinstance(updates, dict) and "expediteur" in updates:





            # clone pour ne pas muter l'objet appelant





            updates = dict(updates)





            updates.pop("expediteur", None)





        if self.db:





            try:





                self._col("envois").document(envoi_id).update(updates)





                return True, None





            except Exception as e:





                logger.exception("update_envoi (firebase) failed: %s", e)





                return False, str(e)





        else:





            for x in self._local_envois:





                if x.get("id") == envoi_id:





                    x.update(updates)





                    return True, None





            return False, "Introuvable (local)"





    def delete_envoi(self, envoi_id):





        if self.db:





            try:





                self._col("envois").document(envoi_id).delete()





                return True, None





            except Exception as e:





                logger.exception("delete_envoi (firebase) failed: %s", e)





                return False, str(e)





        else:





            self._local_envois = [


                x for x in self._local_envois if x.get("id") != envoi_id


            ]





            return True, None





    def get_users(self):





        res = []





        if self.db:





            try:





                for d in self._col("utilisateurs").stream():





                    u = d.to_dict()





                    res.append([d.id, u.get("niveau_acces"), u.get("creation_date")])





            except Exception as e:





                logger.exception("get_users: %s", e)





        else:





            for k, u in self._local_users.items():





                res.append([k, u.get("niveau_acces"), u.get("creation_date")])





        return res





    def check_login(self, username: str, password: str):


        """Validate credentials against Firebase (if configured) or local users.











        Returns (ok: bool, niveau_acces: int_or_None).





        """





        try:





            user = (username or "").strip()





            pwd = password or ""





            if not user:





                return False, None





            hashed = hashlib.sha256(pwd.encode("utf-8")).hexdigest()





            if self.db:





                try:





                    doc = self._col("utilisateurs").document(user).get()





                    if not doc.exists:





                        return False, None





                    u = doc.to_dict() or {}





                    stored = u.get("password", "")





                    niveau = int(u.get("niveau_acces", 0) or 0)





                    return (stored == hashed), (niveau if stored == hashed else None)





                except Exception as e:





                    logger.exception("check_login (firebase) error: %s", e)





                    return False, None





            else:





                u = self._local_users.get(user)





                if not u:





                    return False, None





                stored = u.get("password", "")





                niveau = int(u.get("niveau_acces", 0) or 0)





                return (stored == hashed), (niveau if stored == hashed else None)





        except Exception as e:





            logger.exception("check_login unexpected error: %s", e)





            return False, None





    def create_user(self, username, password, niveau):





        hashed = hashlib.sha256(password.encode("utf-8")).hexdigest()





        if self.db:





            try:





                self._col("utilisateurs").document(username).set(


                    {


                        "password": hashed,


                        "niveau_acces": int(niveau),


                        "creation_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),


                    }


                )





                return True, None





            except Exception as e:





                logger.exception("create_user (firebase) failed: %s", e)





                return False, str(e)





        else:





            self._local_users[username] = {


                "password": hashed,


                "niveau_acces": int(niveau),


                "creation_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),


            }





            try:





                self._save_local_users()





            except Exception:





                pass





            return True, None





    def update_user(self, username, new_password=None, new_niveau=None):


        """Met à jour le mot de passe et/ou le niveau d'un utilisateur."""





        username = (username or "").strip()





        if not username:





            return False, "username requis"





        updates = {}





        if new_password:





            hashed = hashlib.sha256(new_password.encode("utf-8")).hexdigest()





            updates["password"] = hashed





        if new_niveau is not None:





            updates["niveau_acces"] = int(new_niveau)





        if not updates:





            return True, None  # rien à changer





        if self.db:





            try:





                self._col("utilisateurs").document(username).update(updates)





                return True, None





            except Exception as e:





                return False, str(e)





        else:





            user = self._local_users.get(username)





            if not user:





                return False, "introuvable (local)"





            user.update(updates)





            try:





                self._save_local_users()





            except Exception:





                pass





            return True, None





    def delete_user(self, username):


        """Supprime un utilisateur par son identifiant."""





        username = (username or "").strip()





        if not username:





            return False, "username requis"





        if self.db:





            try:





                self._col("utilisateurs").document(username).delete()





                return True, None





            except Exception as e:





                return False, str(e)





        else:





            if username in self._local_users:





                del self._local_users[username]





                try:





                    self._save_local_users()





                except Exception:





                    pass





                return True, None





            return False, "introuvable (local)"





    # --- persistence locale des utilisateurs (JSON) -----------------





    def _load_local_users(self):





        try:





            if os.path.exists(self._users_file):





                with open(self._users_file, encoding="utf-8") as f:





                    data = json.load(f)





                    if isinstance(data, dict):





                        # garder la structure attendue





                        self._local_users = data





        except Exception as e:





            logger.exception("[Firebase] erreur lecture users.json: %s", e)





    def _save_local_users(self):





        try:





            d = os.path.dirname(self._users_file)





            if d and not os.path.exists(d):





                os.makedirs(d, exist_ok=True)





            with open(self._users_file, "w", encoding="utf-8") as f:





                json.dump(self._local_users, f, ensure_ascii=False, indent=2)





        except Exception as e:





            logger.exception("[Firebase] erreur sauvegarde users.json: %s", e)





    def export_snapshot(self):


        """Return a tuple (envois_list, receptions_list) representing current in-memory data.











        Each element is a list of dicts ready for JSON serialization. This abstracts whether





        we are using Firebase or local lists.





        """





        envois = []





        if self.db:





            try:





                for d in self._col("envois").stream():





                    x = d.to_dict()





                    x["id"] = d.id





                    envois.append(x)





            except Exception:





                pass





        else:





            # shallow copy to avoid external mutation





            envois = [dict(x) for x in self._local_envois]





        # receptions are part of envois (quantite_receptionnee/date_reception...)





        # For backward compatibility we expose the same envois list as receptions list empty





        receptions = []





        for e in envois:





            if e.get("quantite_receptionnee", 0) > 0 or e.get("date_reception"):





                receptions.append(dict(e))





        return envois, receptions








# ----------------------------- Style (QSS) ----------------------------------





APP_QSS = """





* { font-family:'Segoe UI','Inter',Arial; font-size:12px; color:#12263F; }





QMainWindow { background:#F8FAFF; }











/* Cadres & champs avec contour bleu doux */





QFrame#cardX, QFrame#loginCard { background:#FFFFFF; border:1px solid #2563FF; border-radius:12px; }





QLineEdit, QComboBox, QTextEdit { background:white; border:1px solid #2563FF; border-radius:10px; padding:8px 10px; }





QCheckBox { padding:2px; }





QPushButton[primary="true"]{ background:#2563FF; color:white; border:none; border-radius:10px; padding:10px 14px; }





QPushButton[primary="true"]:hover{ background:#1F49E7; }





QPushButton[secondary="true"]{ background:#EEF4FF; color:#1F2A44; border:1px solid #BFD2FF; border-radius:10px; padding:9px 13px; }





QLabel[hint="true"]{ color:#6B7A90; }





QTableWidget{ background:white; border:1px solid #E7ECF3; border-radius:12px; gridline-color:#EFF3FA; }





QHeaderView::section{ background:#F3F7FF; color:#334155; border:0; border-bottom:1px solid #E7ECF3; padding:8px; }





/* ETA block and spinbox styling */





QFrame#etaBlock { background:#FFFFFF; border:1px solid #2563FF; border-radius:10px; }





QSpinBox { background:white; border:1px solid #2563FF; border-radius:8px; padding:6px 10px; min-width:72px; }





QSpinBox::up-button, QSpinBox::down-button { background:#2563FF; border:0; width:18px; subcontrol-origin: padding; subcontrol-position: right; border-radius:6px; }





QSpinBox::up-arrow, QSpinBox::down-arrow { width:8px; height:8px; }





QSpinBox::up-arrow { image: none; }





QSpinBox::down-arrow { image: none; }





/* make the spinbox buttons visually match primary button color */





QSpinBox::up-button:hover, QSpinBox::down-button:hover { background:#1F49E7; }





QSpinBox::up-arrow, QSpinBox::down-arrow { color: white; }





/* ensure embedded labels inside the ETA block look muted */





QFrame#etaBlock QLabel { color:#334155; }





"""








# ----------------------------- Login Window (Placeholder) ----------------------





# The LoginWindow is bypassed for direct startup.





# class LoginWindow(QDialog):





#     ... (code removed for clarity) ...








# ----------------------------- Main Window ----------------------








class MainWindow(QMainWindow):





    def __init__(


        self, fb: FirebaseManager, level: int, username: str, datastore_type: str = None


    ):





        super().__init__()





        if datastore_type is None:





            datastore_type = get_datastore_type()





        self.fb = fb





        self.user_level = level





        self.username = username





        # Supabase client if configured and requested





        self.supabase_client = None





        if datastore_type == "supabase":





            try:





                from src.supabase_client import SupabaseClient





                self.supabase_client = SupabaseClient()





                # quick health check





                try:





                    if not self.supabase_client.health_check():





                        logger.warning(


                            "Supabase reachable but health_check failed; falling back to local"


                        )





                        self.supabase_client = None





                except Exception:





                    logger.warning(


                        "Supabase health check failed; falling back to local"


                    )





                    self.supabase_client = None





            except Exception as e:





                # keep working with local JSON if supabase not available





                logger.warning("Supabase init failed, falling back to local: %s", e)





        # Data layer abstraction used by UI: default to FirebaseManager local behavior





        self._data_layer = self.fb





        if ROMA_DATASTORE == "sqlite":





            class SQLiteAdapter:





                def __init__(self):





                    # The connection is managed per-operation in the repository





                    pass





                def get_all_envois(self):





                    headers = [


                        "ID",


                        "Type",


                        "Référence",


                        "Description",


                        "Expéditeur",


                        "Destinataire",


                        "Adresse",


                        "Date d'envoi",


                        "Statut",


                        "Qté prévue",


                        "Qté reçue",


                        "Écart",


                        "Délai (calculé)",


                        "Réceptionnaire",


                        "Date de réception",


                        "Commentaire réception",


                        "État réception",


                        "Date prévue",


                        "Poids (kg)",


                        "Transporteur",


                        "Mode",


                        "Coût transport",


                    ]





                    rows = []





                    conn = get_db_connection()





                    try:





                        cursor = conn.cursor()





                        # Match the number of columns expected by the UI (22)





                        cursor.execute(


                            """





                            SELECT





                                id, type_envoi, reference, description, expediteur, destinataire,





                                adresse, date_envoi, statut, quantite_prevue, quantite_receptionnee,





                                ecart, '' as delai_calcule, receptionnaire, date_reception, commentaire_recep,





                                etat_recep, date_prevue, poids_kg, transporteur, mode_transport, cout_transport





                            FROM envois ORDER BY created_at DESC





                        """


                        )





                        # Fetch all column names from the cursor description





                        db_headers = [desc[0] for desc in cursor.description]





                        for row in cursor.fetchall():





                            # Create a dictionary to map column names to values





                            row_dict = dict(zip(db_headers, row))





                            # Build the row in the specific order expected by the UI





                            ui_row = [


                                row_dict.get("id", ""),


                                row_dict.get("type_envoi", ""),


                                row_dict.get("reference", ""),


                                row_dict.get("description", ""),


                                row_dict.get("expediteur", ""),


                                row_dict.get("destinataire", ""),


                                row_dict.get("adresse", ""),


                                row_dict.get("date_envoi", ""),


                                row_dict.get("statut", ""),


                                row_dict.get("quantite_prevue", 0),


                                row_dict.get("quantite_receptionnee", 0),


                                row_dict.get("ecart", 0),


                                "",  # delai_calcule


                                row_dict.get("receptionnaire", ""),


                                row_dict.get("date_reception", ""),


                                row_dict.get("commentaire_recep", ""),


                                row_dict.get("etat_recep", ""),


                                row_dict.get("date_prevue", ""),


                                row_dict.get("poids_kg", 0.0),


                                row_dict.get("transporteur", ""),


                                row_dict.get("mode_transport", ""),


                                row_dict.get("cout_transport", 0.0),


                            ]





                            rows.append(ui_row)





                    finally:





                        conn.close()





                    return rows, headers





            self._data_layer = SQLiteAdapter()





        if datastore_type == "supabase":





            class SupabaseAdapter:





                def __init__(self, client):





                    self.client = client





                    if not client:





                        return





                    # fetch table/column mappings from config





                    self.table = "envois"





                    self.col = {}





                    try:





                        self.table = self.client.config.get("table", self.table)





                        self.col = self.client.config.get("columns", {})





                    except Exception:





                        pass





                    # local cache for server-generated ids -> user-provided ids





                    self._external_map_path = os.path.join(


                        os.getcwd(), "data", "supabase_id_map.json"


                    )





                    self._external_ids = {}





                    try:





                        if os.path.exists(self._external_map_path):





                            with open(


                                self._external_map_path, encoding="utf-8"


                            ) as f:





                                self._external_ids = json.load(f)





                    except Exception:





                        self._external_ids = {}





                    # local cache for server-generated id -> user-provided reference





                    self._external_refs_path = os.path.join(


                        os.getcwd(), "data", "supabase_ref_map.json"


                    )





                    self._external_refs = {}





                    try:





                        if os.path.exists(self._external_refs_path):





                            with open(


                                self._external_refs_path, encoding="utf-8"


                            ) as f:





                                self._external_refs = json.load(f)





                    except Exception:





                        self._external_refs = {}





                def _choose_col(self, colname):


                    """If a column has aliases (e.g. 'type' vs 'type_envoi'), check which one





                    is actually available on the remote table and use it.





                    """





                    if (


                        not colname


                        or not isinstance(colname, str)


                        or "|" not in colname


                    ):





                        return colname





                    # check available columns from a previous schema check





                    available = getattr(self, "_available_cols", None)





                    if not available:





                        return colname.split("|")[0].strip()





                    parts = [p.strip() for p in colname.split("|")]





                    for p in parts:





                        if p in available:





                            return p





                    # fallback to first name if none found





                    return parts[0]





                def get_all_envois(self):





                    headers = [


                        "ID",


                        "Type",


                        "Référence",


                        "Description",


                        "Expéditeur",


                        "Destinataire",


                        "Adresse",


                        "Date d'envoi",


                        "Statut",


                        "Qté prévue",


                        "Qté reçue",


                        "Écart",


                        "Délai (calculé)",


                        "Réceptionnaire",


                        "Date de réception",


                        "Commentaire réception",


                        "État réception",


                        "Date prévue",


                        "Poids (kg)",


                        "Transporteur",


                        "Mode",


                        "Coût transport",


                    ]





                    rows = []





                    try:





                        # Use PostgREST to fetch all rows, order by creation time descending





                        fetched = self.client.rest_select(


                            self.table, order_by="created_at.desc"


                        )





                        # cache available columns from first successful fetch





                        if fetched and not getattr(self, "_available_cols", None):





                            try:





                                self._available_cols = list(fetched[0].keys())





                            except Exception:





                                pass





                        # Map Supabase columns back to UI headers order





                        for x in fetched:





                            # Use external ID mapping if available





                            remote_id = x.get(self.col.get("id", "id"))





                            display_id = self._external_ids.get(


                                str(remote_id), remote_id


                            )





                            # Use external reference mapping if available





                            remote_ref_col = self.col.get("reference", "reference")





                            remote_ref = x.get(remote_ref_col)





                            display_ref = self._external_refs.get(


                                str(remote_id), remote_ref


                            )





                            rows.append(


                                [


                                    display_id,


                                    x.get(


                                        self._choose_col(


                                            self.col.get("type", "type_envoi")


                                        )


                                    ),


                                    display_ref,


                                    x.get(


                                        self._choose_col(


                                            self.col.get("description", "description")


                                        )


                                    ),


                                    x.get(


                                        self._choose_col(


                                            self.col.get("sender", "expediteur")


                                        )


                                    ),


                                    x.get(


                                        self._choose_col(


                                            self.col.get("recipient", "destinataire")


                                        )


                                    ),


                                    x.get(


                                        self._choose_col(


                                            self.col.get("address", "adresse")


                                        )


                                    ),


                                    x.get(


                                        self._choose_col(


                                            self.col.get("send_date", "date_envoi")


                                        )


                                    ),


                                    x.get(


                                        self._choose_col(


                                            self.col.get("status", "statut")


                                        )


                                    ),


                                    x.get(


                                        self._choose_col(


                                            self.col.get(


                                                "qty_expected", "quantite_prevue"


                                            )


                                        )


                                    ),


                                    x.get(


                                        self._choose_col(


                                            self.col.get(


                                                "qty_received", "quantite_receptionnee"


                                            )


                                        )


                                    ),


                                ]


                            )





                    except Exception as e:





                        logger.exception("Supabase get_all_envois error: %s", e)





                    return rows, headers





            self._data_layer = SupabaseAdapter(self.supabase_client)





        # --- Common setup for all datastore types ---





        # Example: initialize shared UI components, load settings, etc.





    # --- Example of a method that interacts with the data layer ---





    def refresh_envois(self):


        """Refresh the envois data from the data layer (Firebase, SQLite, or Supabase)."""





        try:





            rows, headers = self._data_layer.get_all_envois()





            # Update the UI table or model with the new data





            # self.ui.envois_table.setRowCount(len(rows))





            # for row_idx, row_data in enumerate(rows):





            #     for col_idx, col_data in enumerate(row_data):





            #         self.ui.envois_table.setItem(row_idx, col_idx, QTableWidgetItem(str(col_data)))





            # Example: log the refreshed data





            logger.info("Envois data refreshed: %d rows", len(rows))





        except Exception as e:





            logger.exception("Error refreshing envois data: %s", e)





    # --- Add more methods for other actions (create, update, delete) as needed ---








# --- END FILE ---


