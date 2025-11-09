"""





Application PyQt5 – Gestion des Envois (ROMA)





→ Version clean & autonome (local par défaut, Firestore/Firebase optionnel)





"""

# --- Standard Library Imports ---


import csv
import glob
import hashlib
import json
import logging
import os
import sys
from datetime import date, datetime, timedelta, timezone

import matplotlib

# --- Third-party Library Imports ---
from dotenv import load_dotenv
from PyQt5.QtCore import QEvent, QObject, QSettings, QSize, Qt
from PyQt5.QtGui import QBrush, QColor, QFont, QIcon, QImage, QPainter, QPixmap
from PyQt5.QtWidgets import (
    QAbstractItemView,
    QAction,
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QFileDialog,
    QFormLayout,
    QFrame,
    QGraphicsDropShadowEffect,
    QHBoxLayout,
    QHeaderView,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QToolBar,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

# Import des dialogues centralisés
from ui.dialogs import DialogHelper


matplotlib.use("Qt5Agg")  # Must be set before importing pyplot


import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Spacer, Table, TableStyle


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
from datastore_sqlite import ensure_envois_schema, get_db_connection
from src.config import db_file
from src.data.local_repository import LocalRepository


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


def safe_get_column(row, idx, column_name, default=0):
    """Accès sécurisé aux colonnes avec gestion robuste des erreurs"""
    try:
        if column_name in idx:
            return row[idx[column_name]]

        # Essayer des variantes du nom de colonne
        variants = {
            "Quantité prévue": [
                "Quantité prévue",
                "Qté prévue",
                "quantite_prevue",
                "qte_prevue",
                "qprev",
            ],
            "Quantité réceptionnée": [
                "Quantité réceptionnée",
                "Qté reçue",
                "quantite_receptionnee",
                "qte_recue",
                "qrec",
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

            return int(current_level) in (1, 2) or (int(current_level) == 3 and int(new_level) == 4)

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

            scaled = pm.scaled(QSize(max_w, max_h), Qt.KeepAspectRatio, Qt.SmoothTransformation)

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

                logger.error(f"Impossible de trouver l'envoi {envoi_id} pour la synchronisation.")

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

            logger.exception(f"Erreur lors de la synchronisation de l'envoi {envoi_id}: {e}")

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
                        logger.debug(
                            "reference value in first row: %r", x.get("reference", "MISSING")
                        )
                        first_log_done = True

                    # Fonction utilitaire temporaire pour normalisation accentuée
                    def _norm(s):
                        return (
                            (s or "")
                            .strip()
                            .lower()
                            .replace("é", "e")
                            .replace("è", "e")
                            .replace("ê", "e")
                        )

                    # [REF-PROBE] Mapping robuste d'en-tête
                    def _key_for_header(h: str) -> str:
                        h = (
                            (h or "")
                            .strip()
                            .lower()
                            .replace("é", "e")
                            .replace("è", "e")
                            .replace("ê", "e")
                        )
                        return "reference" if h == "reference" else h

                    rows.append(
                        [
                            d.id,
                            x.get("type_envoi", ""),
                            # [REF-PROBE] Mapping robuste pour référence (only existing columns)
                            x.get("reference", x.get("ref", "")),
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

            # [REF-PROBE] Log grid value reference (first row only) - Firebase/Supabase path
            if rows:
                self._log_debug(
                    f"[REF-PROBE] grid value reference={rows[0][2]!r} (first row, cloud)"
                )

        else:
            # Log DEBUG pour le flux référence (local data)
            if self._local_envois:
                import logging

                logger = logging.getLogger(__name__)
                first_local = self._local_envois[0]
                logger.debug("local list keys: %s", list(first_local.keys()))
                logger.debug(
                    "local reference value in first row: %r",
                    first_local.get("reference", "MISSING"),
                )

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

            # [REF-PROBE] Log grid value reference (first row only)
            if rows:
                self._log_debug(f"[REF-PROBE] grid value reference={rows[0][2]!r} (first row)")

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

            self._local_envois = [x for x in self._local_envois if x.get("id") != envoi_id]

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

        hero_path = self._find_any(["login-hero.jpg", "login-hero.png", "login-hero.jpeg"])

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

        logo_path = self._find_any(["logo-fixed.png", "logo.png", "logo.jpg", "logo.jpeg"])

        self.hero_with_logo.setLogoImage(logo_path)

        s = QSettings("ROMA", "GestionEnvois")

        self.in_user.setText(s.value("last_user", ""))

    def _do_login(self):

        ok, level = self.fb.check_login(self.in_user.text().strip(), self.in_pass.text().strip())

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

            QSettings("ROMA", "GestionEnvois").setValue("last_user", self.in_user.text().strip())

        self.user_level = level

        self.username = self.in_user.text().strip()

        self.accept()


# ----------------------------- Main Window ----------------------


class MainWindow(QMainWindow):
    # Column indices constants
    COL_STATUS = 8  # "Statut" column index
    COL_ECART = 11  # "Écart" column index

    # Header to key mapping for reference and quantite_prevue fields
    HEADER_TO_KEY = {
        "référence": "reference",
        "reference": "reference",
        "qté prévue": "quantite_prevue",
        "qte prévue": "quantite_prevue",
        "qte prevue": "quantite_prevue",
        "quantite prevue": "quantite_prevue",
        "type": "type",
        "type d'envoi": "type",
        "type de matériel": "type",
    }

    def key_for_header(self, h: str) -> str:
        """Map header text to data key, handling accents for 'Référence' and 'Qté prévue' fields"""
        h = (h or "").strip().lower().replace("é", "e").replace("è", "e").replace("ê", "e")
        return self.HEADER_TO_KEY.get(h, h)

    def _log_debug(self, msg: str):
        """Utilitaire de logging DEBUG pour diagnostic référence"""
        try:
            import logging

            logging.getLogger(__name__).debug(msg)
        except Exception:
            print(msg)

    def __init__(self, fb: FirebaseManager, level: int, username: str, datastore_type: str = None):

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

                    logger.warning("Supabase health check failed; falling back to local")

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

                                    date_env = datetime.strptime(envoi["date_envoi"], "%Y-%m-%d")

                                    date_rec = datetime.strptime(
                                        envoi["date_reception"], "%Y-%m-%d"
                                    )

                                    delai = (date_rec - date_env).days

                                    delai_calcule = f"{delai} jours"

                                except Exception:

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
                            ]

                            rows.append(ui_row)

                    except Exception as e:
                        self._log_debug(f"Error processing envois: {e}")

                    return rows, headers

        # Initialiser le bon datastore en fonction de la configuration

        if ROMA_DATASTORE == "supabase":

            self.fb.db = None  # Déconnecter Firestore si actif

            logger.info("Mode Supabase activé")

        elif ROMA_DATASTORE == "sqlite":

            self.fb.db = None  # Déconnecter Firestore si actif

            logger.info("Mode SQLite activé")

        else:

            logger.info("Mode Firestore/JSON activé")

        # --- Configuration spécifique à l'interface ---

        # cacher les colonnes internes par défaut

        self._hidden_columns = ["id", "created_at", "updated_at", "date_statut"]

        # for dev: show all columns

        if os.getenv("ROMA_DEV_SHOW_ALL_COLUMNS") == "1":

            self._hidden_columns = []

        # --- Logger spécifique à la fenêtre principale ---

        self.logger = logging.getLogger("MainWindow")

        # --- Timer pour mise à jour périodique des statuts (si activé) ---

        self._status_update_timer = None

        if os.getenv("ROMA_AUTO_UPDATE_STATUTS") == "1":

            self._status_update_timer = QTimer(self)

            self._status_update_timer.setInterval(5 * 60 * 1000)  # 5 minutes

            self._status_update_timer.timeout.connect(self._update_statuts_en_masse)

            self._status_update_timer.start()

        # --- Initialisation des composants UI ---

        self.setWindowTitle("Gestion des Envois - ROMA")

        # --- Menu ---

        self.menuBar().setNativeMenuBar(False)  # Pour activer les menus sur macOS

        menu_file = self.menuBar().addMenu("Fichier")
