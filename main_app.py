# -*- coding: utf-8 -*-








"""





Application PyQt5 – Gestion des Envois (ROMA)





→ Version clean & autonome (local par défaut, Firestore/Firebase optionnel)





"""








# --- Standard Library Imports ---





import sys





import os





import csv





import hashlib





import glob





import json





import logging





from datetime import datetime, timedelta, date, timezone








# --- Third-party Library Imports ---





from dotenv import load_dotenv

# Import des dialogues centralisés
from ui.dialogs import DialogHelper





from PyQt5.QtCore import Qt, QObject, QEvent, QSettings, QSize





from PyQt5.QtGui import QPixmap, QColor, QBrush, QImage, QPainter, QFont, QIcon





from PyQt5.QtWidgets import (


    QApplication,


    QMainWindow,


    QWidget,


    QDialog,


    QLabel,


    QLineEdit,


    QPushButton,


    QVBoxLayout,


    QHBoxLayout,


    QFormLayout,


    QTabWidget,


    QTableWidget,


    QTableWidgetItem,


    QHeaderView,


    QMessageBox,


    QComboBox,


    QFileDialog,


    QInputDialog,


    QFrame,


    QGraphicsDropShadowEffect,


    QCheckBox,


    QToolBar,


    QAbstractItemView,


    QAction,


    QSpinBox,


    QToolButton,


)





import matplotlib








matplotlib.use("Qt5Agg")  # Must be set before importing pyplot





import matplotlib.pyplot as plt





import numpy as np





from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas





from reportlab.lib.pagesizes import letter





from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Spacer





from reportlab.lib import colors








# --- Optional Third-party Imports ---





try:





    import xlsxwriter





    HAS_XLSX = True





except ImportError:





    HAS_XLSX = False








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





from datastore_sqlite import get_db_connection, ensure_envois_schema





from src.data.local_repository import LocalRepository
from src.config import db_file








# --- Supabase related imports (optional) ---





try:





    from supabase_client import supabase_is_online, get_client





    from sync.envois_sync import upsert_envoi





    from models import EnvoiPayload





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


def safe_get_column(row, idx, column_name, default=0):
    """Accès sécurisé aux colonnes avec gestion robuste des erreurs"""
    try:
        if column_name in idx:
            return row[idx[column_name]]

        # Essayer des variantes du nom de colonne
        variants = {
            "Quantité prévue": [
                "Quantité prévue", "Qté prévue", "quantite_prevue", "qte_prevue", "qprev",
            ],
            "Quantité réceptionnée": [
                "Quantité réceptionnée", "Qté reçue", "quantite_receptionnee", "qte_recue", "qrec",
            ],
            "Écart": ["Écart", "ecart"],
            "Poids (kg)": ["Poids (kg)", "poids_kg", "poids"],
            "Coût transport": ["Coût transport", "cout_transport", "cout"],
            "statut": ["statut", "Statut", "status", "Status"],
            "id": ["id", "ID", "Id"],
            "transp": ["transp", "Transp", "transport", "Transport"],
            "mode": ["mode", "Mode"],
            "date_envoi": ["date_envoi", "Date envoi", "date_expedition"],
            "date_prev": ["date_prev", "Date prévue", "date_prevue"],
            "date_recep": ["date_recep", "Date réception", "date_reception"],
            "delai": ["delai", "Délai", "delay"],
            "etat_reception": ["etat_reception", "État réception", "etat_recep", "reception_state"],
            "commentaire_recep": ["commentaire_recep", "commentaire_reception", "comment_receipt"],
        }

        if column_name in variants:
            for variant in variants[column_name]:
                if variant in idx:
                    return row[idx[variant]]

        return default

    except (IndexError, KeyError, TypeError) as e:
        logging.warning(f"Erreur accès colonne '{column_name}': {e}")
        return default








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








class _EyePlacer(QObject):





    def __init__(self, edit: QLineEdit, btn: QToolButton):





        super().__init__(edit)





        self.edit, self.btn = edit, btn





    def eventFilter(self, obj, ev):





        if obj is self.edit and ev.type() in (QEvent.Resize, QEvent.Show):





            s = self.btn.sizeHint()





            x = self.edit.rect().right() - s.width() - 6





            y = (self.edit.height() - s.height()) // 2





            self.btn.move(x, y)





        return False








def add_eye_inside(edit: QLineEdit):


    """Met un bouton œil *dans* le QLineEdit, à droite."""





    edit.setEchoMode(QLineEdit.Password)





    # garder ton style actuel + ajouter un padding à droite pour le bouton





    existing = edit.styleSheet() or ""





    edit.setStyleSheet(existing + " QLineEdit{ padding-right:28px; }")





    btn = QToolButton(edit)





    btn.setText("👁")





    btn.setCheckable(True)





    btn.setCursor(Qt.ArrowCursor)





    btn.setStyleSheet("QToolButton{ border:none; background:transparent; padding:0; }")





    btn.setFixedSize(22, 22)





    # toggle affichage





    def _toggle(checked: bool):





        edit.setEchoMode(QLineEdit.Normal if checked else QLineEdit.Password)





        btn.setText("🙈" if checked else "👁")





    btn.toggled.connect(_toggle)





    # positionner à l'intérieur du champ





    placer = _EyePlacer(edit, btn)





    edit.installEventFilter(placer)





    # garder une ref pour éviter le GC





    edit._eyePlacer = placer





    # expose le bouton pour contrôles externes (ex: afficher le mdp par défaut pour l'admin)





    edit._eyeButton = btn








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
    """Conversion sécurisée vers entier avec valeur par défaut"""
    try:
        return int(str(x))
    except Exception:
        return default


def safe_float(x, default=0.0):
    """Conversion sécurisée vers float avec valeur par défaut"""
    try:
        return float(str(x))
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







def _parse_date_safe(raw):
    """Parse une date de manière sécurisée sans lever d'exception."""
    if not raw:
        return None
    if isinstance(raw, date):
        return raw
    if isinstance(raw, datetime):
        return raw.date()
    if isinstance(raw, str):
        raw = raw.strip()
        if not raw:
            return None
        # essaie ISO d'abord
        for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d", "%d-%m-%Y"):
            try:
                return datetime.strptime(raw, fmt).date()
            except ValueError:
                pass
    return None


def _week_key_safe(raw, *, fallback_today=False):
    """Calcule une clé de semaine de manière sécurisée."""
    d = _parse_date_safe(raw)
    if d is None and fallback_today:
        d = date.today()
    if d is None:
        return None  # signale "à ignorer"
    # Python 3.8+: isocalendar() -> namedtuple(year, week, weekday) ou tuple
    iso = d.isocalendar()
    year = getattr(iso, "year", iso[0])
    week = getattr(iso, "week", iso[1])
    return (year, week)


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








# ----------------------------- Image Widgets (login) -----------------------------








class CoverLabel(QLabel):


    """Label fond 'cover' (remplit totalement son cadre)."""





    def __init__(self, hint_text="Place login-hero.jpg / login-hero.png", parent=None):





        super().__init__(parent)





        self._pm = None





        self._hint = hint_text





        self.setMinimumHeight(280)





        self.setAlignment(Qt.AlignCenter)





        self.setObjectName("coverLabel")





    def setPixmapSrc(self, path: str):





        pm = QPixmap(path) if path and os.path.exists(path) else QPixmap()





        self._pm = pm if not pm.isNull() else None





        self.update()





    def paintEvent(self, e):





        p = QPainter(self)





        rect = self.rect()





        p.fillRect(rect, Qt.white)





        pen = p.pen()





        pen.setColor(QColor("#2563FF"))





        pen.setWidth(1)





        p.setPen(pen)





        p.drawRoundedRect(rect.adjusted(0, 0, -1, -1), 12, 12)





        if self._pm:





            scaled = self._pm.scaled(


                rect.size(), Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation


            )





            x = rect.x() + (rect.width() - scaled.width()) // 2





            y = rect.y() + (rect.height() - scaled.height()) // 2





            p.drawPixmap(x, y, scaled)





        else:





            p.setPen(QColor("#94A3B8"))





            font = QFont(self.font())





            font.setPointSize(font.pointSize() + 1)





            p.setFont(font)





            p.drawText(rect, Qt.AlignCenter, self._hint)





        p.end()








class HeroWithLogo(QWidget):


    """





    Fond cover + panneau blanc arrondi avec logo centré.





    Si le logo a de la transparence, on le pose sur fond blanc pour éviter l'effet damier.





    """





    def __init__(


        self,


        parent=None,


        hint_bg="Place login-hero.jpg / login-hero.png",


        hint_logo="Place logo-fixed.png",


    ):





        super().__init__(parent)





        self._bg = None  # QPixmap (fond)





        self._logo = None  # QImage (logo)





        self._hint_bg = hint_bg





        self._hint_logo = hint_logo





        self.setMinimumHeight(230)





        self.setObjectName("heroWithLogo")





    def setBackgroundPixmap(self, path: str):





        pm = QPixmap(path) if path and os.path.exists(path) else QPixmap()





        self._bg = pm if not pm.isNull() else None





        self.update()





    def setLogoImage(self, path: str):





        img = QImage(path) if path and os.path.exists(path) else QImage()





        if not img.isNull() and img.hasAlphaChannel():





            out = QImage(img.size(), QImage.Format_ARGB32_Premultiplied)





            out.fill(QColor("white"))





            p = QPainter(out)





            p.setRenderHint(QPainter.SmoothPixmapTransform, True)





            p.drawImage(0, 0, img)





            p.end()





            img = out





        self._logo = img if not img.isNull() else None





        self.update()





    def paintEvent(self, e):





        p = QPainter(self)





        rect = self.rect()





        p.fillRect(rect, Qt.white)





        pen = p.pen()





        pen.setColor(QColor("#2563FF"))





        pen.setWidth(1)





        p.setPen(pen)





        p.drawRoundedRect(rect.adjusted(0, 0, -1, -1), 12, 12)





        if self._bg:





            bg = self._bg.scaled(


                rect.size(), Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation


            )





            bx = rect.x() + (rect.width() - bg.width()) // 2





            by = rect.y() + (rect.height() - bg.height()) // 2





            p.drawPixmap(bx, by, bg)





        else:





            p.setPen(QColor("#94A3B8"))





            p.drawText(rect, Qt.AlignCenter, self._hint_bg)





        margin = int(min(rect.width(), rect.height()) * 0.07)





        card = rect.adjusted(margin, margin, -margin, -margin)





        shadow = QColor(0, 0, 0, 45)





        p.setBrush(shadow)





        p.setPen(Qt.NoPen)





        p.drawRoundedRect(card.adjusted(4, 6, 4, 8), 20, 20)





        p.setBrush(QColor("white"))





        p.setPen(QColor("#E5E7EB"))





        p.drawRoundedRect(card, 20, 20)





        if self._logo:





            pm = QPixmap.fromImage(self._logo)





            max_w = int(card.width() * 0.82)





            max_h = int(card.height() * 0.82)





            scaled = pm.scaled(


                QSize(max_w, max_h), Qt.KeepAspectRatio, Qt.SmoothTransformation


            )





            lx = card.x() + (card.width() - scaled.width()) // 2





            ly = card.y() + (card.height() - scaled.height()) // 2





            p.drawPixmap(lx, ly, scaled)





        else:





            p.setPen(QColor("#94A3B8"))





            p.drawText(card, Qt.AlignCenter, self._hint_logo)





        p.end()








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


                    "password": hashlib.sha256("admin".encode("utf-8")).hexdigest(),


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





                # Log DEBUG pour le flux référence (première iteration seulement)
                first_log_done = False

                for d in self._col("envois").stream():
                    x = d.to_dict()

                    # Log les clés et valeur référence du premier enregistrement (dev-only)
                    if not first_log_done:
                        import logging
                        logger = logging.getLogger(__name__)
                        logger.debug("list keys: %s", list(x.keys()))
                        logger.debug("reference value in first row: %r", x.get("reference", "MISSING"))
                        first_log_done = True

                    # Fonction utilitaire temporaire pour normalisation accentuée
                    def _norm(s):
                        return (s or "").strip().lower().replace("é","e").replace("è","e").replace("ê","e")

                    # [REF-PROBE] Mapping robuste d'en-tête
                    def _key_for_header(h: str) -> str:
                        h = (h or "").strip().lower().replace("é","e").replace("è","e").replace("ê","e")
                        return "reference" if h == "reference" else h

                    rows.append(


                        [


                            d.id,


                            x.get("type_envoi", ""),


                            # [REF-PROBE] Mapping robuste pour référence
                            x.get("reference", x.get("ref", x.get("reference_no", ""))),


                            x.get("description", ""),


                            x.get("expediteur", ""),


                            x.get("destinataire", ""),


                            x.get("adresse", ""),


                            x.get("date_envoi", ""),


                            x.get("statut", ""),


                            x.get("quantite_prevue", 0),


                            x.get("qte_recue", 0),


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
            # Log DEBUG pour le flux référence (local data)
            if self._local_envois:
                import logging
                logger = logging.getLogger(__name__)
                first_local = self._local_envois[0]
                logger.debug("local list keys: %s", list(first_local.keys()))
                logger.debug("local reference value in first row: %r", first_local.get("reference", "MISSING"))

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


                        x.get("qte_recue", 0),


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

                # Log REF-PROBE: valeur dans la grille
                self._log_debug(f"REF-PROBE grid_value: id={rows[-1][0]}, reference='{rows[-1][2]}'")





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





                with open(self._users_file, "r", encoding="utf-8") as f:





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





        # receptions are part of envois (qte_recue/date_reception...)





        # For backward compatibility we expose the same envois list as receptions list empty





        receptions = []





        for e in envois:





            if e.get("qte_recue", 0) > 0 or e.get("date_reception"):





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








class LoginDialog(QDialog):





    def __init__(self, fb: FirebaseManager):





        super().__init__()





        self.fb = fb





        self.setWindowTitle("Connexion — Logistics")





        self.setMinimumSize(980, 580)





        self.setStyleSheet(APP_QSS)





        self._build_ui()





    def _shadow(self, w):





        eff = QGraphicsDropShadowEffect(self)





        eff.setBlurRadius(24)





        eff.setOffset(0, 8)





        eff.setColor(QColor(17, 24, 39, 30))





        w.setGraphicsEffect(eff)





    def _primary_btn(self, txt):





        b = QPushButton(txt)





        b.setProperty("primary", True)





        return b





    def _find_any(self, patterns):


        """Cherche dans ./assets d’abord, puis dossier script et sous-dossiers."""





        search_roots = [


            os.path.join(os.getcwd(), "assets"),


            os.path.dirname(os.path.abspath(sys.argv[0])),


            os.getcwd(),


        ]





        for root in search_roots:





            for pat in patterns:





                p = os.path.join(root, pat)





                if os.path.isfile(p):





                    return p





                for hit in glob.glob(os.path.join(root, "**", pat), recursive=True):





                    if os.path.isfile(hit):





                        return hit





        return ""





    def _build_ui(self):





        root = QHBoxLayout(self)





        root.setContentsMargins(14, 14, 14, 14)





        root.setSpacing(12)





        # --- Colonne gauche : titre + image héro (cover)





        left = QFrame()





        left.setObjectName("loginCard")





        self._shadow(left)





        root.addWidget(left, 3)





        vl = QVBoxLayout(left)





        vl.setContentsMargins(18, 18, 18, 18)





        vl.setSpacing(12)





        title = QLabel("Bienvenue")





        title.setStyleSheet("font-size:22px;font-weight:800;")





        hint = QLabel("Connectez-vous pour accéder au tableau de bord")





        hint.setProperty("hint", True)





        vl.addWidget(title)





        vl.addWidget(hint)





        self.hero = CoverLabel(parent=self)





        vl.addWidget(self.hero, 1)





        hero_path = self._find_any(


            ["login-hero.jpg", "login-hero.png", "login-hero.jpeg"]


        )





        self.hero.setPixmapSrc(hero_path)





        # --- Colonne droite : formulaire + hero+logo





        right = QFrame()





        right.setObjectName("loginCard")





        self._shadow(right)





        root.addWidget(right, 2)





        vr = QVBoxLayout(right)





        vr.setContentsMargins(18, 18, 18, 18)





        vr.setSpacing(10)





        form = QFormLayout()





        form.setLabelAlignment(Qt.AlignLeft)





        self.in_user = QLineEdit()





        self.in_user.setPlaceholderText("Identifiant")





        self.in_pass = QLineEdit()





        self.in_pass.setPlaceholderText("Mot de passe")





        self.in_pass.setEchoMode(QLineEdit.Password)





        add_eye_inside(self.in_pass)





        form.addRow(QLabel("Identifiant"), self.in_user)





        form.addRow(QLabel("Mot de passe"), self.in_pass)





        vr.addLayout(form)





        self.chk_rem = QCheckBox("Se souvenir de moi")





        self.chk_rem.setChecked(True)





        vr.addWidget(self.chk_rem)





        self.btn_login = self._primary_btn("Se connecter")





        self.btn_login.clicked.connect(self._do_login)





        vr.addWidget(self.btn_login)





        self.hero_with_logo = HeroWithLogo(parent=self)





        vr.addWidget(self.hero_with_logo, 1)





        self.hero_with_logo.setBackgroundPixmap(hero_path)





        logo_path = self._find_any(


            ["logo-fixed.png", "logo.png", "logo.jpg", "logo.jpeg"]


        )





        self.hero_with_logo.setLogoImage(logo_path)





        s = QSettings("ROMA", "GestionEnvois")





        self.in_user.setText(s.value("last_user", ""))





    def _do_login(self):





        ok, level = self.fb.check_login(


            self.in_user.text().strip(), self.in_pass.text().strip()


        )





        if not ok:





            # bootstrap local si aucun utilisateur





            if not self.fb.get_users():





                self.fb.create_user("admin", "admin", 1)





                ok, level = self.fb.check_login(


                    self.in_user.text().strip(), self.in_pass.text().strip()


                )





        if not ok:





            self.dialog_helper.show_error("Erreur d'authentification", "Identifiants invalides.")





            return





        if self.chk_rem.isChecked():





            QSettings("ROMA", "GestionEnvois").setValue(


                "last_user", self.in_user.text().strip()


            )





        self.user_level = level





        self.username = self.in_user.text().strip()





        self.accept()








# ----------------------------- Main Window ----------------------








class MainWindow(QMainWindow):
    # Column indices constants
    COL_STATUS = 8  # "Statut" column index
    COL_ECART = 11  # "Écart" column index

    # Header to key mapping for reference field
    HEADER_TO_KEY = {"référence": "reference", "reference": "reference"}

    def key_for_header(self, h: str) -> str:
        """Map header text to data key, handling accents for 'Référence' field"""
        h = (h or "").strip().lower().replace("é","e").replace("è","e").replace("ê","e")
        return self.HEADER_TO_KEY.get(h, h)




    def __init__(


        self, fb: FirebaseManager, level: int, username: str, datastore_type: str = None


    ):





        super().__init__()





        if datastore_type is None:





            datastore_type = get_datastore_type()





        self.fb = fb

        # Initialiser le helper de dialogues centralisé
        self.dialog_helper = DialogHelper(self)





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

        # === WRAPPER ROBUSTE POUR DATA LAYER ===
        try:
            from data_layer_wrapper import create_robust_data_layer
            self._data_layer = create_robust_data_layer(self._data_layer)
            logger.info("Data layer robuste activé avec succès")
        except Exception as wrapper_error:
            logger.warning(f"Impossible d'activer data layer robuste: {wrapper_error}")
            # Continuer avec data layer original





        if ROMA_DATASTORE == "sqlite":





            class SQLiteAdapter:





                def __init__(self):





                    # Use centralized DB path from config
                    self.repo = LocalRepository(str(db_file()))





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





                        envois = self.repo.get_all_envois()





                        for envoi in envois:





                            # Calculer délai si possible





                            delai_calcule = ""





                            if envoi.get("date_envoi") and envoi.get("date_reception"):





                                try:





                                    date_env = datetime.strptime(


                                        envoi["date_envoi"], "%Y-%m-%d"


                                    )





                                    date_rec = datetime.strptime(


                                        envoi["date_reception"], "%Y-%m-%d"


                                    )





                                    delai = (date_rec - date_env).days





                                    delai_calcule = f"{delai} jours"





                                except:





                                    delai_calcule = ""





                            # Construire ligne UI dans l'ordre attendu





                            ui_row = [


                                envoi.get("id", ""),


                                envoi.get("type", ""),


                                envoi.get("reference", ""),


                                envoi.get("description", ""),


                                envoi.get("expediteur", ""),


                                envoi.get("destinataire", ""),


                                envoi.get("adresse", ""),


                                envoi.get("date_envoi", ""),


                                envoi.get("statut", ""),


                                envoi.get("qte_prevue", 0),


                                envoi.get("qte_recue", 0),


                                envoi.get("ecart", 0),


                                delai_calcule,


                                envoi.get("receptionnaire", ""),


                                envoi.get("date_reception", ""),


                                envoi.get("commentaire_reception", ""),


                                envoi.get("etat_reception", ""),


                                envoi.get("date_prevue", ""),


                                envoi.get("poids_kg", 0.0),


                                envoi.get("transporteur", ""),


                                envoi.get("mode_transport", ""),


                                envoi.get("cout_transport", 0.0),


                            ]





                            rows.append(ui_row)





                    except Exception as e:





                        print(f"[ERROR] Erreur récupération envois: {e}")





                    return rows, headers





                def create_envoi(self, payload):


                    """Crée un nouvel envoi via le LocalRepository"""





                    try:





                        # Normalisation entrante





                        if (


                            "quantite_receptionnee" in payload


                            and "qte_recue" not in payload


                        ):





                            payload["qte_recue"] = payload.pop("quantite_receptionnee")





                        # Mapper les champs du payload vers le schéma canonique





                        data = {


                            "ref": payload.get("reference", ""),


                            "client": payload.get("destinataire", ""),


                            "type": payload.get("type", ""),  # Corrected: type_envoi -> type


                            "description": payload.get("description", ""),


                            "expediteur": payload.get("expediteur", ""),


                            "destinataire": payload.get("destinataire", ""),


                            "adresse": payload.get("adresse", ""),


                            "date_envoi": payload.get("date_envoi", ""),


                            "statut": payload.get("statut", "En attente"),


                            "qte_prevue": payload.get("quantite_prevue", 0),


                            "date_prevue": payload.get("date_prevue", ""),


                            "poids_kg": payload.get("poids_kg", 0),


                            "transporteur": payload.get("transporteur", ""),


                            "mode_transport": payload.get("mode", ""),  # Corrected: mode_transport -> mode


                            "cout_transport": payload.get("cout_transport", 0),


                        }





                        # Créer l'envoi via le repository





                        envoi_id = self.repo.create_envoi(data)





                        return True, envoi_id





                    except Exception as e:





                        print(f"[ERROR] Erreur création envoi: {e}")





                        return False, str(e)





                def mark_received(


                    self, envoi_id, qte_recue, receptionnaire="", commentaire=""


                ):


                    """Marque un envoi comme reçu"""





                    try:





                        success = self.repo.mark_received(


                            envoi_id, qte_recue, receptionnaire, commentaire


                        )





                        return success, "OK" if success else "Échec"





                    except Exception as e:





                        print(f"[ERROR] Erreur marquage réception: {e}")





                        return False, str(e)





                def update_envoi(self, envoi_id, updates):


                    """Met à jour un envoi"""





                    try:





                        success = self.repo.update_envoi(envoi_id, updates)





                        return success, "OK" if success else "Envoi non trouvé"





                    except Exception as e:





                        print(f"[ERROR] Erreur mise à jour: {e}")





                        return False, str(e)





                def delete_envoi(self, envoi_id):


                    """Supprime un envoi"""





                    try:





                        success = self.repo.delete_envoi(envoi_id)





                        return success, "OK" if success else "Envoi non trouvé"





                    except Exception as e:





                        print(f"[ERROR] Erreur suppression: {e}")





                        return False, str(e)





            self._data_layer = SQLiteAdapter()

            # 🔧 Vérification du mode dégradé après initialisation
            self._check_degraded_mode()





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


                                self._external_map_path, "r", encoding="utf-8"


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


                                self._external_refs_path, "r", encoding="utf-8"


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


                                            self.col.get("qty_received", "qte_recue")


                                        )


                                    ),


                                    x.get(


                                        self._choose_col(self.col.get("gap", "ecart"))


                                    ),


                                    "",  # Délai (calculé)


                                    x.get(


                                        self._choose_col(


                                            self.col.get(


                                                "note_receipt", "receptionnaire"


                                            )


                                        )


                                    ),


                                    x.get(


                                        self._choose_col(


                                            self.col.get(


                                                "received_at", "date_reception"


                                            )


                                        )


                                    ),


                                    x.get(


                                        self._choose_col(


                                            self.col.get(


                                                "comment_receipt", "commentaire_recep"


                                            )


                                        )


                                    ),


                                    x.get(


                                        self._choose_col(


                                            self.col.get("delivery_state", "etat_recep")


                                        )


                                    ),


                                    x.get(


                                        self._choose_col(


                                            self.col.get("eta", "date_prevue")


                                        )


                                    ),


                                    x.get(


                                        self._choose_col(


                                            self.col.get("weight_kg", "poids_kg")


                                        )


                                    ),


                                    x.get(


                                        self._choose_col(


                                            self.col.get("carrier", "transporteur")


                                        )


                                    ),


                                    x.get(


                                        self._choose_col(


                                            self.col.get("mode", "mode_transport")


                                        )


                                    ),


                                    x.get(


                                        self._choose_col(


                                            self.col.get("cost", "cout_transport")


                                        )


                                    ),


                                ]


                            )





                    except Exception as e:





                        logger.exception("SupabaseAdapter.get_all_envois failed: %s", e)





                    return rows, headers





                def create_envoi(self, payload):





                    try:





                        user_reference = None





                        try:





                            user_reference = payload.get("reference")





                        except Exception:





                            user_reference = None





                        # translate payload field names to supabase schema





                        p = {}





                        # build payload mapping english canonical names to actual cols





                        mapping_src = {


                            "reference": "reference",


                            "type": "type",  # Corrected: type_envoi -> type


                            "description": "description",


                            "sender": "expediteur",


                            "recipient": "destinataire",


                            "address": "adresse",


                            "send_date": "date_envoi",


                            "status": "statut",


                            "qty_expected": "quantite_prevue",


                            "qty_received": "quantite_recue",  # Corrected: qte_recue -> quantite_recue


                            "eta": "date_prevue",


                            "delivery_state": "etat_reception",  # Corrected: etat_recep -> etat_reception


                            "weight_kg": "poids_kg",


                            "carrier": "transporteur",


                            "mode": "mode",  # Corrected: mode_transport -> mode


                            "cost": "cout_transport",


                            "note_receipt": "receptionnaire",


                            "comment_receipt": "commentaire_reception",  # Corrected: commentaire_recep -> commentaire_reception


                        }





                        # invert mapping to use payload keys





                        for canon, src_key in mapping_src.items():





                            # payload uses French keys for some already (quantite_prevue etc.) so try both





                            if src_key in payload:





                                colname = self.col.get(canon, canon)





                                colname = self._choose_col(colname)





                                if colname != self.col.get(canon, canon):





                                    logger.debug(


                                        "create_envoi: mapping %s->%s adjusted to %s",


                                        canon,


                                        self.col.get(canon, canon),


                                        colname,


                                    )





                                p[colname] = payload.get(src_key)





                            else:





                                # try canonical english key





                                if canon in payload:





                                    colname = self.col.get(canon, canon)





                                    colname = self._choose_col(colname)





                                    if colname != self.col.get(canon, canon):





                                        logger.debug(


                                            "create_envoi: mapping %s->%s adjusted to %s",


                                            canon,


                                            self.col.get(canon, canon),


                                            colname,


                                        )





                                    p[colname] = payload.get(canon)





                        # preserve id if provided. We will send it as-is. If the remote





                        # DB expects a uuid and rejects non-UUID values, the insert





                        # will be retried without the id (handled below).





                        pid = payload.get("id")





                        if pid:





                            try:





                                p[self.col.get("id", "id")] = str(pid)





                            except Exception:





                                # best-effort: ignore if anything goes wrong





                                pass





                        # Best-effort: remove keys that we know are not present in the remote table





                        try:





                            if getattr(self, "_available_cols", None):





                                for k in list(p.keys()):





                                    if k not in self._available_cols:





                                        logger.info(


                                            "create_envoi: removing unknown column before insert: %s",


                                            k,


                                        )





                                        del p[k]





                        except Exception:





                            # if anything goes wrong while pruning, continue and rely on retry logic





                            pass





                        # Try insert, but be resilient to unknown-column errors by removing





                        # offending keys and retrying a few times.





                        attempts = 0





                        max_attempts = 6





                        last_err = None





                        while attempts < max_attempts:





                            try:





                                # Request representation so we can inspect what was actually stored





                                created = self.client.rest_insert(


                                    self.table, p, return_representation=True


                                )





                                # try to extract created id





                                created_id = None





                                created_row = None





                                try:





                                    if isinstance(created, list) and created:





                                        created_row = created[0]





                                    elif isinstance(created, dict):





                                        created_row = created





                                    if created_row:





                                        for key_try in (self.col.get("id", "id"), "id"):





                                            if key_try in created_row:





                                                created_id = created_row.get(key_try)





                                                break





                                except Exception:





                                    created_id = None





                                # If reference wasn't persisted in the created row but the user provided one,





                                # persist it locally so it appears in lists





                                try:





                                    persisted_ref = None





                                    if created_row:





                                        # try canonical column name or any key containing 'reference'





                                        for k in created_row.keys():





                                            if "reference" in k.lower():





                                                persisted_ref = created_row.get(k)





                                                break





                                    if (


                                        (


                                            not persisted_ref


                                            or str(persisted_ref).strip() == ""


                                        )


                                        and user_reference


                                        and created_id


                                    ):





                                        # save mapping





                                        try:





                                            self._external_refs[str(created_id)] = str(


                                                user_reference


                                            )





                                            d = os.path.dirname(


                                                self._external_refs_path


                                            )





                                            if d and not os.path.exists(d):





                                                os.makedirs(d, exist_ok=True)





                                            tmp_path = self._external_refs_path + ".tmp"





                                            with open(


                                                tmp_path, "w", encoding="utf-8"


                                            ) as _f:





                                                json.dump(


                                                    self._external_refs,


                                                    _f,


                                                    ensure_ascii=False,


                                                    indent=2,


                                                )





                                                _f.flush()





                                                os.fsync(_f.fileno())





                                            os.replace(


                                                tmp_path, self._external_refs_path


                                            )





                                        except Exception:





                                            logger.exception(


                                                "Failed to persist external reference mapping"


                                            )





                                except Exception:





                                    pass





                                return True, None





                            except Exception as e:





                                last_err = str(e)





                                # look for PostgREST message about unknown column





                                msg = last_err





                                # If the DB rejects the provided id because it's not a valid uuid





                                # (e.g., "invalid input syntax for type uuid"), remove the id





                                # from payload and retry once.





                                if "invalid input syntax for type uuid" in msg.lower():





                                    # The DB rejected the provided id (not a valid UUID).





                                    # Strategy: perform the insert without the id but request





                                    # the representation so we obtain the server-generated id.





                                    # Then persist a local mapping server_id -> user_supplied_id





                                    idcol = self.col.get("id", "id")





                                    user_supplied = pid





                                    if idcol in p:





                                        # build payload without id





                                        tmp = dict(p)





                                        tmp.pop(idcol, None)





                                        try:





                                            created = self.client.rest_insert(


                                                self.table,


                                                tmp,


                                                return_representation=True,


                                            )





                                        except Exception as e2:





                                            last_err = str(e2)





                                            break





                                        # extract created id from returned representation





                                        created_id = None





                                        try:





                                            created_row = None





                                            if isinstance(created, list) and created:





                                                created_row = created[0]





                                            elif isinstance(created, dict):





                                                created_row = created





                                            if created_row:





                                                # try common keys





                                                for key_try in (


                                                    self.col.get("id", "id"),


                                                    "id",


                                                ):





                                                    if key_try in created_row:





                                                        created_id = created_row.get(


                                                            key_try


                                                        )





                                                        break





                                                if created_id is None:





                                                    # fallback: find any key named 'id' case-insensitive





                                                    for k in created_row.keys():





                                                        if k.lower() == "id":





                                                            created_id = (


                                                                created_row.get(k)


                                                            )





                                                            break





                                        except Exception:





                                            created_id = None





                                        # persist mapping if possible





                                        if created_id and user_supplied:





                                            try:





                                                self._external_ids[created_id] = str(


                                                    user_supplied


                                                )





                                                d = os.path.dirname(


                                                    self._external_map_path


                                                )





                                                if d and not os.path.exists(d):





                                                    os.makedirs(d, exist_ok=True)





                                                tmp_path = (


                                                    self._external_map_path + ".tmp"


                                                )





                                                with open(


                                                    tmp_path, "w", encoding="utf-8"


                                                ) as _f:





                                                    json.dump(


                                                        self._external_ids,


                                                        _f,


                                                        ensure_ascii=False,


                                                        indent=2,


                                                    )





                                                    _f.flush()





                                                    os.fsync(_f.fileno())





                                                os.replace(


                                                    tmp_path, self._external_map_path


                                                )





                                            except Exception:





                                                logger.exception(


                                                    "Failed to persist external id mapping"


                                                )





                                        return True, None





                                # example message contains: "Could not find the 'commentaire_recep' column"





                                import re





                                m = re.search(


                                    r"Could not find the '([a-zA-Z0-9_]+)' column", msg


                                )





                                if m:





                                    col = m.group(1)





                                    # find matching key(s) in p and remove





                                    removed = False





                                    for k in list(p.keys()):





                                        if (


                                            k.lower().endswith(col.lower())


                                            or k.lower() == col.lower()


                                        ):





                                            del p[k]





                                            removed = True





                                    if removed:





                                        attempts += 1





                                        continue





                                # for other errors or if no column matched, stop retrying





                                break





                        return False, last_err or "Supabase insert failed"





                    except Exception as e:





                        return False, str(e)





                def update_envoi(self, envoi_id, updates):





                    try:





                        # remove expediteur if present (UI rule)





                        if isinstance(updates, dict) and "expediteur" in updates:





                            updates = dict(updates)





                            updates.pop("expediteur", None)





                        # map fields names





                        mapped = {}





                        # reverse map: UI update keys (mostly french) -> canonical -> actual col





                        mapping_ui = {


                            "quantite_recue": "qty_received",  # Corrected: qte_recue -> quantite_recue


                            "ecart": "gap",


                            "date_reception": "received_at",


                            "receptionnaire": "note_receipt",


                            "etat_reception": "delivery_state",  # Corrected: etat_recep -> etat_reception


                            "commentaire_reception": "comment_receipt",  # Corrected: commentaire_recep -> commentaire_reception


                            "statut": "status",


                        }





                        for k, v in updates.items():





                            canon = mapping_ui.get(k, k)





                            # map canon to actual column





                            colname = self.col.get(canon, canon)





                            chosen = self._choose_col(colname)





                            if chosen != colname:





                                logger.debug(


                                    "update_envoi: mapping %s -> %s", colname, chosen


                                )





                                colname = chosen





                            mapped[colname] = v





                        # perform REST update using filter on id





                        # remove mapped keys that are not present in the remote table's available columns





                        removed_keys = []





                        if getattr(self, "_available_cols", None):





                            for k in list(mapped.keys()):





                                if k not in self._available_cols:





                                    removed_keys.append(k)





                                    del mapped[k]





                        if removed_keys:





                            logger.info(


                                "SupabaseAdapter.update_envoi: removed unknown keys before update: %s",


                                removed_keys,


                            )





                        # PostgREST expects raw UUID without extra quotes in the query param





                        filter_expr = f"id=eq.{envoi_id}"





                        attempts = 0





                        max_attempts = 6





                        last_err = None





                        while attempts < max_attempts:





                            try:





                                self.client.rest_update(


                                    self.table,


                                    filter_expr,


                                    mapped,


                                    return_representation=False,


                                )





                                return True, None





                            except Exception as e:





                                last_err = str(e)





                                # detect PostgREST unknown column error and remove offending keys then retry





                                import re





                                m = re.search(


                                    r"Could not find the '([a-zA-Z0-9_]+)' column",


                                    last_err,


                                )





                                if not m:





                                    # try alternate phrasing (Postgres errors)





                                    m2 = re.search(


                                        r"column \"?([a-zA-Z0-9_]+)\"? does not exist",


                                        last_err,


                                        re.IGNORECASE,


                                    )





                                    if m2:





                                        col = m2.group(1)





                                    else:





                                        col = None





                                else:





                                    col = m.group(1)





                                if col:





                                    removed = False





                                    for k in list(mapped.keys()):





                                        if (


                                            k.lower().endswith(col.lower())


                                            or k.lower() == col.lower()


                                        ):





                                            del mapped[k]





                                            removed = True





                                    if removed:





                                        attempts += 1





                                        continue





                                # otherwise stop retrying





                                break





                        return False, last_err or "Supabase update failed"





                    except Exception as e:





                        return False, str(e)





                def delete_envoi(self, envoi_id):





                    try:





                        # PostgREST expects raw UUID without extra quotes in the query param





                        filter_expr = f"id=eq.{envoi_id}"





                        self.client.rest_delete(self.table, filter_expr)





                        return True, None





                    except Exception as e:





                        return False, str(e)





            self._data_layer = SupabaseAdapter(self.supabase_client)





        self.setWindowTitle("Gestion des Envois")





        self.resize(1380, 900)





        self.setStyleSheet(APP_QSS)





        self.alert_cost_per_kg = DEFAULT_ALERT_COST_PER_KG





        # manual save state





        self._dirty = False





        self._save_path_envois = None





        self._save_path_receptions = None





        self.tabs = QTabWidget()





        self.setCentralWidget(self.tabs)





        self.tab_dash = QWidget()





        self.tab_create = QWidget()





        self.tab_list = QWidget()





        self.tab_stats = QWidget()





        self.tab_users = QWidget()





        self.tabs.addTab(self.tab_dash, "Tableau de bord")





        self.tabs.addTab(self.tab_create, "Créer un envoi")





        self.tabs.addTab(self.tab_list, "Suivi des envois")





        self.tabs.addTab(self.tab_stats, "Statistiques")





        self.tabs.addTab(self.tab_users, "Utilisateurs")





        # Bouton de test Supabase





        self.btn_test_supabase = QPushButton("Test Supabase Connection")





        self.btn_test_supabase.clicked.connect(self.test_supabase_connection)





        # Ajout du bouton à la barre d'outils ou à un autre endroit approprié





        # Créons une nouvelle barre d'outils pour les actions de synchronisation





        sync_toolbar = QToolBar("Sync Toolbar")





        sync_toolbar.setMovable(False)





        sync_toolbar.addWidget(self.btn_test_supabase)





        self.addToolBar(sync_toolbar)





        self._inject_topbar()





        # menu / actions for save





        try:





            self._inject_save_actions()





        except Exception:





            pass





        self._build_dashboard()





        self._build_create()





        self._build_list()





        self._build_stats()





        self._build_users()





        self.tabs.currentChanged.connect(self._refresh_tab)





        self._refresh_tab()





        # Appliquer permissions selon le niveau de l'utilisateur





        try:





            self._apply_permissions()





        except Exception:





            pass





        # Hide orphan buttons after UI construction





        from PyQt5.QtCore import QTimer





        QTimer.singleShot(0, self._hide_orphan_buttons)





    def _hide_orphan_buttons(self):


        """Cache toute fenêtre top-level qui est un QPushButton sans parent"""





        from PyQt5.QtWidgets import QApplication, QPushButton





        hidden_count = 0





        for w in QApplication.topLevelWidgets():





            if isinstance(w, QPushButton) and w.parent() is None:





                w.hide()





                hidden_count += 1





        if hidden_count > 0:





            logger.info(f"Hidden {hidden_count} orphan button(s)")





    def test_supabase_connection(self):


        """





        Slot pour le bouton de test de connexion Supabase.





        Affiche le statut de la connexion dans une QMessageBox.





        """





        if not HAS_SUPABASE_LIBS:





            self._toast_info("Supabase non disponible 🔴 (librairies manquantes)")





            return





        ok = supabase_is_online()





        # self.set_status_supabase(ok) # This method does not exist yet





        self._toast_info(


            "Supabase en ligne ✅"


            if ok


            else "Supabase hors-ligne 🔴 (vérifie .env et réseau)"


        )





    def _toast_info(self, message):





        QMessageBox.information(self, "Info", message)





    def on_click_marquer_recu(self):





        try:





            if not self.tbl_list.selectionModel().hasSelection():





                QMessageBox.warning(


                    self,


                    "Sélection requise",


                    "Veuillez sélectionner un envoi à marquer comme reçu.",


                )





                return





            selected_row = self.tbl_list.currentRow()





            # Récupérer l'ID de l'envoi (colonne 0)





            id_item = self.tbl_list.item(selected_row, 0)





            if not id_item:





                raise RuntimeError("ID d'envoi manquant sur la ligne sélectionnée.")





            envoi_id = id_item.text().strip()





            if not envoi_id:





                raise RuntimeError("ID d'envoi manquant sur la ligne sélectionnée.")





            # Dialogue pour saisir la quantité reçue





            qte_recue, ok = QInputDialog.getInt(


                self, "Quantité reçue", "Entrez la quantité reçue :", 0, 0, 9999


            )





            if not ok:





                return





            # Dialogue pour le réceptionnaire





            receptionnaire, ok = QInputDialog.getText(


                self,


                "Réceptionnaire",


                "Nom du réceptionnaire :",


                text=self.username or "Operateur",


            )





            if not ok:





                receptionnaire = self.username or "Operateur"





            # Utiliser la nouvelle interface





            try:





                if hasattr(self._data_layer, "mark_received"):





                    success, err = self._data_layer.mark_received(


                        envoi_id, qte_recue, receptionnaire, ""


                    )





                else:





                    # Fallback pour autres adapters





                    success, err = False, "Interface mark_received non disponible"





                if success:





                    QMessageBox.information(


                        self, "Succès", f"Envoi '{envoi_id}' marqué comme reçu."


                    )





                    self._populate_list()  # Refresh the table





                else:





                    QMessageBox.critical(


                        self, "Erreur", f"Échec marquage réception: {err}"


                    )





            except Exception as e:





                QMessageBox.critical(


                    self, "Erreur de mise à jour", f"Une erreur est survenue : {e}"


                )





        except Exception as e:





            QMessageBox.critical(


                self, "Erreur", f"Impossible de marquer comme reçu : {e}"


            )





    # --- helpers UI





    def _shadowize(self, w, blur=24):





        eff = QGraphicsDropShadowEffect(self)





        eff.setBlurRadius(blur)





        eff.setOffset(0, 8)





        eff.setColor(QColor(17, 24, 39, 30))





        w.setGraphicsEffect(eff)





    def _card(self):





        c = QFrame()





        c.setObjectName("cardX")





        self._shadowize(c)





        return c





    def _primary_btn(self, t):





        b = QPushButton(t)





        b.setProperty("primary", True)





        return b





    def _kpi_card(self, title, accent="#2563FF"):





        card = self._card()





        lay = QVBoxLayout(card)





        lay.setContentsMargins(14, 12, 14, 12)





        lay.setSpacing(4)





        top = QHBoxLayout()





        t = QLabel(title)





        t.setStyleSheet("color:#6B7A90;font-size:12px;")





        dot = QLabel()





        dot.setFixedSize(8, 8)





        dot.setStyleSheet(f"background:{accent};border-radius:4px;")





        top.addWidget(t)





        top.addStretch(1)





        top.addWidget(dot)





        val = QLabel("0")





        val.setStyleSheet("color:#12263F;font-size:28px;font-weight:800;")





        lay.addLayout(top)





        lay.addWidget(val)





        return card, val





    def _inject_topbar(self):





        tb = QToolBar()





        tb.setMovable(False)





        tb.setFloatable(False)





        tb.setStyleSheet("QToolBar{background:#F7F9FC;border:0;padding:4px 8px;}")





        avatar = QPushButton(self.username.upper() if self.username else "USER")





        avatar.setProperty("secondary", True)





        avatar.setStyleSheet(


            "QPushButton[secondary='true']{padding:6px 10px;border-radius:999px;background:#EDF2FF;color:#1D2B4D;}"


        )





        avatar.setDisabled(True)





        tb.addWidget(QWidget())





        tb.addWidget(avatar)





        self.addToolBar(tb)





    def _inject_save_actions(self):





        # Menu: Fichier > Sauvegarder / Enregistrer sous





        men = self.menuBar()





        file_m = men.addMenu("Fichier")





        act_save = QAction("Sauvegarder", self)





        act_save.setShortcut("Ctrl+S")





        act_save.setStatusTip("Écrire toutes les modifications sur le disque (Ctrl+S)")





        act_save.triggered.connect(self._do_save)





        file_m.addAction(act_save)





        act_save_as = QAction("Enregistrer sous...", self)





        act_save_as.triggered.connect(self._do_save_as)





        file_m.addAction(act_save_as)





        # toolbar Save button (icon optional)





        try:





            ico = None





            ico_path = os.path.join(os.getcwd(), "assets", "diskette.png")





            if os.path.exists(ico_path):





                ico = QIcon(ico_path)





        except Exception:





            ico = None





        tb_save = QToolBar()





        tb_save.setMovable(False)





        tb_save.setFloatable(False)





        self.action_save_toolbar = (


            QAction(ico, "Sauvegarder", self) if ico else QAction("Sauvegarder", self)


        )





        self.action_save_toolbar.setShortcut("Ctrl+S")





        self.action_save_toolbar.setToolTip(


            "Écrire toutes les modifications sur le disque (Ctrl+S)"


        )





        self.action_save_toolbar.triggered.connect(self._do_save)





        self.action_save_toolbar.setEnabled(False)





        tb_save.addAction(self.action_save_toolbar)





        self.addToolBar(tb_save)





        # expose for permission control





        self.btn_save_global = self.action_save_toolbar





        # help window title update





        self._update_window_title()





    # ---------------- Dashboard ----------------





    def _build_dashboard(self):





        w = self.tab_dash





        root = QVBoxLayout(w)





        root.setContentsMargins(18, 12, 18, 18)





        root.setSpacing(12)





        row = QHBoxLayout()





        root.addLayout(row)





        self.k1c, self.k1v = self._kpi_card("Total", "#CBD5E1")





        self.k2c, self.k2v = self._kpi_card("En cours", "#60A5FA")





        self.k3c, self.k3v = self._kpi_card("Clôturés", "#22C55E")





        self.k4c, self.k4v = self._kpi_card("En retard", "#EF4444")





        self.k5c, self.k5v = self._kpi_card("Action requise", "#F59E0B")





        self.k6c, self.k6v = self._kpi_card("Coût total (30 j)", "#7C3AED")





        for c in (self.k1c, self.k2c, self.k3c, self.k4c, self.k5c, self.k6c):





            row.addWidget(c)





        card = self._card()





        root.addWidget(card, 1)





        v = QVBoxLayout(card)





        v.setContentsMargins(14, 14, 14, 14)





        v.addWidget(QLabel("Activité (30 jours)"))





        self.fig_d = plt.figure(figsize=(8, 3), facecolor="#FFFFFF")





        self.canvas_d = FigureCanvas(self.fig_d)





        v.addWidget(self.canvas_d, 1)





    def _daily_count(self, rows, headers, days):





        try:





            i_date = headers.index("Date d'envoi")





        except ValueError:





            i_date = 6





        today = datetime.now().date()





        start = today - timedelta(days=days - 1)





        bucket = {(start + timedelta(days=i)): 0 for i in range(days)}





        for r in rows:





            try:





                dt = _parse_dt(r[i_date])





                d = dt.date() if dt else None





                if d and start <= d <= today:





                    bucket[d] += 1





            except Exception:





                pass





        labels = [(start + timedelta(days=i)).strftime("%d/%m") for i in range(days)]





        values = [bucket[start + timedelta(days=i)] for i in range(days)]





        return labels, values





    def _cost_on_day(self, row, idx):





        try:





            denv_dt = _parse_dt(row[idx["date_envoi"]])





            denv = denv_dt.date() if denv_dt else None





            today = datetime.now().date()





            start = today - timedelta(days=29)





            if start <= denv <= today:





                return to_float(row[idx["cout"]], 0.0)





        except Exception:





            pass





        return 0.0





    def _refresh_dashboard(self):





        rows, headers = self._data_layer.get_all_envois()





        idx = self._idx(headers)





        total = len(rows)





        clos = sum(1 for r in rows if str(r[idx["statut"]]).lower() == "clôturé")





        action = sum(1 for r in rows if "action" in str(r[idx["statut"]]).lower())





        late = sum(


            1


            for r in rows


            if is_overdue(r[idx["date_envoi"]], r[idx["date_prev"]])


            and str(r[idx["statut"]]).lower() != "clôturé"


        )





        encours = total - clos





        self.k1v.setText(str(total))





        self.k2v.setText(str(encours))





        self.k3v.setText(str(clos))





        self.k4v.setText(str(late))





        self.k5v.setText(str(action))





        cost_30 = sum(self._cost_on_day(r, idx) for r in rows)





        self.k6v.setText(fmt_money(cost_30))





        _, values = self._daily_count(rows, headers, 30)





        self.fig_d.clear()





        ax = self.fig_d.add_subplot(111)





        ax.plot(values, linewidth=2.2, color="#2563FF")





        ax.fill_between(range(len(values)), values, color="#2563FF", alpha=0.10)





        ax.grid(axis="y", color="#EEF2F8")





        ax.set_facecolor("#FFFFFF")





        self.fig_d.patch.set_facecolor("#FFFFFF")





        self.canvas_d.draw()





    def _refresh_tab(self, index=None):


        """Called when the current tab changes. Accepts the index parameter





        from QTabWidget.currentChanged or no arg when invoked manually.





        """





        try:





            if index is None:





                index = self.tabs.currentIndex()





        except Exception:





            index = 0





        # Tab order: 0=dashboard, 1=create, 2=list, 3=stats, 4=users





        if index == 0:





            try:





                self._refresh_dashboard()





            except Exception:





                pass





        elif index == 1:





            # Create tab doesn't need a refresh action currently





            pass





        elif index == 2:





            try:





                self._populate_list()





            except Exception:





                pass





        elif index == 3:





            try:





                self._refresh_stats()





            except Exception:





                pass





        elif index == 4:





            try:





                self._refresh_users()





            except Exception:





                pass





    # ---------------- Créer un envoi ----------------





    def _build_create(self):





        root = QVBoxLayout(self.tab_create)





        root.setContentsMargins(18, 12, 18, 18)





        root.setSpacing(12)





        card = self._card()





        root.addWidget(card)





        form = QFormLayout(card)





        form.setContentsMargins(18, 18, 18, 18)





        form.setSpacing(10)





        # Inputs (no ID field; Supabase will generate the id)





        self.in_type = QComboBox()





        self.in_type.addItems(["Pièces", "Machines", "Autre"])





        self.in_desc = QLineEdit()





        self.in_desc.setPlaceholderText("Description détaillée")





        self.in_reference = QLineEdit()





        self.in_reference.setPlaceholderText("Référence (optionnel)")





        self.in_qprev = QLineEdit()





        self.in_qprev.setPlaceholderText("Quantité prévue")





        # Expéditeur : pré-rempli depuis la session et non modifiable





        self.in_exped = QLineEdit()





        self.in_exped.setPlaceholderText("Nom expéditeur")





        try:





            self.in_exped.setText(self.username or "")





        except Exception:





            pass





        self.in_exped.setReadOnly(True)





        self.in_dest = QLineEdit()





        self.in_dest.setPlaceholderText("Nom destinataire")





        self.in_addr = QLineEdit()





        self.in_addr.setPlaceholderText("Adresse de destination")





        # ETA input: compact relative delay (days + hours) + read-only computed ETA preview





        self.in_eta_days = QSpinBox()





        self.in_eta_days.setRange(0, 30)





        self.in_eta_days.setValue(0)





        self.in_eta_days.setToolTip("Nombre de jours à ajouter à la date d'expédition")





        self.in_eta_hours = QSpinBox()





        self.in_eta_hours.setRange(0, 23)





        self.in_eta_hours.setValue(0)





        self.in_eta_hours.setToolTip("Nombre d'heures à ajouter en plus")





        # compact widget row inside a styled frame (ETA block)





        eta_block = QFrame()





        eta_block.setObjectName("etaBlock")





        eta_block.setContentsMargins(8, 8, 8, 8)





        eta_block.setFrameShape(QFrame.StyledPanel)





        eta_inner = QHBoxLayout()





        eta_inner.setSpacing(8)





        eta_inner.setContentsMargins(6, 6, 6, 6)





        # label + spin for days





        lbl_days = QLabel("Jours")





        lbl_days.setFixedWidth(40)





        eta_inner.addWidget(lbl_days)





        self.in_eta_days.setFixedWidth(78)





        eta_inner.addWidget(self.in_eta_days)





        # label + spin for hours





        lbl_hours = QLabel("Heures")





        lbl_hours.setFixedWidth(45)





        eta_inner.addWidget(lbl_hours)





        self.in_eta_hours.setFixedWidth(78)





        eta_inner.addWidget(self.in_eta_hours)





        eta_inner.addStretch(1)





        eta_block.setLayout(eta_inner)





        # ETA preview (read-only) shown under the block





        self.lbl_eta_calc = QLabel("")





        self.lbl_eta_calc.setStyleSheet("color:#6B7A90;font-size:12px;padding-top:6px;")





        # default preview





        try:





            self.lbl_eta_calc.setText(


                (datetime.now() + timedelta(days=0)).strftime("%Y-%m-%d %H:%M")


            )





        except Exception:





            self.lbl_eta_calc.setText("")





        self.in_poids = QLineEdit()





        self.in_poids.setPlaceholderText("Poids en kg (ex: 123.4)")





        self.in_transp = QLineEdit()





        self.in_transp.setPlaceholderText("Transporteur")





        self.in_mode = QComboBox()





        self.in_mode.addItems(["Route", "Air", "Mer"])





        self.in_cout = QLineEdit()





        self.in_cout.setPlaceholderText(f"Coût du transport ({CURRENCY})")





        form.addRow("Type de matériel", self.in_type)





        form.addRow("Description", self.in_desc)





        form.addRow("Référence", self.in_reference)





        form.addRow("Quantité prévue", self.in_qprev)





        form.addRow("Expéditeur", self.in_exped)





        form.addRow("Destinataire", self.in_dest)





        form.addRow("Adresse", self.in_addr)





        # Estimated delay block (ETA frame + preview)





        v_eta = QVBoxLayout()





        v_eta.setContentsMargins(0, 0, 0, 0)





        v_eta.setSpacing(4)





        v_eta.addWidget(eta_block)





        v_eta.addWidget(self.lbl_eta_calc)





        eta_container = QWidget()





        eta_container.setLayout(v_eta)





        form.addRow("Délai estimé", eta_container)





        form.addRow("Poids (kg)", self.in_poids)





        form.addRow("Transporteur", self.in_transp)





        form.addRow("Mode de transport", self.in_mode)





        form.addRow(f"Coût transport ({CURRENCY})", self.in_cout)





        btns = QHBoxLayout()





        btns.addStretch(1)





        self.bt_save = self._primary_btn("Sauvegarder l'envoi")





        self.bt_save.clicked.connect(self._create_envoi)





        btns.addWidget(self.bt_save)





        root.addLayout(btns)





        # connect ETA spinboxes to live recalculation (safe if method exists)





        try:





            self.in_eta_days.valueChanged.connect(self._recalc_eta_preview)





            self.in_eta_hours.valueChanged.connect(self._recalc_eta_preview)





            # initial recalc





            try:





                self._recalc_eta_preview()





            except Exception:





                pass





        except Exception:





            pass





    def _create_envoi(self):





        # Permission: Direction (2) cannot create envois





        if int(self.user_level or 0) == 2:





            QMessageBox.warning(


                self, "Permission", "Ton rôle ne permet pas de créer des envois."


            )





            return





        try:





            # Let Supabase generate the ID automatically; do not collect an ID in the UI.





            type_envoi = self.in_type.currentText()





            desc = self.in_desc.text().strip()





            reference = self.in_reference.text().strip()

            # [REF-PROBE] Traçage form reference
            ref_val = self.in_reference.text().strip() if hasattr(self, "in_reference") else None
            self._log_debug(f"[REF-PROBE] form reference = {ref_val!r}")

            qprev_text = self.in_qprev.text().strip()





            exp = self.in_exped.text().strip()





            dest = self.in_dest.text().strip()





            addr = self.in_addr.text().strip()





            # compute ETA from relative days/hours spinboxes





            try:





                days = int(self.in_eta_days.value())





                hours = int(self.in_eta_hours.value())





            except Exception:





                days = 0





                hours = 0





            if days == 0 and hours == 0:





                QMessageBox.warning(


                    self,


                    "Délai manquant",


                    "Veuillez indiquer au moins 1 heure ou 1 jour.",


                )





                return





            # base dispatch datetime: if a dispatch widget exists use it, else now





            try:





                base_dt = datetime.now()





                # compute ETA local then convert to UTC for storage





                eta_local = base_dt + timedelta(days=days, hours=hours)





                # validate ETA not in the past when base is now()





                if eta_local < datetime.now():





                    QMessageBox.warning(


                        self,


                        "Date invalide",


                        "L'ETA calculée est passée. Ajuste le délai.",


                    )





                    return





                dprev = eta_local.astimezone(timezone.utc).isoformat()





            except Exception:





                dprev = ""





            poids = to_float(self.in_poids.text().strip(), 0.0)





            transp = self.in_transp.text().strip()





            mode = self.in_mode.currentText()





            cout = to_float(self.in_cout.text().strip(), 0.0)





            if not type_envoi or qprev_text == "" or not exp or not dest:





                QMessageBox.warning(


                    self,


                    "Champs manquants",


                    "Complète au moins Type, Qté prévue, Expéditeur, Destinataire.",


                )





                return





            qprev = safe_int(qprev_text, 0)





            # (no fallback needed; ETA was computed from spinboxes)





            payload = {


                "type": type_envoi,  # Corrected: type_envoi -> type


                "description": desc,


                "reference": reference,


                "quantite_prevue": qprev,


                "quantite_recue": 0,  # Corrected: qte_recue -> quantite_recue


                "ecart": qprev,


                "expediteur": exp,


                "destinataire": dest,


                "adresse": addr,


                # store dispatch time and ETA in ISO8601 UTC


                "date_envoi": datetime.now(timezone.utc).isoformat(),


                "statut": "En attente",


                "receptionnaire": "",


                "date_reception": "",


                "etat_reception": "",  # Corrected: etat_recep -> etat_reception


                "commentaire_reception": "",  # Corrected: commentaire_recep -> commentaire_reception


                "date_prevue": dprev,


                "poids_kg": poids,


                "transporteur": transp,


                "mode": mode,  # Corrected: mode_transport -> mode


                "cout_transport": cout,


            }





            ok, err = self._data_layer.create_envoi(payload)





            if ok:





                self.dialog_helper.show_success("Envoi créé.")





                self._refresh_tab()





                # mark dirty: user must explicitly save





                self._set_dirty(True)





                for w in (


                    self.in_desc,


                    self.in_reference,


                    self.in_qprev,


                    self.in_exped,


                    self.in_dest,


                    self.in_addr,


                    self.in_poids,


                    self.in_transp,


                    self.in_cout,


                ):





                    try:





                        w.clear()





                    except Exception:





                        pass





                # reset spinboxes and ETA preview





                try:





                    self.in_eta_days.setValue(0)





                    self.in_eta_hours.setValue(0)





                    self.lbl_eta_calc.setText(


                        (datetime.now() + timedelta()).strftime("%Y-%m-%d %H:%M")


                    )





                except Exception:





                    pass





            else:





                QMessageBox.critical(self, "Erreur", f"Impossible de créer: {err}")





        except ValueError:





            self.dialog_helper.show_error("Erreur de validation", "La quantité prévue doit être un nombre.")





    def _recalc_eta_preview(self):


        """Recalculate ETA preview label from spinboxes and dispatch base (now for create)."""





        try:





            days = int(self.in_eta_days.value())





            hours = int(self.in_eta_hours.value())





            if days == 0 and hours == 0:





                # disable save





                try:





                    self.bt_save.setEnabled(False)





                except Exception:





                    pass





                self.lbl_eta_calc.setText("")





                return





            try:





                base_dt = datetime.now()





                eta_local = base_dt + timedelta(days=days, hours=hours)





                self.lbl_eta_calc.setText(eta_local.strftime("%Y-%m-%d %H:%M"))





                # enable save unless ETA in past





                if eta_local < datetime.now():





                    try:





                        self.bt_save.setEnabled(False)





                    except Exception:





                        pass





                else:





                    try:





                        self.bt_save.setEnabled(True)





                    except Exception:





                        pass





            except Exception:





                try:





                    self.bt_save.setEnabled(False)





                except Exception:





                    pass





                self.lbl_eta_calc.setText("")





        except Exception:





            pass





    # ---------------- Suivi ----------------

    def _calculate_official_status(self, row_data, idx):
        """
        Calcule le statut officiel basé sur les données de la ligne.
        Priorité: Action requise > En attente > Conforme
        """
        try:
            # Récupérer les valeurs nécessaires
            statut = str(row_data[idx.get("statut", self.COL_STATUS)]).lower()
            ecart = safe_int(row_data[idx.get("ecart", self.COL_ECART)], 0)

            # 1. Vérifier les conditions "Action requise" (priorité maximale)
            if "action" in statut or ecart < 0:
                return "Action requise", "#FF4500", "#FFFFFF"  # Rouge foncé avec texte blanc

            # 2. Vérifier les conditions "En attente"
            if "attente" in statut or "retard" in statut or ecart > 0:
                return "En attente", "#FF9506", "#FFFFFF"  # Orange avec texte blanc

            # 3. Par défaut ou si conforme
            if "clôturé" in statut or "conforme" in statut or ecart == 0:
                return "Conforme", "#16A085", "#FFFFFF"  # Vert avec texte blanc

            # Statut par défaut si aucune condition n'est remplie
            return "En attente", "#FF9506", "#FFFFFF"

        except Exception as e:
            # En cas d'erreur, retourner un statut par défaut
            return "En attente", "#FF9506", "#FFFFFF"

    def apply_status_colors(self, row):
        """Applique les couleurs de statut sur la ligne du tableau sans jamais faire planter l'UI."""
        import logging
        logger = logging.getLogger(__name__)

        try:
            # Garde-fous : vérifier validité de la ligne et du tableau
            if not hasattr(self, 'table') or not self.table:
                return
            if row >= self.table.rowCount() or row < 0:
                return
            if self.table.columnCount() == 0:
                return

            # Récupérer les headers et créer l'index avec protection
            headers = []
            for col in range(self.table.columnCount()):
                header_item = self.table.horizontalHeaderItem(col)
                headers.append(header_item.text() if header_item else f"Col{col}")

            if not headers:
                return

            # Récupération sécurisée des cellules nécessaires
            try:
                idx = self._idx(headers)
                statut_col = idx.get("statut", 7)
                ecart_col = idx.get("ecart", getattr(self, 'COL_ECART', -1))
            except Exception:
                return

            # Récupération de la cellule statut
            cell_statut = None
            if statut_col < self.table.columnCount() and statut_col >= 0:
                cell_statut = self.table.item(row, statut_col)

            # Récupération de la cellule écart
            cell_ecart = None
            if ecart_col >= 0 and ecart_col < self.table.columnCount():
                cell_ecart = self.table.item(row, ecart_col)

            # Application des couleurs de statut
            if cell_statut:
                statut_val = cell_statut.text().strip() if cell_statut.text() else ""

                # Fonction helper pour créer les brushes
                def brush(rgb):
                    from PyQt5.QtGui import QBrush, QColor
                    return QBrush(QColor(*rgb))

                try:
                    if statut_val == "Conforme":
                        cell_statut.setBackground(brush((198, 239, 206)))
                        cell_statut.setForeground(QBrush(Qt.black))
                    elif statut_val == "En attente":
                        cell_statut.setBackground(brush((221, 235, 247)))
                        cell_statut.setForeground(QBrush(Qt.black))
                    elif statut_val == "Action requise":
                        cell_statut.setBackground(brush((255, 235, 156)))
                        cell_statut.setForeground(QBrush(Qt.black))
                    elif statut_val == "Endommagé":
                        cell_statut.setBackground(brush((255, 199, 206)))
                        cell_statut.setForeground(QBrush(Qt.black))
                    else:
                        # neutre - effacer couleurs
                        cell_statut.setBackground(QBrush())
                        cell_statut.setForeground(QBrush())
                except Exception:
                    # En cas d'erreur de couleur, ne pas planter
                    pass

            # Style pour la cellule écart (optionnel)
            if cell_ecart:
                try:
                    ecart_text = cell_ecart.text().strip() if cell_ecart.text() else ""
                    if ecart_text:
                        ecart_val = safe_int(ecart_text, 0)
                        if ecart_val != 0:
                            from PyQt5.QtGui import QBrush, QColor
                            cell_ecart.setBackground(QColor("#EF4444"))
                            cell_ecart.setForeground(QBrush(Qt.white))
                except Exception:
                    # En cas d'erreur de couleur, ne pas planter
                    pass

        except Exception as e:
            # Ne jamais faire planter l'UI pour une coloration
            if logger:
                logger.warning("apply_status_colors: %s", e, exc_info=True)
            else:
                print("apply_status_colors warning:", e)




    def _idx(self, headers):





        H = {h.lower(): i for i, h in enumerate(headers)}





        return {


            "id": H.get("id", 0),


            "statut": H.get("statut", 7),


            "date_envoi": H.get("date d'envoi", 6),


            "date_prev": H.get("date prévue", 16),


            "ecart": H.get("écart", 10),


            "qprev": H.get("qté prévue", 8),


            "qrec": H.get("qté reçue", 9),


            "dest": H.get("destinataire", 4),


            "delai": H.get("délai (calculé)", 11),


            "date_recep": H.get("date de réception", 13),


            "cout": H.get("coût transport", 20),


            "poids": H.get("poids (kg)", 17),


            "transp": H.get("transporteur", 18),


            "mode": H.get("mode", 19),

            "reference": H.get(self.key_for_header("référence"), 2),


        }





    def _build_list(self):





        root = QVBoxLayout(self.tab_list)





        root.setContentsMargins(18, 12, 18, 18)





        root.setSpacing(12)





        filter_card = self._card()





        root.addWidget(filter_card)





        fl = QHBoxLayout(filter_card)





        fl.setContentsMargins(12, 12, 12, 12)





        self.search = QLineEdit()





        self.search.setPlaceholderText(


            "Recherche (ID, destinataire, transporteur, etc.)"


        )





        self.filter_statut = QComboBox()





        self.filter_statut.addItems(


            ["Tous", "En attente", "Pris en charge", "Clôturé", "Action requise"]


        )





        self.filter_mode = QComboBox()





        self.filter_mode.addItems(["Tous", "Route", "Mer", "Air", "Rail", "Autre"])





        self.filter_transp = QComboBox()





        self.filter_transp.addItem("Tous")





        btn = self._primary_btn("Rechercher")





        btn.clicked.connect(self._populate_list)





        fl.addWidget(QLabel("Filtres :"))





        fl.addWidget(self.search, 5)





        fl.addWidget(self.filter_statut, 2)





        fl.addWidget(self.filter_mode, 2)





        fl.addWidget(self.filter_transp, 2)





        fl.addWidget(btn)





        # --- ensure table card/layout exists (compat) ---





        from PyQt5.QtWidgets import QTableWidget, QHeaderView, QFrame





        table_card = getattr(self, "table_card", None)





        if table_card is None:





            table_card = QFrame(self)





            table_card.setFrameShape(QFrame.StyledPanel)





            table_card.setObjectName("table_card")





            # root est le layout principal de la page Liste





            root.addWidget(table_card, 1)





            setattr(self, "table_card", table_card)





        card_layout = table_card.layout()





        if card_layout is None:





            card_layout = QVBoxLayout(table_card)





            card_layout.setContentsMargins(12, 12, 12, 12)





            card_layout.setSpacing(8)





            table_card.setLayout(card_layout)





        # --- create table if missing ---





        headers = [


            "ID",


            "Référence",


            "Type",


            "Description",


            "Expéditeur",


            "Destinataire",


            "Adresse",


            "Date envoi",


            "Statut",


            "Qté prévue",


            "Qté reçue",


            "Écart",


            "Poids (kg)",


            "Transporteur",


            "Mode",


            "Coût transport",


            "Créé le",


            "Modifié le",


            "user_id",


        ]





        self.tbl_list = getattr(self, "tbl_list", None)





        if self.tbl_list is None:





            self.tbl_list = QTableWidget(table_card)





            # alias rétrocompat pour anciens bouts de code





            self.table = self.tbl_list





            self.tbl_list.setSelectionBehavior(self.tbl_list.SelectRows)





            self.tbl_list.setAlternatingRowColors(True)





            self.tbl_list.setSortingEnabled(True)





            self.tbl_list.setColumnCount(len(headers))





            self.tbl_list.setHorizontalHeaderLabels(headers)





            self.tbl_list.horizontalHeader().setStretchLastSection(True)





            self.tbl_list.horizontalHeader().setSectionResizeMode(


                QHeaderView.ResizeToContents


            )





            card_layout.addWidget(self.tbl_list, 1)





        else:





            # assure parentage + en-têtes





            if self.tbl_list.parent() is not table_card:





                self.tbl_list.setParent(table_card)





            if self.tbl_list.columnCount() != len(headers):





                self.tbl_list.setColumnCount(len(headers))





            self.tbl_list.setHorizontalHeaderLabels(headers)





            if self.tbl_list not in [


                card_layout.itemAt(i).widget()


                for i in range(card_layout.count())


                if card_layout.itemAt(i)


                and hasattr(card_layout.itemAt(i), "widget")


                and card_layout.itemAt(i).widget()


            ]:





                card_layout.addWidget(self.tbl_list, 1)





        # --- charger la table maintenant ---





        try:





            logger.info(f"Table created with {len(headers)} columns: {self.tbl_list}")





            self._populate_list()





        except Exception as e:





            # fail-safe: la table reste visible même si la lecture échoue





            logger.warning(f"Failed to populate table: {e}")





        act = QHBoxLayout()





        act.addStretch(1)





        self.btn_rec = self._primary_btn("Marquer reçu")





        self.btn_rec.clicked.connect(self._mark_received)





        self.btn_del = self._primary_btn("Supprimer")





        self.btn_del.clicked.connect(self._delete_envoi)





        self.btn_csv = self._primary_btn("Export CSV")





        self.btn_csv.clicked.connect(self._export_csv)





        self.btn_pdf = self._primary_btn("Export PDF")





        self.btn_pdf.clicked.connect(self._export_pdf)





        self.btn_late = self._primary_btn("Vérifier retards")





        self.btn_late.clicked.connect(self._check_late)





        for btn in (


            self.btn_rec,


            self.btn_del,


            self.btn_csv,


            self.btn_pdf,


            self.btn_late,


        ):





            act.addWidget(btn)





        # Add action buttons to the card layout (after the table)





        card_layout.addLayout(act)





    def _populate_list(self):
        # [REF-PROBE] Tracing UI header mapping
        self._log_debug(f"[REF-PROBE] header map 'Référence' -> {self.key_for_header('Référence')}")

        rows, headers = self._data_layer.get_all_envois()

        idx = self._idx(headers)





        # -- Rendre les en-têtes lisibles sans changer la largeur : tooltips au survol





        from PyQt5.QtCore import Qt





        from PyQt5.QtWidgets import QHeaderView





        # 1) définir colonnes et labels visibles





        self.table.setColumnCount(len(headers))





        self.table.setHorizontalHeaderLabels(headers)





        # 2) tooltips = libellés complets au survol





        for col, title in enumerate(headers):





            item = self.table.horizontalHeaderItem(col)





            if item is not None:





                item.setToolTip(title)





        # 3) réglages d'en-tête : même largeur, joli rendu





        h = self.table.horizontalHeader()





        h.setDefaultAlignment(Qt.AlignCenter)





        h.setFixedHeight(32)  # ajuste 30–36 selon ta police





        h.setSectionResizeMode(QHeaderView.Interactive)  # on garde la largeur actuelle





        h.setStretchLastSection(False)





        # Hide the ID column from the user-facing table while keeping it





        # in the model so existing code that relies on column positions





        # continues to work. Exports will explicitly strip the ID column.





        try:





            if self.table.columnCount() > 0:





                self.table.setColumnHidden(0, True)





        except Exception:





            pass





        transports = sorted(


            {


                str(r[idx["transp"]]).strip()


                for r in rows


                if str(r[idx["transp"]]).strip()


            }


        )





        cur_t = (


            self.filter_transp.currentText()


            if self.filter_transp.count() > 0


            else "Tous"


        )





        self.filter_transp.clear()





        self.filter_transp.addItem("Tous")





        [self.filter_transp.addItem(t) for t in transports]





        if cur_t in transports or cur_t == "Tous":





            self.filter_transp.setCurrentText(cur_t)





        term = self.search.text().lower().strip()





        filt = self.filter_statut.currentText()





        mode_sel = self.filter_mode.currentText()





        transp_sel = self.filter_transp.currentText()





        data = []





        for r in rows:





            statut = str(r[idx["statut"]])





            ok = filt == "Tous" or statut == filt





            if ok and term:





                ok = term in " ".join([str(x) for x in r]).lower()





            if ok and mode_sel != "Tous":





                ok = str(r[idx["mode"]]).strip().lower() == mode_sel.lower()





            if ok and transp_sel != "Tous":





                ok = str(r[idx["transp"]]).strip().lower() == transp_sel.lower()





            if ok:





                data.append(r)





        self.table.setColumnCount(len(headers))





        self.table.setHorizontalHeaderLabels(headers)





        self.table.setRowCount(len(data))





        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)





        self.table.verticalHeader().setVisible(False)





        self.table.setStyleSheet(


            self.table.styleSheet() + " QTableWidget::item{padding:6px;}"


        )





        for i, r in enumerate(data):





            try:





                denv = _parse_dt(r[idx["date_envoi"]])





                drec = (


                    _parse_dt(r[idx["date_recep"]])


                    if r[idx["date_recep"]]


                    else datetime.now()


                )





                if drec and isinstance(drec, datetime):





                    pass





                delta = drec - denv





                r[idx["delai"]] = f"{delta.days}j {int(delta.seconds/3600)}h"





            except Exception:





                r[idx["delai"]] = ""





            # Convert row data to dict for mapping
            row_dict = {headers[k]: r[k] for k in range(len(headers)) if k < len(r)}

            for j, header_text in enumerate(headers):
                # Use header-to-key mapping for value lookup
                data_key = self.key_for_header(header_text)
                value = row_dict.get(data_key, "")

                # Fallback to original value if mapping doesn't exist
                if not value and j < len(r):
                    value = r[j]

                it = QTableWidgetItem(str(value))
                it.setFlags(it.flags() ^ Qt.ItemIsEditable)
                self.table.setItem(i, j, it)





            statut = str(r[idx["statut"]]).lower()





            ecart = safe_int(r[idx["ecart"]], 0)





            poids = to_float(r[idx["poids"]], 0.0)





            cout = to_float(r[idx["cout"]], 0.0)





            cost_per_kg = (cout / poids) if poids > 0 else 0.0





            # Nouvelle logique de calcul du statut et coloration
            cell_stat = self.table.item(i, idx["statut"])

            # Utiliser la nouvelle fonction de calcul de statut
            status_text, bg_color, fg_color = self._calculate_official_status(r, idx)

            # Appliquer la coloration
            cell_stat.setBackground(QColor(bg_color))
            cell_stat.setForeground(QColor(fg_color))
            cell_stat.setText(status_text)





            cell_ecart = self.table.item(i, idx["ecart"])





            if ecart != 0:





                cell_ecart.setBackground(QColor("#EF4444"))





                cell_ecart.setForeground(Qt.white)





            if poids > 0 and cost_per_kg > self.alert_cost_per_kg:





                for col in range(self.table.columnCount()):





                    it = self.table.item(i, col)





                    if it:





                        it.setBackground(QBrush(QColor(255, 239, 214)))





                cell_stat.setBackground(QColor("#FFF7E6"))





                cell_stat.setForeground(QColor("#7C2D12"))





                if ecart != 0:





                    cell_ecart.setBackground(QColor("#EF4444"))





                    cell_ecart.setForeground(Qt.white)

    def _check_degraded_mode(self):
        """
        🔧 Vérifie si la DataLayer est en mode dégradé et adapte l'UI.

        Désactive le bouton "Marquer reçu" et ajoute un tooltip explicatif
        si les colonnes de réception sont manquantes.
        """
        try:
            # Vérifier si SQLiteAdapter et son repo existent
            if hasattr(self._data_layer, 'repo') and hasattr(self._data_layer.repo, 'is_degraded_mode'):
                is_degraded, reason = self._data_layer.repo.is_degraded_mode()

                if is_degraded:
                    # Désactiver le bouton "Marquer reçu"
                    if hasattr(self, 'btn_rec'):
                        self.btn_rec.setEnabled(False)
                        self.btn_rec.setToolTip(f"⚠️ Mode dégradé: {reason}\n\nLes colonnes de réception sont manquantes dans la base de données.\nContactez l'administrateur ou exécutez une migration.")
                        logger.warning(f"🔧 UI en mode dégradé - Bouton 'Marquer reçu' désactivé: {reason}")

                    # Optionnel: Ajouter un message d'avertissement dans la status bar
                    if hasattr(self, 'statusbar'):
                        self.statusbar.showMessage(f"⚠️ Mode dégradé: Fonctionnalités de réception limitées", 10000)
                else:
                    # Mode normal - s'assurer que le bouton est activé
                    if hasattr(self, 'btn_rec'):
                        self.btn_rec.setEnabled(True)
                        self.btn_rec.setToolTip("Marquer cet envoi comme reçu")

        except Exception as e:
            logger.error(f"🔧 Erreur lors de la vérification du mode dégradé: {e}")
            # En cas d'erreur, désactiver par sécurité
            if hasattr(self, 'btn_rec'):
                self.btn_rec.setEnabled(False)
                self.btn_rec.setToolTip("⚠️ Erreur de configuration - Fonctionnalité temporairement indisponible")

    def _mark_received(self):
        """
        Workflow "Marquer reçu" robuste avec gestion complète d'erreurs.

        Processus:
        1. Récupère l'envoi sélectionné (id, quantite_prevue)
        2. Interface utilisateur pour saisie quantite_recue, etat_reception, commentaire
        3. Calcule ecart_calcule = round((quantite_prevue or 0) - (quantite_recue or 0), 2)
        4. Détermine statut selon règles métier strictes
        5. Sauvegarde via data layer avec SQL paramétré
        6. Rafraîchit l'interface en préservant la sélection
        """
        from logging_config import get_app_logger, log_user_action, log_database_operation, log_exception_with_context

        logger = get_app_logger()
        envoi_id = None
        selected_row = -1

        try:
            # === 1. RÉCUPÉRATION ENVOI SÉLECTIONNÉ ===
            selected_row = self.table.currentRow()
            if selected_row < 0:
                QMessageBox.information(self, "Sélection", "Veuillez sélectionner un envoi dans le tableau.")
                return

            # Récupération sécurisée de l'ID et quantité prévue
            try:
                id_item = self.table.item(selected_row, 0)
                if not id_item or not id_item.text().strip():
                    raise ValueError("ID envoi vide ou invalide")

                envoi_id = id_item.text().strip()

                # Récupération quantité prévue depuis les données actuelles
                rows, headers = self._data_layer.get_all_envois()
                idx = self._idx(headers)
                quantite_prevue = 0.0
                envoi_trouve = False

                for r in rows:
                    if str(r[idx["id"]]).strip() == envoi_id:
                        quantite_prevue = float(r[idx["qprev"]]) if r[idx["qprev"]] not in (None, "") else 0.0
                        envoi_trouve = True
                        break

                if not envoi_trouve:
                    raise ValueError(f"Envoi {envoi_id} non trouvé dans les données")

            except (ValueError, IndexError, TypeError) as e:
                QMessageBox.critical(self, "Erreur de Sélection",
                                   f"Impossible de récupérer l'envoi sélectionné : {e}")
                log_exception_with_context(logger, e, "get_selected_envoi",
                                         {"selected_row": selected_row, "envoi_id": envoi_id})
                return

            # Log début d'action
            log_user_action(logger, "mark_received_start", self.username, envoi_id,
                          f"quantite_prevue={quantite_prevue}")

            # === 2. INTERFACE UTILISATEUR POUR SAISIE ===
            # Saisie quantité reçue avec validation
            quantite_recue, ok = QInputDialog.getDouble(
                self, "Quantité reçue",
                f"Envoi: {envoi_id}\nQuantité prévue: {quantite_prevue}\n\nQuantité reçue :",
                value=0.0, min=0.0, max=999999.99, decimals=2
            )
            if not ok:
                logger.info(f"Utilisateur a annulé la saisie pour envoi {envoi_id}")
                return

            # Saisie état de réception
            etat_reception, ok = QInputDialog.getItem(
                self, "État de réception",
                "Sélectionnez l'état de la réception :",
                ["Conforme", "Incomplet", "Endommagé", "En attente"],
                0, False
            )
            if not ok:
                logger.info(f"Utilisateur a annulé la sélection d'état pour envoi {envoi_id}")
                return

            # Saisie commentaire (optionnel)
            commentaire_reception, ok = QInputDialog.getMultiLineText(
                self, "Commentaire (optionnel)",
                "Ajoutez un commentaire si nécessaire :",
                ""
            )
            if not ok:
                commentaire_reception = ""  # Optionnel, continuer même si annulé

            # === 3. CALCULS ET VALIDATION MÉTIER ===
            try:
                # Conversions sécurisées avec gestion des valeurs nulles
                quantite_prevue = float(quantite_prevue or 0)
                quantite_recue = float(quantite_recue or 0)

                # Validation métier
                if quantite_recue < 0:
                    QMessageBox.critical(self, "Erreur de Validation",
                                       "La quantité reçue ne peut pas être négative.")
                    return

                # Calcul écart selon spécification exacte
                ecart_calcule = round((quantite_prevue or 0) - (quantite_recue or 0), 2)

                # Détermination automatique du statut selon règles métier strictes
                if abs(ecart_calcule) < 1e-9:  # Conformité parfaite
                    statut = "Conforme"
                elif (quantite_recue or 0) == 0:  # Rien reçu
                    statut = "En attente"
                else:  # Écart détecté
                    statut = "Action requise"

                logger.info(f"Calculs effectués - Prévue: {quantite_prevue}, Reçue: {quantite_recue}, "
                          f"Écart: {ecart_calcule}, Statut: {statut}")

            except (ValueError, TypeError) as e:
                QMessageBox.critical(self, "Erreur de Calcul",
                                   f"Erreur dans les valeurs numériques : {e}")
                log_exception_with_context(logger, e, "calculation",
                                         {"quantite_prevue": quantite_prevue, "quantite_recue": quantite_recue})
                return

            # Vérification permissions
            if int(self.user_level or 0) == 2:
                QMessageBox.warning(self, "Permission Insuffisante",
                                  "Votre rôle ne permet pas de marquer une réception.")
                return

            # === 4. SAUVEGARDE VIA DATA LAYER ROBUSTE ===
            try:
                # Préparation payload normalisé selon spécifications
                updates = {
                    "quantite_recue": float(quantite_recue),
                    "etat_reception": str(etat_reception).strip(),
                    "commentaire_reception": str(commentaire_reception).strip(),
                    "ecart": ecart_calcule,  # Utiliser 'ecart' comme standard
                    "statut": str(statut),
                    "date_reception": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "receptionnaire": self.username or "Operateur"
                }

                # Tentative de sauvegarde via data layer
                logger.info(f"Tentative de mise à jour envoi {envoi_id} avec données : {updates}")
                success, error_msg = self._data_layer.update_envoi(envoi_id, updates)

                if not success:
                    error_details = error_msg or "Erreur inconnue lors de la sauvegarde"
                    raise Exception(f"Échec mise à jour base de données : {error_details}")

                # Log succès opération
                log_database_operation(logger, "UPDATE", "envois", envoi_id, True)
                log_user_action(logger, "mark_received_success", self.username, envoi_id,
                              f"quantite_recue={quantite_recue}, ecart={ecart_calcule}, statut={statut}")

            except Exception as db_error:
                # Log détaillé de l'erreur
                log_exception_with_context(logger, db_error, "database_update",
                                         {"envoi_id": envoi_id, "updates": updates})

                # Message d'erreur contextuel pour l'utilisateur
                if "no such column" in str(db_error).lower():
                    error_msg = ("Erreur de structure de base de données. "
                               "Veuillez exécuter la migration des colonnes de réception.")
                elif "constraint" in str(db_error).lower():
                    error_msg = f"Contrainte de base de données violée : {db_error}"
                elif "locked" in str(db_error).lower():
                    error_msg = "Base de données temporairement verrouillée. Réessayez dans quelques secondes."
                else:
                    error_msg = f"Erreur technique lors de la sauvegarde : {db_error}"

                QMessageBox.critical(self, "Erreur de Sauvegarde",
                                   f"{error_msg}\n\nConsultez les logs pour plus de détails.")
                return

            # === 5. RAFRAÎCHISSEMENT INTERFACE (SANS BLOQUER UI) ===
            try:
                # Sauvegarder la sélection actuelle avant rafraîchissement
                current_selection_id = envoi_id

                # Rafraîchir les données
                self._refresh_stats()
                self._refresh_table_with_selection(current_selection_id)
                self._set_dirty(True)

                # Log confirmation UI update
                logger.info(f"Interface rafraîchie avec succès, sélection préservée pour {current_selection_id}")

            except Exception as refresh_error:
                log_exception_with_context(logger, refresh_error, "ui_refresh", {"envoi_id": envoi_id})
                # Fallback : rafraîchissement simple sans conservation sélection
                try:
                    self._refresh_table()
                except:
                    logger.warning("Rafraîchissement fallback impossible")

            # === 6. MESSAGE DE SUCCÈS ===
            success_msg = (
                f"Réception enregistrée : quantité reçue {quantite_recue}, "
                f"écart {ecart_calcule:+.2f}. Statut: {statut}."
            )
            QMessageBox.information(self, "Réception Confirmée", success_msg)

        except Exception as global_error:
            # Garde-fou global - aucun plantage possible
            log_exception_with_context(logger, global_error, "mark_received_global",
                                     {"user": self.username, "envoi_id": envoi_id if 'envoi_id' in locals() else "unknown"})

            QMessageBox.critical(self, "Erreur Critique",
                               "Erreur technique lors de la réception. Les logs détaillés ont été enregistrés.")

            # Tentative de maintien cohérence interface
            try:
                self._refresh_stats()
            except:
                pass  # Silencieux en dernier recours

    def _safe_float(self, value, default=0.0):
        """Conversion sécurisée vers float"""
        try:
            if value is None or value == "":
                return default
            return float(value)
        except (ValueError, TypeError):
            return default

    def _column_exists(self, column_name):
        """Vérifie si une colonne existe dans le schéma actuel"""
        try:
            # Méthode simple : tenter une requête test via data layer
            if hasattr(self._data_layer, 'get_all_envois'):
                _, headers = self._data_layer.get_all_envois()
                # Chercher dans les headers ou mapping connu
                return column_name in str(headers).lower()
        except:
            pass
        # Par défaut, assumer que la colonne existe
        return True

    def _refresh_table(self):
        """Rafraîchit le tableau principal avec préservation de la sélection"""
        try:
            # Garde-fou : vérifier que la table existe
            if not hasattr(self, 'table') or not self.table:
                return
            # Sauvegarder la sélection actuelle (ID de l'envoi sélectionné)
            selected_envoi_id = None
            current_row = self.table.currentRow()
            if current_row >= 0 and current_row < self.table.rowCount():
                # Récupérer l'ID de l'envoi depuis la colonne cachée (colonne 0)
                id_item = self.table.item(current_row, 0)
                if id_item:
                    selected_envoi_id = id_item.text()

            # Rafraîchir le contenu du tableau
            self._populate_list()

            # Re-appliquer les couleurs de statut à toutes les lignes
            for row in range(self.table.rowCount()):
                self.apply_status_colors(row)

            # Restaurer la sélection si possible
            if selected_envoi_id:
                for row in range(self.table.rowCount()):
                    id_item = self.table.item(row, 0)
                    if id_item and id_item.text() == selected_envoi_id:
                        self.table.setCurrentCell(row, self.table.currentColumn())
                        break

            self._refresh_dashboard()
        except Exception as e:
            from logging_config import get_app_logger
            logger = get_app_logger()
            logger.error(f"Erreur rafraîchissement tableau: {e}")

    def _refresh_table_with_selection(self, target_envoi_id):
        """Rafraîchit le tableau en préservant la sélection spécifique"""
        try:
            from logging_config import get_app_logger
            logger = get_app_logger()

            # Rafraîchir le contenu du tableau
            self._populate_list()

            # Re-appliquer les couleurs de statut à toutes les lignes
            for row in range(self.table.rowCount()):
                self.apply_status_colors(row)

            # Rechercher et sélectionner la ligne correspondant à target_envoi_id
            selection_restored = False
            if target_envoi_id:
                for row in range(self.table.rowCount()):
                    id_item = self.table.item(row, 0)  # Colonne ID (cachée)
                    if id_item and id_item.text().strip() == target_envoi_id:
                        # Sélectionner la ligne complète et la rendre visible
                        self.table.selectRow(row)
                        self.table.scrollToItem(id_item, QAbstractItemView.EnsureVisible)
                        selection_restored = True
                        logger.info(f"Sélection restaurée pour envoi {target_envoi_id} à la ligne {row}")
                        break

            if not selection_restored and target_envoi_id:
                logger.warning(f"Impossible de restaurer la sélection pour l'envoi {target_envoi_id}")

            self._refresh_dashboard()

        except Exception as e:
            from logging_config import get_app_logger, log_exception_with_context
            logger = get_app_logger()
            log_exception_with_context(logger, e, "refresh_table_with_selection",
                                     {"target_envoi_id": target_envoi_id})
            # Fallback vers rafraîchissement simple
            self._refresh_table()

    def _filter_rows(self, rows, headers):
        """Filtre les lignes selon les critères de recherche et de filtrage actuels"""
        idx = self._idx(headers)
        term = self.search.text().lower().strip() if hasattr(self, "search") else ""
        filt = self.filter_statut.currentText()
        mode_sel = self.filter_mode.currentText()
        transp_sel = self.filter_transp.currentText()

        filtered_rows = []

        for r in rows:
            # Calculer le statut officiel pour le filtrage
            official_status = self._calculate_official_status(r, idx)
            ok = filt == "Tous" or official_status == filt

            if ok and term:
                ok = term in " ".join([str(x) for x in r]).lower()

            if ok and mode_sel != "Tous":
                ok = (
                    str(safe_get_column(r, idx, "mode", "")).strip().lower()
                    == mode_sel.lower()
                )

            if ok and transp_sel != "Tous":
                ok = (
                    str(safe_get_column(r, idx, "transp", "")).strip().lower()
                    == transp_sel.lower()
                )

            if ok:
                filtered_rows.append(r)

        return filtered_rows

    def _period_days(self):
        """Retourne le nombre de jours pour les statistiques de période (défaut: 30 jours)"""
        return 30

    def _show_deletion_error(self, error_msg, envoi_id, envoi_label):
        """Affiche une erreur de suppression centralisée avec option 'Voir logs'"""
        from PyQt5.QtWidgets import QPushButton
        from logging_config import get_app_logger

        logger = get_app_logger()
        logger.error(f"Erreur suppression envoi {envoi_id} ({envoi_label}): {error_msg}")

        msgBox = QMessageBox(self)
        msgBox.setIcon(QMessageBox.Critical)
        msgBox.setWindowTitle("Erreur de suppression")
        msgBox.setText(f"Impossible de supprimer l'envoi {envoi_label}")
        msgBox.setDetailedText(f"Détails techniques:\nID: {envoi_id}\nErreur: {error_msg}")

        # Bouton par défaut
        msgBox.addButton(QMessageBox.Ok)

        # Bouton "Voir logs"
        view_logs_btn = msgBox.addButton("Voir les logs", QMessageBox.ActionRole)

        msgBox.exec_()

        # Si l'utilisateur clique sur "Voir logs", ouvrir le fichier de log
        if msgBox.clickedButton() == view_logs_btn:
            self._open_log_file()

    def _open_log_file(self):
        """Ouvre le fichier de logs dans l'explorateur"""
        import os
        import subprocess
        from pathlib import Path

        try:
            # Chemin vers le fichier de logs
            log_file = Path("logs") / "app.log"
            if log_file.exists():
                if os.name == 'nt':  # Windows
                    subprocess.run(['notepad.exe', str(log_file)])
                else:  # Unix/Mac
                    subprocess.run(['open', str(log_file)] if sys.platform == 'darwin' else ['xdg-open', str(log_file)])
            else:
                QMessageBox.information(self, "Logs", f"Fichier de logs non trouvé: {log_file}")
        except Exception as e:
            QMessageBox.warning(self, "Erreur", f"Impossible d'ouvrir les logs: {e}")

    def _delete_envoi(self):





        row = self.table.currentRow()





        if row < 0:





            QMessageBox.information(self, "Sélection", "Choisis une ligne.")





            return





        envoi_id = self.table.item(row, 0).text()





        # Use the user-facing Référence in confirmation dialogs instead of





        # the internal id so users don't interact with server UUIDs.





        try:





            # attempt to find the Référence column (usually at index 2)





            ref = None





            for c in range(self.table.columnCount()):





                hdr = self.table.horizontalHeaderItem(c)





                if hdr and (


                    hdr.text().lower().startswith("référence")


                    or "reference" in hdr.text().lower()


                ):





                    it = self.table.item(row, c)





                    if it:





                        ref = it.text()





                        break





            label = ref or envoi_id





        except Exception:





            label = envoi_id





        if (


            QMessageBox.question(self, "Confirmer", f"Supprimer {label} ?")


            != QMessageBox.Yes


        ):





            return





        # Permission: only admin (1) can delete envois





        if int(self.user_level or 0) != 1:





            QMessageBox.warning(


                self, "Permission", "Seul l'administrateur peut supprimer un envoi."


            )





            return





        # Utilisation de la nouvelle méthode sécurisée delete_envoi_safe
        success, error = self._data_layer.delete_envoi_safe(envoi_id, soft=True)

        if not success:
            self._show_deletion_error(error, envoi_id, label)





        self._populate_list()





        self._refresh_stats()





        self._refresh_dashboard()





        self._set_dirty(True)





    def _export_csv(self):





        # Permission: only admin (1) and direction (2) may export reports





        if int(self.user_level or 0) not in (1, 2):





            QMessageBox.warning(


                self, "Permission", "Tu n'as pas les droits pour exporter des rapports."


            )





            return





        path, _ = QFileDialog.getSaveFileName(


            self, "Exporter CSV", "envois.csv", "CSV (*.csv)"


        )





        if not path:





            return





        rows, headers = self._data_layer.get_all_envois()





        try:





            # Remove the ID column from exports (first column)





            if headers and len(headers) > 0:





                headers_out = headers[1:]





                rows_out = [r[1:] for r in rows]





            else:





                headers_out = headers





                rows_out = rows





            with open(path, "w", newline="", encoding="utf-8") as f:





                wr = csv.writer(f)





                wr.writerow(headers_out)





                [wr.writerow(r) for r in rows_out]





            QMessageBox.information(self, "OK", f"Exporté vers:\n{path}")





        except Exception as e:





            QMessageBox.critical(self, "Erreur", str(e))





    def _export_pdf(self):





        # Permission: only admin (1) and direction (2) may export reports





        if int(self.user_level or 0) not in (1, 2):





            QMessageBox.warning(


                self, "Permission", "Tu n'as pas les droits pour exporter des rapports."


            )





            return





        path, _ = QFileDialog.getSaveFileName(


            self, "Exporter PDF", "envois.pdf", "PDF (*.pdf)"


        )





        if not path:





            return





        rows, headers = self._data_layer.get_all_envois()





        try:





            # Remove ID column from PDF export as well





            if headers and len(headers) > 0:





                headers_out = headers[1:]





                rows_out = [r[1:] for r in rows]





            else:





                headers_out = headers





                rows_out = rows





            doc = SimpleDocTemplate(path, pagesize=letter)





            story = [Spacer(1, 12)]





            data = [headers_out] + rows_out





            table = Table(data)





            table.setStyle(


                TableStyle(


                    [


                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2563FF")),


                        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),


                        ("ALIGN", (0, 0), (-1, -1), "CENTER"),


                        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),


                        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E7ECF3")),


                    ]


                )


            )





            story.append(table)





            doc.build(story)





            QMessageBox.information(self, "OK", f"PDF exporté:\n{path}")





        except Exception as e:





            QMessageBox.critical(self, "Erreur", str(e))





    def _check_late(self):





        rows, headers = self._data_layer.get_all_envois()





        idx = self._idx(headers)





        late = []





        # identify reference column for user-friendly listing





        ref_idx = None





        try:





            for i, h in enumerate(headers):





                if h and (


                    h.lower().startswith("référence") or "reference" in h.lower()


                ):





                    ref_idx = i





                    break





        except Exception:





            ref_idx = None





        for r in rows:





            if (


                is_overdue(r[idx["date_envoi"]], r[idx["date_prev"]])


                and str(r[idx["statut"]]).lower() != "clôturé"


            ):





                if ref_idx is not None:





                    late.append(str(r[ref_idx] or r[idx["id"]]))





                else:





                    late.append(r[idx["id"]])





        if late:





            QMessageBox.warning(


                self,


                "En retard",


                f"Les envois suivants sont en retard :\n\n{', '.join(late)}",


            )





    def _daily_cost(self, rows, headers, days):





        try:





            i_date = headers.index("Date d'envoi")





        except ValueError:





            i_date = 6





        try:





            i_cost = headers.index("Coût transport")





        except ValueError:





            i_cost = 20





        today = datetime.now().date()





        start = today - timedelta(days=days - 1)





        bucket = {(start + timedelta(days=i)): 0.0 for i in range(days)}





        for r in rows:





            try:





                dt = _parse_dt(r[i_date])





                d = dt.date() if dt else None





                if d and start <= d <= today:





                    bucket[d] += to_float(r[i_cost], 0.0)





            except Exception:





                pass





        labels = [(start + timedelta(days=i)).strftime("%d/%m") for i in range(days)]





        values = [bucket[start + timedelta(days=i)] for i in range(days)]





        return labels, values





    def _sma(self, data, w=7):





        if not data:





            return data





        out = []





        for i in range(len(data)):





            a = max(0, i - w + 1)





            chunk = data[a : i + 1]





            out.append(sum(chunk) / len(chunk))





        return out





    def _build_stats(self):





        root = QVBoxLayout(self.tab_stats)





        root.setContentsMargins(18, 12, 18, 18)





        root.setSpacing(12)





        fcard = self._card()





        root.addWidget(fcard)





        fl = QHBoxLayout(fcard)





        fl.setContentsMargins(12, 12, 12, 12)





        self.s_mode = QComboBox()





        self.s_mode.addItems(["Tous", "Route", "Mer", "Air", "Rail", "Autre"])





        self.s_transp = QComboBox()





        self.s_transp.addItem("Tous")





        self.periode = QComboBox()





        self.periode.addItems(["7 j", "30 j", "90 j", "12 mois"])





        self.periode.setCurrentText("30 j")





        self.ed_alert = QLineEdit(str(int(DEFAULT_ALERT_COST_PER_KG)))





        self.ed_alert.setFixedWidth(100)





        b = self._primary_btn("Appliquer")





        b.clicked.connect(self._apply_stats_filters)





        export_btn = self._primary_btn("Export Excel")





        export_btn.clicked.connect(self._export_excel)





        # expose for permission control





        self.btn_export_excel = export_btn





        fl.addWidget(QLabel("Mode :"))





        fl.addWidget(self.s_mode)





        fl.addWidget(QLabel("Transporteur :"))





        fl.addWidget(self.s_transp, 2)





        fl.addWidget(QLabel("Période :"))





        fl.addWidget(self.periode)





        fl.addStretch(1)





        fl.addWidget(QLabel("Seuil coût/kg :"))





        fl.addWidget(self.ed_alert)





        fl.addWidget(b)





        fl.addWidget(export_btn)





        k = QHBoxLayout()





        root.addLayout(k)





        self.tC, self.tV = self._kpi_card("Total", "#CBD5E1")





        self.eC, self.eV = self._kpi_card("En cours", "#60A5FA")





        self.cC, self.cV = self._kpi_card("Clôturés", "#22C55E")





        self.lC, self.lV = self._kpi_card("En retard", "#EF4444")





        self.aC, self.aV = self._kpi_card("Action requise", "#F59E0B")





        self.coC, self.coV = self._kpi_card("Coût total (période)", "#7C3AED")





        self.avgKgC, self.avgKgV = self._kpi_card("Coût moyen / kg", "#0EA5E9")





        self.cpU_C, self.cpU_V = self._kpi_card("Coût / unité", "#10B981")





        for x in (


            self.tC,


            self.eC,


            self.cC,


            self.lC,


            self.aC,


            self.coC,


            self.avgKgC,


            self.cpU_C,


        ):





            k.addWidget(x)





        body = QHBoxLayout()





        root.addLayout(body, 1)





        left = QVBoxLayout()





        body.addLayout(left, 3)





        card1 = self._card()





        left.addWidget(card1, 1)





        v1 = QVBoxLayout(card1)





        v1.setContentsMargins(14, 14, 14, 14)





        v1.addWidget(QLabel("<b>Expéditions par jour</b>"))





        self.figL = plt.figure(figsize=(7.2, 3.2), facecolor="#FFFFFF")





        self.canL = FigureCanvas(self.figL)





        v1.addWidget(self.canL, 1)





        card2 = self._card()





        left.addWidget(card2, 1)





        v2 = QVBoxLayout(card2)





        v2.setContentsMargins(14, 14, 14, 14)





        v2.addWidget(QLabel("<b>Coût total par jour</b>"))





        self.figCost = plt.figure(figsize=(7.2, 3.2), facecolor="#FFFFFF")





        self.canCost = FigureCanvas(self.figCost)





        v2.addWidget(self.canCost, 1)





        # Right column: single pie chart (Répartition du coût total (période filtrée))





        right = QVBoxLayout()





        body.addLayout(right, 2)





        pieC = self._card()





        right.addWidget(pieC)





        vP = QVBoxLayout(pieC)





        vP.setContentsMargins(14, 14, 6, 6)





        vP.addWidget(QLabel("<b>Répartition du coût total (période filtrée)</b>"))





        self.figP = plt.figure(figsize=(4, 4), facecolor="#FFFFFF")





        self.canP = FigureCanvas(self.figP)





        vP.addWidget(self.canP, 1)





        # store last wedges for hover handling





        self._pie_wedges = []





        self._pie_labels = []





        self._pie_values = []





        self._pie_total = 0.0





        # connect hover event





        try:





            self.figP.canvas.mpl_connect("motion_notify_event", self._on_pie_hover)





        except Exception:





            pass





        recap_wrap = self._card()





        right.addWidget(recap_wrap)





        vr = QVBoxLayout(recap_wrap)





        vr.setContentsMargins(14, 14, 14, 14)





        vr.setSpacing(10)





        vr.addWidget(QLabel("<b>Récapitulatif coût</b>"))





        labg = QHBoxLayout()





        vr.addLayout(labg)





        labg.addWidget(QLabel("Par semaine (ISO)"))





        labg.addStretch(1)





        self.tbl_week = QTableWidget()





        self.tbl_week.setColumnCount(5)





        self.tbl_week.setHorizontalHeaderLabels(


            ["Période", "Expéditions", "Coût total", "Poids total (kg)", "Coût/kg"]


        )





        self.tbl_week.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)





        vr.addWidget(self.tbl_week, 1)





        labm = QHBoxLayout()





        vr.addLayout(labm)





        labm.addWidget(QLabel("Par mois"))





        labm.addStretch(1)





        self.tbl_month = QTableWidget()





        self.tbl_month.setColumnCount(5)





        self.tbl_month.setHorizontalHeaderLabels(


            ["Période", "Expéditions", "Coût total", "Poids total (kg)", "Coût/kg"]


        )





        self.tbl_month.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)





        vr.addWidget(self.tbl_month, 1)





    def _apply_stats_filters(self):





        try:





            self.alert_cost_per_kg = float(self.ed_alert.text().replace(",", "."))





        except Exception:





            self.alert_cost_per_kg = DEFAULT_ALERT_COST_PER_KG





            self.ed_alert.setText(str(int(DEFAULT_ALERT_COST_PER_KG)))





        self._refresh_stats()





        self._populate_list()





    def _refresh_stats(self):
        """Rafraîchit les statistiques avec garde-fous contre les données vides"""
        try:
            # Garde-fou : vérifier l'existence de la couche de données
            if not hasattr(self, '_data_layer') or not self._data_layer:
                return

            # Garde-fou : protéger l'appel get_all_envois et vérifier les données
            try:
                rows, headers = self._data_layer.get_all_envois()
            except Exception as e:
                logger.error(f"Erreur lors de la récupération des données: {e}")
                return

            # Garde-fou : vérifier que nous avons des données valides
            if not rows or not headers:
                # Réinitialiser les statistiques à zéro en cas de données vides
                self.tV.setText("0")
                self.eV.setText("0")
                self.cV.setText("0")
                self.aV.setText("0")
                self.lV.setText("0")
                return

            # Garde-fou : protéger le mapping des colonnes
            try:
                idx = self._idx(headers)
            except Exception as e:
                logger.error(f"Erreur lors du mapping des colonnes: {e}")
                return
        except Exception as e:
            logger.error(f"Erreur lors du mapping des colonnes: {e}")
            return





        transports = sorted(


            {


                str(r[idx["transp"]]).strip()


                for r in rows


                if str(r[idx["transp"]]).strip()


            }


        )





        cur = self.s_transp.currentText() if self.s_transp.count() > 0 else "Tous"





        self.s_transp.clear()





        self.s_transp.addItem("Tous")





        [self.s_transp.addItem(t) for t in transports]





        if cur in transports or cur == "Tous":





            self.s_transp.setCurrentText(cur)





        frows = self._filter_rows(rows, headers)





        total = len(frows)





        clos = sum(


            1 for r in frows if str(r[idx["statut"]]).strip().lower() == "clôturé"


        )





        action = sum(


            1 for r in frows if "action" in str(r[idx["statut"]]).strip().lower()


        )





        late = sum(


            1


            for r in frows


            if is_overdue(r[idx["date_envoi"]], r[idx["date_prev"]])


            and str(r[idx["statut"]]).lower() != "clôturé"


        )





        encours = total - clos





        self.tV.setText(str(total))





        self.eV.setText(str(encours))





        self.cV.setText(str(clos))





        self.lV.setText(str(late))





        self.aV.setText(str(action))





        total_cost = sum(to_float(r[idx["cout"]], 0.0) for r in frows)





        total_weight = sum(to_float(r[idx["poids"]], 0.0) for r in frows)





        total_units = 0





        for r in frows:





            qrec = safe_int(r[idx["qrec"]], 0)





            qprev = safe_int(r[idx["qprev"]], 0)





            total_units += qrec if qrec > 0 else qprev





        # Format KPIs: two decimals, show — when division impossible





        self.coV.setText(format_currency_two(total_cost))





        if total_weight <= 0:





            self.avgKgV.setText("—")





        else:





            self.avgKgV.setText(format_currency_two(total_cost / total_weight))





        if total_units <= 0:





            self.cpU_V.setText("—")





        else:





            self.cpU_V.setText(format_currency_two(total_cost / total_units))





        days = self._period_days()





        _, values = self._daily_count(frows, headers, days)





        sma = self._sma(values, 7)





        self.figL.clear()





        ax = self.figL.add_subplot(111)





        ax.plot(


            values,


            linewidth=2.2,


            color="#2563FF",


            marker="o",


            markersize=5,


        )





        ax.fill_between(range(len(values)), values, color="#2563FF", alpha=0.10)





        ax.plot(range(len(sma)), sma, linewidth=2.2, color="#06A77D")





        ax.grid(axis="y", color="#EEF2F8")





        ax.set_facecolor("#FFFFFF")





        self.figL.patch.set_facecolor("#FFFFFF")





        self.canL.draw()





        _, valuesC = self._daily_cost(frows, headers, days)





        smaC = self._sma(valuesC, 7)





        self.figCost.clear()





        ac = self.figCost.add_subplot(111)





        ac.plot(range(len(valuesC)), valuesC, linewidth=2.2, color="#7C3AED")





        ac.fill_between(range(len(valuesC)), valuesC, color="#7C3AED", alpha=0.10)





        ac.plot(range(len(smaC)), smaC, linewidth=2.2, color="#9333EA")





        ac.grid(axis="y", color="#EEF2F8")





        ac.set_facecolor("#FFFFFF")





        self.figCost.patch.set_facecolor("#FFFFFF")





        self.canCost.draw()





        # Build data for status pie: count shipments in three exclusive categories





        try:





            try:





                idx_date_prev = headers.index("Date prévue")





            except ValueError:





                idx_date_prev = 16





            try:





                idx_date_recep = headers.index("Date de réception")





            except ValueError:





                idx_date_recep = 13





            try:





                idx_statut = headers.index("Statut")





            except ValueError:





                idx_statut = 7





            status_counts = {"À temps": 0, "En retard": 0, "En attente": 0}





            now_utc = datetime.now(timezone.utc)





            for r in frows:





                try:





                    date_prev = _parse_dt(r[idx_date_prev])





                    date_recep = _parse_dt(r[idx_date_recep])





                    if date_prev and date_prev.tzinfo is None:





                        date_prev = date_prev.replace(tzinfo=timezone.utc)





                    if date_recep and date_recep.tzinfo is None:





                        date_recep = date_recep.replace(tzinfo=timezone.utc)





                    if date_recep:





                        if date_prev and date_recep <= date_prev:





                            status_counts["À temps"] += 1





                        else:





                            status_counts["En retard"] += 1





                    else:





                        if date_prev and now_utc > date_prev:





                            status_counts["En retard"] += 1





                        else:





                            status_counts["En attente"] += 1





                except Exception:





                    try:





                        st = str(r[idx_statut]).lower()





                        if "clôt" in st or "clos" in st:





                            status_counts["À temps"] += 1





                        elif "ret" in st:





                            status_counts["En retard"] += 1





                        else:





                            status_counts["En attente"] += 1





                    except Exception:





                        pass





            self._render_status_bar_chart(status_counts)





        except Exception:





            try:





                self.figP.clear()





                ap = self.figP.add_subplot(111)





                ap.text(


                    0.5,


                    0.5,


                    "Aucune donnée pour les filtres courants",


                    ha="center",


                    va="center",


                    color="#94A3B8",


                )





                ap.axis("off")





                self.canP.draw()





            except Exception:





                pass





        # Top transporteurs chart removed (merged into pie). No further drawing here.





        try:





            self.canB.draw()





        except Exception:





            pass





        self._fill_recap_tables(frows, headers)





    def _draw_pie(self, cost_by_mode: dict):





        try:





            self.figP.clear()





            fig = self.figP





            fig.patch.set_facecolor("white")





            ax = fig.add_subplot(111)





            ax.set_facecolor("white")





            ax.axis("off")





            # Prepare items: filter zeros and NaN





            items = [


                (str(k), float(v))


                for k, v in cost_by_mode.items()


                if to_float(v, 0.0) > 0


            ]





            total = sum(v for _, v in items)





            if total <= 0 or not items:





                ax.text(


                    0.5,


                    0.5,


                    "Aucune donnée pour les filtres courants.",


                    ha="center",


                    va="center",


                    color="#94A3B8",


                )





                self.canP.draw()





                self._pie_wedges = []





                self._pie_labels = []





                self._pie_values = []





                self._pie_total = 0.0





                return





            # sort descending





            items.sort(key=lambda x: x[1], reverse=True)





            # group very small slices (<3%) and limit to max 8 categories





            max_cats = 8





            grouped = []





            others_total = 0.0





            for i, (k, v) in enumerate(items):





                pct = v / total * 100.0





                if (i >= max_cats) or (pct < 3.0 and i >= (max_cats - 1)):





                    others_total += v





                else:





                    grouped.append((k, v))





            if others_total > 0:





                grouped.append(("Autres", others_total))





            labels = [g[0] for g in grouped]





            vals = [g[1] for g in grouped]





            total2 = sum(vals)





            # palette: vibrant, at most 12 colors from tab20





            cmap = plt.get_cmap("tab20")





            colors = [cmap(i % 20) for i in range(len(vals))]





            # explode for slight 3D feel





            explode = [0.06] * len(vals)





            # Draw a subtle shadow by drawing a slightly bigger, darker pie underneath





            def darken(c, factor=0.75):





                try:





                    return (


                        max(0, c[0] * factor),


                        max(0, c[1] * factor),


                        max(0, c[2] * factor),


                        c[3] if len(c) > 3 else 1.0,


                    )





                except Exception:





                    return c





            dark_colors = [darken(c) for c in colors]





            # shadow layer (offset center slightly down)





            try:





                ax.pie(


                    vals,


                    colors=dark_colors,


                    radius=1.05,


                    center=(0, -0.02),


                    startangle=90,


                    wedgeprops=dict(width=1.0, edgecolor="white"),


                )





            except Exception:





                pass





            # main pie





            wedges, texts = ax.pie(


                vals,


                colors=colors,


                startangle=90,


                explode=explode,


                labels=None,


                labeldistance=1.08,


                wedgeprops=dict(width=1.0, edgecolor="white"),


            )





            # Build labels with percent formatted per rules





            labels_out = []





            for v, lab in zip(vals, labels):





                pct = (v / total2) * 100.0 if total2 > 0 else 0.0





                if pct < 10:





                    pct_str = f"{pct:.2f} %"





                else:





                    pct_str = f"{pct:.1f} %"





                labels_out.append(f"{lab} – {pct_str}")





            # Place labels with leader lines and color them to match segments





            kw = dict(arrowprops=dict(arrowstyle="-", linewidth=0.6, color="#888888"))





            for w, lbl, col in zip(wedges, labels_out, colors):





                ang = (w.theta2 + w.theta1) / 2.0





                x = 1.1 * np.cos(np.deg2rad(ang))





                y = 1.1 * np.sin(np.deg2rad(ang))





                ha = "left" if x >= 0 else "right"





                ax.text(


                    x, y, lbl, ha=ha, va="center", fontsize=9, color=col, weight="bold"


                )





                # leader line





                ax.annotate(


                    "",


                    xy=(0.9 * np.cos(np.deg2rad(ang)), 0.9 * np.sin(np.deg2rad(ang))),


                    xytext=(x, y),


                    **kw,


                )





            ax.set_aspect("equal")





            self._pie_wedges = wedges





            # store meta for tooltip





            self._pie_labels = labels





            self._pie_values = vals





            self._pie_total = total2





            fig.patch.set_facecolor("white")





            ax.set_facecolor("white")





            self.canP.draw()





        except Exception:





            try:





                self.figP.clear()





                ax = self.figP.add_subplot(111)





                ax.text(


                    0.5,


                    0.5,


                    "Aucune donnée pour les filtres courants.",


                    ha="center",


                    va="center",


                    color="#94A3B8",


                )





                ax.axis("off")





                self.canP.draw()





            except Exception:





                pass





    def _on_pie_hover(self, event):





        try:





            # If a bar chart is drawn, handle bar hover tooltips first





            if getattr(self, "_bar_patches", None):





                try:





                    for i, rect in enumerate(self._bar_patches):





                        contains, _ = rect.contains(event)





                        if contains:





                            label = (


                                getattr(self, "_bar_labels", [])[i]


                                if getattr(self, "_bar_labels", None)


                                else "Statut"


                            )





                            count = (


                                getattr(self, "_bar_counts", [])[i]


                                if getattr(self, "_bar_counts", None)


                                else 0


                            )





                            txt = f"{label} — {int(count)} expéditions"





                            try:





                                from PyQt5.QtWidgets import QToolTip





                                QToolTip.showText(


                                    self.canP.mapToGlobal(self.canP.cursor().pos()), txt


                                )





                            except Exception:





                                pass





                            return





                except Exception:





                    pass





            if not getattr(self, "_pie_wedges", None):





                return





            for i, w in enumerate(self._pie_wedges):





                contains, _ = w.contains(event)





                if contains:





                    label = self._pie_labels[i]





                    val = self._pie_values[i]





                    part = (val / self._pie_total * 100) if self._pie_total > 0 else 0





                    # If status pie, show count and percent, else show value





                    if label in ("À temps", "En retard", "En attente"):





                        txt = f"Statut : {label} | Nombre : {int(val)} | Part : {part:.1f}%"





                    else:





                        try:





                            txt = f"Mode : {label} | Coût : {format_currency_two(val)} | Part : {part:.1f}%"





                        except Exception:





                            txt = f"{label} : {val} ({part:.1f}%)"





                    try:





                        from PyQt5.QtWidgets import QToolTip





                        QToolTip.showText(


                            self.canP.mapToGlobal(self.canP.cursor().pos()), txt


                        )





                    except Exception:





                        pass





                    return





            try:





                from PyQt5.QtWidgets import QToolTip





                QToolTip.hideText()





            except Exception:





                pass





        except Exception:





            pass





    def _render_status_bar_chart(self, status_counts: dict):


        """Render a simple vertical bar chart for statuses into the existing right card (self.figP/self.canP).





        status_counts expects keys: "À temps", "En retard", "En attente" with integer counts.





        """





        try:





            self.figP.clear()





            fig = self.figP





            fig.patch.set_facecolor("white")





            ax = fig.add_subplot(111)





            ax.set_facecolor("white")





            # no spines or extra frames





            for spine in ax.spines.values():





                spine.set_visible(False)





            labels_order = ["À temps", "En retard", "En attente"]





            counts = [int(status_counts.get(k, 0)) for k in labels_order]





            total = sum(counts)





            if total == 0:





                ax.text(


                    0.5,


                    0.5,


                    "Aucune donnée pour les filtres courants.",


                    ha="center",


                    va="center",


                    color="#94A3B8",


                )





                ax.set_xticks([])





                ax.set_yticks([])





                self.canP.draw()





                self._bar_patches = []





                return





            # retrieve colors used by KPI/status elsewhere to stay consistent





            # En temps (green) = #22C55E used for 'Clôturés' badge background; En retard = #EF4444; En attente/action = #F59E0B





            colors_map = {


                "À temps": "#22C55E",


                "En retard": "#EF4444",


                "En attente": "#F59E0B",


            }





            colors = [colors_map.get(label, "#888888") for label in labels_order]





            x = range(len(labels_order))





            bars = ax.bar(x, counts, color=colors, width=0.6)





            # value labels above bars





            for rect, val in zip(bars, counts):





                h = rect.get_height()





                ax.text(


                    rect.get_x() + rect.get_width() / 2.0,


                    h + max(1, total * 0.02),


                    str(val),


                    ha="center",


                    va="bottom",


                    fontsize=10,


                    fontweight="bold",


                )





            ax.set_xticks(list(x))





            ax.set_xticklabels(labels_order, fontsize=10)





            ax.set_ylim(0, max(max(counts) * 1.15, 1))





            ax.yaxis.set_visible(True)





            ax.grid(False)





            ax.set_axisbelow(True)





            self._bar_patches = bars





            # store meta for tooltip





            self._bar_labels = labels_order





            self._bar_counts = counts





            self.canP.draw()





        except Exception:





            try:





                self.figP.clear()





                ax = self.figP.add_subplot(111)





                ax.text(


                    0.5,


                    0.5,


                    "Aucune donnée pour les filtres courants",


                    ha="center",


                    va="center",


                    color="#94A3B8",


                )





                ax.axis("off")





                self.canP.draw()





            except Exception:





                pass





    def _week_key(self, d: date):





        iso_year, iso_week, _ = d.isocalendar()





        return f"{iso_year}-W{iso_week:02d}"





    def _month_key(self, d: date):





        return d.strftime("%Y-%m")





    def _fill_recap_tables(self, rows, headers):





        try:





            i_date = headers.index("Date d'envoi")





        except ValueError:





            i_date = 6





        try:





            i_cost = headers.index("Coût transport")





        except ValueError:





            i_cost = 20





        try:





            i_weight = headers.index("Poids (kg)")





        except ValueError:





            i_weight = 17





        week_b = {}





        month_b = {}





        for r in rows:





            try:





                dt = _parse_dt(r[i_date])





                d = dt.date() if dt else None





            except Exception:





                continue





            wk = self._week_key(d)





            mo = self._month_key(d)





            cost = to_float(r[i_cost], 0.0)





            w = to_float(r[i_weight], 0.0)





            if wk not in week_b:





                week_b[wk] = {"count": 0, "cost": 0.0, "w": 0.0}





            if mo not in month_b:





                month_b[mo] = {"count": 0, "cost": 0.0, "w": 0.0}





            week_b[wk]["count"] += 1





            week_b[wk]["cost"] += cost





            week_b[wk]["w"] += w





            month_b[mo]["count"] += 1





            month_b[mo]["cost"] += cost





            month_b[mo]["w"] += w





        wk_keys = sorted(week_b.keys())





        self.tbl_week.setRowCount(len(wk_keys))





        for i, k in enumerate(wk_keys):





            c = week_b[k]





            cost_per_kg = (c["cost"] / c["w"]) if c["w"] > 0 else 0.0





            vals = [


                k,


                str(c["count"]),


                fmt_money(c["cost"]),


                f"{c['w']:,.1f}".replace(",", " "),


                fmt_money(cost_per_kg) + "/kg" if c["w"] > 0 else "—",


            ]





            for j, val in enumerate(vals):





                it = QTableWidgetItem(val)





                it.setFlags(it.flags() ^ Qt.ItemIsEditable)





                self.tbl_week.setItem(i, j, it)





        mo_keys = sorted(month_b.keys())





        self.tbl_month.setRowCount(len(mo_keys))





        for i, k in enumerate(mo_keys):





            c = month_b[k]





            cost_per_kg = (c["cost"] / c["w"]) if c["w"] > 0 else 0.0





            vals = [


                k,


                str(c["count"]),


                fmt_money(c["cost"]),


                f"{c['w']:,.1f}".replace(",", " "),


                fmt_money(cost_per_kg) + "/kg" if c["w"] > 0 else "—",


            ]





            for j, val in enumerate(vals):





                it = QTableWidgetItem(val)





                it.setFlags(it.flags() ^ Qt.ItemIsEditable)





                self.tbl_month.setItem(i, j, it)





    def _export_excel(self):





        # Permission: only admin (1) and direction (2) may export reports





        if int(self.user_level or 0) not in (1, 2):





            QMessageBox.warning(


                self, "Permission", "Tu n'as pas les droits pour exporter des rapports."


            )





            return





        if not HAS_XLSX:





            QMessageBox.warning(


                self,


                "Dépendance manquante",


                "Le module 'xlsxwriter' n'est pas installé.\nInstalle-le avec :\n\npip install xlsxwriter",


            )





            return





        path, _ = QFileDialog.getSaveFileName(


            self, "Exporter Excel", "logistique.xlsx", "Excel (*.xlsx)"


        )





        if not path:





            return





        rows, headers = self._data_layer.get_all_envois()





        frows = self._filter_rows(rows, headers)





        days = self._period_days()





        _, day_values = self._daily_count(frows, headers, days)





        _, day_costs = self._daily_cost(frows, headers, days)





        try:





            i_date = headers.index("Date d'envoi")





        except ValueError:





            i_date = 6





        try:





            i_cost = headers.index("Coût transport")





        except ValueError:





            i_cost = 20





        try:





            i_weight = headers.index("Poids (kg)")





        except ValueError:





            i_weight = 17





        week_b = {}





        month_b = {}





        for r in frows:





            try:





                dt = _parse_dt(r[i_date])





                d = dt.date() if dt else None





            except Exception:





                continue





            wk = self._week_key(d)





            mo = self._month_key(d)





            cost = to_float(r[i_cost], 0.0)





            w = to_float(r[i_weight], 0.0)





            if wk not in week_b:





                week_b[wk] = {"count": 0, "cost": 0.0, "w": 0.0}





            if mo not in month_b:





                month_b[mo] = {"count": 0, "cost": 0.0, "w": 0.0}





            week_b[wk]["count"] += 1





            week_b[wk]["cost"] += cost





            week_b[wk]["w"] += w





            month_b[mo]["count"] += 1





            month_b[mo]["cost"] += cost





            month_b[mo]["w"] += w





        try:





            wb = xlsxwriter.Workbook(path)





            fmt_head = wb.add_format(


                {


                    "bold": True,


                    "bg_color": "#2563FF",


                    "font_color": "#FFFFFF",


                    "align": "center",


                }


            )





            fmt_moneyf = wb.add_format({"num_format": "#,##0"})





            fmt_center = wb.add_format({"align": "center"})





            fmt_kg = wb.add_format({"num_format": "#,##0.0"})





            ws1 = wb.add_worksheet("Suivi")





            for j, h in enumerate(headers):





                ws1.write(0, j, h, fmt_head)





            for i, r in enumerate(rows, start=1):





                for j, val in enumerate(r):





                    if j == headers.index("Coût transport"):





                        ws1.write_number(i, j, to_float(val, 0.0), fmt_moneyf)





                    elif j == headers.index("Poids (kg)"):





                        ws1.write_number(i, j, to_float(val, 0.0), fmt_kg)





                    else:





                        ws1.write(i, j, val)





            ws1.autofilter(0, 0, max(1, len(rows)), len(headers) - 1)





            ws1.freeze_panes(1, 0)





            ws2 = wb.add_worksheet("Jour")





            ws2.write(0, 0, "Index", fmt_head)





            ws2.write(0, 1, "Expéditions", fmt_head)





            ws2.write(0, 2, "Coût total", fmt_head)





            for i, val in enumerate(day_values, start=1):





                ws2.write_number(i, 1, val, fmt_center)





                ws2.write(i, 0, i - 1, fmt_center)





            for i, val in enumerate(day_costs, start=1):





                ws2.write_number(i, 2, val, fmt_moneyf)





                ws2.freeze_panes(1, 0)





            ws3 = wb.add_worksheet("Semaine")





            ws3.write(0, 0, "Période", fmt_head)





            ws3.write(0, 1, "Expéditions", fmt_head)





            ws3.write(0, 2, "Coût total", fmt_head)





            ws3.write(0, 3, "Poids total (kg)", fmt_head)





            ws3.write(0, 4, "Coût/kg", fmt_head)





            for i, k in enumerate(sorted(week_b.keys()), start=1):





                c = week_b[k]





                ws3.write(i, 0, k)





                ws3.write_number(i, 1, c["count"], fmt_center)





                ws3.write_number(i, 2, c["cost"], fmt_moneyf)





                ws3.write_number(i, 3, c["w"], fmt_kg)





                ws3.write_number(


                    i, 4, (c["cost"] / c["w"]) if c["w"] > 0 else 0, fmt_moneyf


                )





            ws3.freeze_panes(1, 0)





            ws4 = wb.add_worksheet("Mois")





            ws4.write(0, 0, "Période", fmt_head)





            ws4.write(0, 1, "Expéditions", fmt_head)





            ws4.write(0, 2, "Coût total", fmt_head)





            ws4.write(0, 3, "Poids total (kg)", fmt_head)





            ws4.write(0, 4, "Coût/kg", fmt_head)





            for i, k in enumerate(sorted(month_b.keys()), start=1):





                c = month_b[k]





                ws4.write(i, 0, k)





                ws4.write_number(i, 1, c["count"], fmt_center)





                ws4.write_number(i, 2, c["cost"], fmt_moneyf)





                ws4.write_number(i, 3, c["w"], fmt_kg)





                ws4.write_number(


                    i, 4, (c["cost"] / c["w"]) if c["w"] > 0 else 0, fmt_moneyf


                )





            ws4.freeze_panes(1, 0)





            wb.close()





            QMessageBox.information(self, "Excel", f"Fichier Excel exporté :\n{path}")





        except Exception as e:





            QMessageBox.critical(


                self, "Erreur Excel", f"Erreur lors de l'export Excel : {e}"


            )





    def _build_users(self):





        # Users management tab UI





        root = QVBoxLayout(self.tab_users)





        root.setContentsMargins(18, 12, 18, 18)





        root.setSpacing(12)





        table_card = self._card()





        root.addWidget(table_card, 1)





        v = QVBoxLayout(table_card)





        v.setContentsMargins(12, 12, 12, 12)





        # Form for creating/updating users





        form = QHBoxLayout()





        v.addLayout(form)





        self.u_name = QLineEdit()





        self.u_name.setPlaceholderText("Identifiant…")





        self.u_pwd = QLineEdit()





        self.u_pwd.setPlaceholderText("Mot de passe…")





        self.u_pwd.setEchoMode(QLineEdit.Password)





        self.u_lvl = QComboBox()





        self.u_lvl.addItems(


            ["1 - Administrateur", "2 - Direction", "3 - Cadres", "4 - Operateurs"]


        )





        # If current user is cadre (3), restrict role choices to only '4 - Operateurs'





        try:





            if int(self.user_level or 0) == 3:





                self.u_lvl.clear()





                self.u_lvl.addItems(["4 - Operateurs"])





                self.u_lvl.setEnabled(False)





        except Exception:





            pass





        self.btn_create = self._primary_btn("Créer")





        self.btn_update = self._primary_btn("Modifier")





        self.btn_update.setEnabled(False)





        self.btn_delete = self._primary_btn("Supprimer")





        self.btn_delete.setEnabled(False)





        # removed admin-only password-entry and CSV import buttons





        self.btn_create.clicked.connect(self._create_user)





        self.btn_update.clicked.connect(self._update_user)





        self.btn_delete.clicked.connect(self._delete_user)





        # ...existing connections...





        for w in (


            self.u_name,


            self.u_pwd,


            self.u_lvl,


            self.btn_create,


            self.btn_update,


            self.btn_delete,


        ):





            form.addWidget(w)





        # Users table





        self.user_table = QTableWidget()





        v.addWidget(self.user_table)





        self.user_table.setSelectionBehavior(QAbstractItemView.SelectRows)





        self.user_table.setSelectionMode(QAbstractItemView.SingleSelection)





        self.user_table.itemSelectionChanged.connect(self._on_user_select)





    def _on_user_select(self):





        sel = self.user_table.selectedItems()





        has = bool(sel)





        self.btn_update.setEnabled(has)





        self.btn_delete.setEnabled(has)





        if not has:





            return





        row = self.user_table.currentRow()





        name = self.user_table.item(row, 0).text()





        # depending on columns, niveau may be at col 1 or 2 if password shown





        if self.user_table.columnCount() >= 4 and int(self.user_level or 0) == 1:





            lvl_text = self.user_table.item(row, 1).text()





            pwd_text = self.user_table.item(row, 3).text()





        else:





            lvl_text = self.user_table.item(row, 1).text()





            pwd_text = ""





        try:





            lvl = int(lvl_text)





        except Exception:





            lvl = 1





        self.u_name.setText(name)





        # fill password for admin (visible), otherwise keep empty





        if int(self.user_level or 0) == 1:





            pwd_to_show = pwd_text or ""





            # detect likely SHA-256 hex (64 chars, hex) -> don't populate as clear text





            is_hash = (


                isinstance(pwd_to_show, str)


                and len(pwd_to_show) == 64


                and all(c in "0123456789abcdefABCDEF" for c in pwd_to_show)


            )





            if is_hash:





                # don't put the hash into the password input; show it as tooltip instead





                self.u_pwd.clear()





                self.u_pwd.setToolTip(f"Hash: {pwd_to_show}")





            else:





                self.u_pwd.setToolTip("")





                self.u_pwd.setText(pwd_to_show)





                # if eye button available, show password by default





                try:





                    if hasattr(self.u_pwd, "_eyeButton"):





                        self.u_pwd._eyeButton.setChecked(True)





                except Exception:





                    pass





        else:





            self.u_pwd.clear()





            self.u_pwd.setToolTip("")





        for i in range(self.u_lvl.count()):





            if self.u_lvl.itemText(i).startswith(str(lvl) + " "):





                self.u_lvl.setCurrentIndex(i)





                break





    def _update_user(self):





        if not self.fb:





            QMessageBox.warning(self, "Hors-ligne", "Backend indisponible.")





            return





        name = self.u_name.text().strip()





        if not name:





            QMessageBox.warning(self, "Champs", "Choisis un utilisateur.")





            return





        pwd = self.u_pwd.text().strip()  # vide = ne pas changer





        try:





            lvl = int(self.u_lvl.currentText().split(" ")[0])





        except Exception:





            lvl = None





        # Permissions: only admin (1) can modify users





        lvl_cur = int(self.user_level or 0)





        if lvl_cur != 1:





            QMessageBox.warning(


                self,


                "Permission",


                "Tu n'as pas les droits pour modifier des utilisateurs.",


            )





            return





        ok, err = self.fb.update_user(name, new_password=(pwd or None), new_niveau=lvl)





        if ok:





            if pwd:





                self.u_pwd.clear()





            QMessageBox.information(self, "OK", "Utilisateur mis à jour.")





            self._refresh_users()





            try:





                self._set_dirty(True)





            except Exception:





                pass





        else:





            QMessageBox.critical(self, "Erreur", str(err))





    def _delete_user(self):





        if not self.fb:





            QMessageBox.warning(self, "Hors-ligne", "Backend indisponible.")





            return





        row = self.user_table.currentRow()





        if row < 0:





            QMessageBox.information(self, "Sélection", "Choisis une ligne.")





            return





        name = self.user_table.item(row, 0).text()





        if name.lower() == "admin":





            QMessageBox.warning(


                self, "Sécurité", "La suppression de 'admin' est interdite."


            )





            return





        # Permission: only admin can delete users





        lvl_cur = int(self.user_level or 0)





        if lvl_cur != 1:





            QMessageBox.warning(


                self,


                "Permission",


                "Seul l'administrateur peut supprimer des utilisateurs.",


            )





            return





        if (


            QMessageBox.question(


                self, "Confirmer", f"Supprimer l'utilisateur '{name}' ?"


            )


            != QMessageBox.Yes


        ):





            return





        ok, err = self.fb.delete_user(name)





        if ok:





            QMessageBox.information(self, "OK", "Utilisateur supprimé.")





            self._refresh_users()





            try:





                self._set_dirty(True)





            except Exception:





                pass





        else:





            QMessageBox.critical(self, "Erreur", str(err))





    def _refresh_users(self):





        data = self.fb.get_users()





        # Always show only the three columns: Identifiant, Niveau, Création





        self.user_table.setColumnCount(3)





        self.user_table.setHorizontalHeaderLabels(["Identifiant", "Niveau", "Création"])





        self.user_table.setRowCount(len(data))





        self.user_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)





        self.user_table.verticalHeader().setVisible(False)





        for i, r in enumerate(data):





            vals = [r[0], r[1], r[2]]





            for j, val in enumerate(vals):





                it = QTableWidgetItem(str(val))





                it.setFlags(it.flags() ^ Qt.ItemIsEditable)





                self.user_table.setItem(i, j, it)





    # ---------------- Permissions / rôles ----------------





    def _apply_permissions(self):


        """Delegate to the centralized RBAC helper in src.rbac.apply_permissions.











        Keeping a thin method on the window for compatibility with existing calls.





        """





        try:





            # local import to avoid circular imports at module load time





            from src.rbac import apply_permissions





            apply_permissions(self, self.user_level)





        except Exception:





            # if anything fails here, don't crash the UI





            pass





    def _create_user(self):





        # Permissions: admin(1) et dir(2) peuvent tout créer; cadre(3) seulement opérateur; opérateur(4) ne peut pas créer





        lvl_cur = int(self.user_level or 0)





        name = self.u_name.text().strip()





        pwd = self.u_pwd.text().strip()





        try:





            lvl = int(self.u_lvl.currentText().split(" ")[0])





        except Exception:





            lvl = 4





        if not name or not pwd:





            QMessageBox.warning(self, "Champs", "Identifiant et mot de passe requis.")





            return





        # Vérification stricte via helper centralisé





        if not can_create_user_level(lvl_cur, lvl):





            QMessageBox.warning(


                self, "Permission", "Tu n’as pas les droits pour créer cet utilisateur."


            )





            return





        ok, err = self.fb.create_user(name, pwd, lvl)





        if ok:





            QMessageBox.information(self, "OK", f"Utilisateur {name} créé.")





            self.u_name.clear()





            self.u_pwd.clear()





            self._refresh_users()





            try:





                self._set_dirty(True)





            except Exception:





                pass





        else:





            QMessageBox.critical(self, "Erreur", str(err))





    # ---------------- Manual Save / Dirty handling ----------------





    def _set_dirty(self, val: bool):


        """Set the dirty flag and update UI state (button enabled + window title)."""





        try:





            self._dirty = bool(val)





            if hasattr(self, "action_save_toolbar"):





                self.action_save_toolbar.setEnabled(self._dirty)





            self._update_window_title()





        except Exception:





            pass





    def _update_window_title(self):





        base = "Gestion des Envois"





        if self._dirty:





            self.setWindowTitle(f"{base} • Modifié")





        else:





            self.setWindowTitle(base)





    def _perform_save(self, envois_path: str, receptions_path: str):


        """Serialize current envois/receptions to the given file paths atomically.











        Writes to temp files then renames them into place. Raises on I/O errors.





        """





        # Prefer exporting from the active data layer (Supabase adapter) if present





        envois = []





        receptions = []





        try:





            if hasattr(self, "_data_layer") and getattr(


                self._data_layer, "get_all_envois", None


            ):





                rows, headers = self._data_layer.get_all_envois()





                # convert rows+headers to list of dicts





                for r in rows:





                    d = {}





                    for i, h in enumerate(headers):





                        key = h





                        d[key] = r[i] if i < len(r) else None





                    envois.append(d)





                for e in envois:





                    if (


                        e.get("Date de réception")


                        or int(e.get("Qté reçue", 0) or 0) > 0


                    ):





                        receptions.append(e)





            else:





                envois, receptions = self.fb.export_snapshot()





        except Exception:





            envois, receptions = self.fb.export_snapshot()





        # ensure data dir exists





        d = os.path.dirname(envois_path)





        if d and not os.path.exists(d):





            os.makedirs(d, exist_ok=True)





        # helper to write atomically





        def _atomic_write(path, data):





            tmp = path + ".tmp"





            with open(tmp, "w", encoding="utf-8") as f:





                json.dump(data, f, ensure_ascii=False, indent=2)





                f.flush()





                os.fsync(f.fileno())





            os.replace(tmp, path)





        _atomic_write(envois_path, envois)





        _atomic_write(receptions_path, receptions)





    def _do_save(self):


        """Triggered by Ctrl+S or toolbar/menu 'Sauvegarder'."""





        try:





            # use remembered paths if set, otherwise defaults inside data/





            en = (


                self.fb._envois_path


                if getattr(self.fb, "_envois_path", None)


                else os.path.join(os.getcwd(), "data", "envois.json")


            )





            re = (


                self.fb._receptions_path


                if getattr(self.fb, "_receptions_path", None)


                else os.path.join(os.getcwd(), "data", "receptions.json")


            )





            # if user previously chose 'save as' store the paths





            if self._save_path_envois:





                en = self._save_path_envois





            if self._save_path_receptions:





                re = self._save_path_receptions





            self._perform_save(en, re)





            QMessageBox.information(self, "Sauvegarde", "Sauvegarde terminée")





            self._set_dirty(False)





        except Exception as e:





            QMessageBox.critical(


                self, "Erreur sauvegarde", f"Échec lors de l'écriture:\n{str(e)}"


            )





    def _do_save_as(self):





        # ask user for a folder to save both files





        folder = QFileDialog.getExistingDirectory(


            self, "Choisir dossier de sauvegarde", os.path.join(os.getcwd(), "data")


        )





        if not folder:





            return





        en_path = os.path.join(folder, "envois.json")





        re_path = os.path.join(folder, "receptions.json")





        try:





            self._perform_save(en_path, re_path)





            self._save_path_envois = en_path





            self._save_path_receptions = re_path





            QMessageBox.information(


                self, "Sauvegarde", f"Sauvegarde terminée dans:\n{folder}"


            )





            self._set_dirty(False)





        except Exception as e:





            QMessageBox.critical(


                self, "Erreur sauvegarde", f"Échec lors de l'écriture:\n{str(e)}"


            )





    def closeEvent(self, event):


        """Prompt to save when closing if dirty."""





        if getattr(self, "_dirty", False):





            resp = QMessageBox.question(


                self,


                "Modifications",


                "Vous avez des modifications non sauvegardées. Voulez-vous sauvegarder maintenant ?",


                QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel,


            )





            if resp == QMessageBox.Cancel:





                event.ignore()





                return





            if resp == QMessageBox.Yes:





                try:





                    self._do_save()





                except Exception:





                    # if save failed, don't close





                    event.ignore()





                    return





        super().closeEvent(event)








# ----------------------------- main -------------------------------








def create_app(datastore_type: str = None):


    """Application factory."""





    app = QApplication(sys.argv)





    app.setStyleSheet(APP_QSS)





    fb = FirebaseManager()





    if not fb.get_users():





        fb.create_user("admin", "admin", 1)





    dlg = LoginDialog(fb)





    if dlg.exec_() != QDialog.Accepted:





        return None, None





    mw = MainWindow(fb, dlg.user_level, dlg.username, datastore_type=datastore_type)





    return app, mw






    def _log_debug(self, msg: str):
        """Utilitaire de logging DEBUG pour diagnostic référence"""
        try:
            import logging
            logging.getLogger(__name__).debug(msg)
        except Exception:
            print(msg)


def main(datastore_type="sqlite"):


    """Point d'entrée principal de l'application."""





    app, main_window = create_app(datastore_type=datastore_type)





    if main_window:





        main_window.show()





        sys.exit(app.exec_())








if __name__ == "__main__":





    # Forcer le mode SQLite comme demandé





    main(datastore_type="sqlite")


