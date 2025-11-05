# -*- coding: utf-8 -*-



# --- Standard Library Imports ---



import sys



import os



import csv



import hashlib



import glob



import json



import logging



from datetime import datetime



from typing import List



from dotenv import load_dotenv





# --- PyQt5 Imports ---



from PyQt5.QtCore import Qt, QTimer, QObject, QEvent, QSize, QSettings



from PyQt5.QtGui import (

    QPixmap,

    QColor,

    QImage,

    QPainter,

    QFont,

    QKeySequence,

)



from PyQt5.QtWidgets import (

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

    QFrame,

    QGraphicsDropShadowEffect,

    QCheckBox,

    QAction,

    QDateTimeEdit,

    QSpinBox,

    QToolButton,

    QDoubleSpinBox,

    QTextEdit,

)





# --- Matplotlib (Optional, for stats) ---



import matplotlib





matplotlib.use("Qt5Agg")



from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas



import matplotlib.pyplot as plt





# --- Application-specific Imports ---



from src.models import EnvoiPayload as Envoi



from src.data.repository_local import LocalRepository



from src.data.repository_supabase import SupabaseRepository



from src.sync.sync_manager import SyncManager



from src.supabase_client import supabase_is_online



from configenv import get_datastore_type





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

    """Met un bouton Å“il *dans* le QLineEdit, à  droite.""



    edit.setEchomode(QLineEdit.Password)



    # garder ton style actuel + ajouter un padding à  droite pour le bouton



    existing = edit.styleSheet() or "



    edit.setStyleSheet(existing + " QLineEdit{ padding-right:28px; }")



    btn = QToolButton(edit)



    btn.setText("ðŸ‘")



    btn.setCheckable(True)



    btn.setCursor(Qt.ArrowCursor)



    btn.setStyleSheet("QToolButton{ border:none; background:transparent; padding:0; }")



    btn.setFixedSize(22, 22)



    # toggle affichage



    def _toggle(checked: bool):



        edit.setEchoMode(QLineEdit.Normal if checked else QLineEdit.Password)



        btn.setText("ðŸ™ˆ" if checked else "ðŸ‘")



    btn.toggled.connect(_toggle)



    # positionner à  l'intà©rieur du champ



    placer = _EyePlacer(edit, btn)



    edit.installEventFilter(placer)



    # garder une ref pour à©viter le GC



    edit._eyePlacer = placer



    # expose le bouton pour contrà´les externes (ex: afficher le mdp par dà©faut pour ladmin)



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



    Fond cover + panneau blanc arrondi avec logo centrà©.



    Si le logo a de la transparence, on le pose sur fond blanc pour à©viter l'effet damier.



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





# ----------------------------- User Management ----------------------------





class UserManager:

    """Manages user authentication and storage via a local JSON file."""



    def __init__(self):



        self._users = {}



        self._users_file = os.path.join(os.getcwd(), "data", "users.json")



        self._load_local_users()



        self._ensure_admin_user()



    def _load_local_users(self):



        try:



            if os.path.exists(self._users_file):



                with open(self._users_file, "r", encoding="utf-8") as f:



                    data = json.load(f)



                    if isinstance(data, dict):



                        self._users = data



        except Exception as e:



            logger.exception("Failed to load users from %s: %s", self._users_file, e)



    def _save_local_users(self):



        try:



            d = os.path.dirname(self._users_file)



            if d and not os.path.exists(d):



                os.makedirs(d, exist_ok=True)



            with open(self._users_file, "w", encoding="utf-8") as f:



                json.dump(self._users, f, ensure_ascii=False, indent=2)



        except Exception as e:



            logger.exception("Failed to save users to %s: %s", self._users_file, e)



    def _ensure_admin_user(self):

        """Ensures a default admin user with level 1 access exists."""



        if "admin" not in self._users or self._users["admin"].get("niveau_acces") != 1:



            self._users["admin"] = {

                "password": hashlib.sha256("admin".encode("utf-8")).hexdigest(),

                "niveau_acces": 1,

                "creation_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),

            }



            self._save_local_users()



    def get_users(self):

        """Returns a list of all users."""



        return [

            [username, data.get("niveau_acces"), data.get("creation_date")]

            for username, data in self._users.items()

        ]



    def check_login(self, username, password):

        """Validates user credentials."""



        user_data = self._users.get(username)



        if not user_data:



            return False, None



        hashed_password = hashlib.sha256(password.encode("utf-8")).hexdigest()



        if user_data.get("password") == hashed_password:



            return True, user_data.get("niveau_acces", 0)



        return False, None



    def create_user(self, username, password, niveau):

        """Creates a new user."""



        if username in self._users:



            return False, "User already exists."



        hashed_password = hashlib.sha256(password.encode("utf-8")).hexdigest()



        self._users[username] = {

            "password": hashed_password,

            "niveau_acces": int(niveau),

            "creation_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),

        }



        self._save_local_users()



        return True, None



    def delete_user(self, username):

        """Deletes a user."""



        if username == "admin":



            return False, "Cannot delete admin user."



        if username in self._users:



            del self._users[username]



            self._save_local_users()



            return True, None



        return False, "User not found."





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



    def __init__(self, user_manager: UserManager):



        super().__init__()



        self.user_manager = user_manager



        self.setWindowTitle("connexion €” Logistics")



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

        """Cherche dans ./assets d€™abord, puis dossier script et sous-dossiers."""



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



        # --- Colonne gauche : titre + image hà©ro (cover)



        left = QFrame()



        left.setObjectName(loginCard")



        self._shadow(left)



        root.addWidget(left, 3)



        vl = QVBoxLayout(left)



        vl.setContentsMargins(18, 18, 18, 18)



        vl.setSpacing(12)



        title = QLabel("Bienvenue")



        title.setStyleSheet("font-size:22px;font-weight:800;")



        hint = QLabel("Connectez-vous pour accà©der au tableau de bord)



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



        self.in_user.setPlaceholderText("identifiant")



        self.in_pass = QLineEdit()



        self.in_pass.setPlaceholderText("mot de passe")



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



        ok, level = self.user_manager.check_login(

            self.in_user.text().strip(), self.in_pass.text().strip()

        )



        if not ok:



            # bootstrap local si aucun utilisateur



            if not self.user_manager.get_users():



                self.user_manager.create_user("admin", "admin", 1)



                ok, level = self.user_manager.check_login(

                    self.in_user.text().strip(), self.in_pass.text().strip()

                )



        if not ok:



            QMessageBox.critical(self, "Erreur", "Identifiants invalides.")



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



    def __init__(

        self,

        user_manager: UserManager,

        level: int,

        username: str,

        datastore_type: str = None,

    ):



        super().__init__()



        if datastore_type is None:



            datastore_type = get_datastore_type()



        self.user_manager = user_manager



        self.user_level = level



        self.username = username



        # --- New Data Layer ---



        if supabase_is_online():



            logger.info("Supabase is online. Using SupabaseRepository.")



            self._data_layer = SupabaseRepository()



        else:



            logger.info("Supabase is offline. Using LocalRepository.")



            self._data_layer = LocalRepository()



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



        self.tabs.addTab(self.tab_create, "Créer un envoi)



        self.tabs.addTab(self.tab_list, "Suivi des envois")



        self.tabs.addTab(self.tab_stats, "Statistiques")



        self.tabs.addTab(self.tab_users, "Utilisateurs")



        self._inject_topbar()



        # --- Sync Manager ---



        self.sync_manager = SyncManager()



        self.sync_timer = QTimer(self)



        self.sync_timer.timeout.connect(self.run_background_sync)



        self.sync_timer.start(30000)  # Sync every 30 seconds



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



    def _apply_permissions(self):



        apply_permissions(self, self.user_level)



    def _convert_envois_to_rows(self, envois: List[Envoi]):



        headers = [

            "ID",

            "Type",

            "référence,

            "Description",

            "expéditeur,

            "Destinataire",

            "Adresse",

            "Date d'envoi",

            "Statut",

            "Qté prévue,

            "Qté reçue,

            "Écart",

            "délai (calculé),

            "réceptionnaire,

            "Date de réception,

            "commentaire réception,

            "état réception,

            "date prévue,

            "Poids (kg)",

            "Transporteur",

            "Mode",

            "coût transport,

        ]



        rows = []



        for envoi in envois:



            # Pydantic model to dict



            row_dict = envoi.dict()



            # Create a list of values in the same order as headers



            row = []



            for header in headers:



                # Normalize header to find corresponding key in dict



                key = (

                    header.lower()

                    .replace(" ", "_")

                    .replace("'", "")

                    .replace("à©, "e")

                    .replace("à», "u")

                )



                # Special handling for keys that don't match the simple normalization



                if key == "id":



                    key = "id"



                elif key == "type":



                    key = "type_envoi"



                elif key == "qte_prevue":



                    key = "quantite_prevue"



                elif key == "qte_recue":



                    key = "quantite_receptionnee"



                elif key == "delai_(calcule)":



                    key = "delai_calcule"  # Placeholder



                elif key == "commentaire_reception":



                    key = "commentaire_recep"



                elif key == "etat_reception":



                    key = "etat_recep"



                elif key == "poids_(kg)":



                    key = "poids_kg"



                elif key == "mode":



                    key = "mode_transport"



                elif key == "cout_transport":



                    key = "cout_transport"



                value = row_dict.get(key)



                # Format dates



                if isinstance(value, datetime):



                    value = value.isoformat()



                row.append(value if value is not None else "")



            # Manually set placeholder for calculated delay



            delai_idx = headers.index("Délai (calculà©))



            row[delai_idx] = ""



            rows.append(row)



        return rows, headers



    def closeEvent(self, event):



        if self._dirty:



            reply = QMessageBox.question(

                self,

                "Modifications",

                "Vous avez des modifications non sauvegardà©es. Voulez-vous sauvegarder maintenant ?,

                QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel,

            )



            if reply == QMessageBox.Cancel:



                event.ignore()



                return



            if reply == QMessageBox.Yes:



                try:



                    self._do_save()



                except Exception:



                    # if save failed, don't close



                    event.ignore()



                    return



        super().closeEvent(event)



    def on_click_marquer_recu(self):

        """Ouvre une boà®te de dialogue pour marquer un envoi comme reà§u.""



        # This method will need significant changes to work with the new data layer.



        # For now, we will disable it.



        QMessageBox.information(

            self, "Info", "Cette fonctionnalità© est en cours de refactoring.

        )



        return



    def _refresh_dashboard(self):



        envois = self._data_layer.get_all_envois()



        rows, headers = self._convert_envois_to_rows(envois)



        total = len(rows)



        en_cours = sum(1 for envoi in envois if envoi.statut == "En cours")



        recus = sum(1 for envoi in envois if envoi.statut == "Reà§u)



        self.lbl_total.setText(f"{total}")



        self.lbl_en_cours.setText(f"{en_cours}")



        self.lbl_recus.setText(f"{recus}")



    def _refresh_tab(self, index=None):

        """Called when the current tab changes. Accepts the index parameter



        from QTabWidget.currentChanged or no arg when invoked manually.



        """



        # --- Dashboard stats (global) -----------------------------



        if self.tabs.currentWidget() == self.tab_dash:



            try:



                self._refresh_dashboard()



            except Exception:



                logger.exception("_refresh_dashboard error")



                pass



        # --- Envois list (tableau) -----------------------------



        elif self.tabs.currentWidget() == self.tab_list:



            try:



                self._refresh_envois_list()



            except Exception:



                logger.exception("_refresh_envois_list error")



                pass



        # --- Stats (graphiques) -----------------------------



        elif self.tabs.currentWidget() == self.tab_stats:



            try:



                self._refresh_stats()



            except Exception:



                logger.exception("_refresh_stats error")



                pass



        # --- Users list (admin) -----------------------------



        elif self.tabs.currentWidget() == self.tab_users:



            try:



                self._refresh_users_list()



            except Exception:



                logger.exception("_refresh_users_list error")



                pass



    def _inject_topbar(self):

        """Crà©e la barre du haut avec le nom d'utilisateur et le bouton de dà©connexion."""



        top = QFrame()



        top.setFixedHeight(50)



        top.setObjectName("topBar")



        top.setStyleSheet(

            "#topBar{ background:#FFFFFF; border-bottom:1px solid #E7ECF3; }"

        )



        hl = QHBoxLayout(top)



        hl.setContentsMargins(12, 0, 12, 0)



        user_label = QLabel(

            f"Utilisateur: <b>{self.username}</b> (Niveau {self.user_level})"

        )



        hl.addWidget(user_label)



        hl.addStretch(1)



        # --- Sync Status ---



        self.sync_status_label = QLabel("Sync: N/A")



        hl.addWidget(self.sync_status_label)



        self.sync_button = QPushButton("Synchroniser")



        self.sync_button.clicked.connect(self.run_manual_sync)



        hl.addWidget(self.sync_button)



        self.btn_logout = QPushButton("Dà©connexion)



        self.btn_logout.clicked.connect(self.close)



        hl.addWidget(self.btn_logout)



        self.centralWidget().layout().insertWidget(0, top)



    def run_manual_sync(self):



        self.sync_button.setText("Synchronisation...")



        self.sync_button.setEnabled(False)



        self.sync_manager.run_sync()



        self.update_sync_status()



        self.sync_button.setText("Synchroniser")



        self.sync_button.setEnabled(True)



        self._refresh_tab()



    def run_background_sync(self):



        logger.info("Running background sync...")



        self.sync_manager.run_sync()



        self.update_sync_status()



        self._refresh_tab()



    def update_sync_status(self):



        status = self.sync_manager.get_sync_status()



        if "error" in status:



            self.sync_status_label.setText("Sync: Erreur")



        else:



            self.sync_status_label.setText(

                f"Sync: Local ({status['local_total']}) | Remote ({status['remote_total']})"

            )



    def _inject_save_actions(self):

        """Crà©e les actions 'Enregistrer' et 'Enregistrer sous...' dans le menu Fichier."""



        main_menu = self.menuBar()



        file_menu = main_menu.addMenu("Fichier")



        # --- Enregistrer (save) action ---



        save_action = QAction("Enregistrer", self)



        save_action.setShortcut(QKeySequence.Save)



        save_action.triggered.connect(self._do_save)



        file_menu.addAction(save_action)



        # --- Enregistrer sous (save as) action ---



        save_as_action = QAction("Enregistrer sous...", self)



        save_as_action.setShortcut("Ctrl+Shift+S")



        save_as_action.triggered.connect(self._do_save_as)



        file_menu.addAction(save_as_action)



        # --- Sà©parateur ---



        file_menu.addSeparator()



        # --- Quitter (exit) action ---



        exit_action = QAction(Quitter", self)



        exit_action.setShortcut(QKeySequence.Quit)



        exit_action.triggered.connect(self.close)



        file_menu.addAction(exit_action)



    def _build_dashboard(self):

        """Construit le tableau de bord (widgets, graphiques, stats)."""



        layout = QVBoxLayout(self.tab_dash)



        layout.setContentsMargins(12, 12, 12, 12)



        layout.setSpacing(12)



        # --- Stats globales (envois reà§us/en cours) ---



        card_view = QWidget()



        card_view.setObjectName(cardX")



        card_layout = QHBoxLayout(card_view)



        card_layout.setContentsMargins(18, 18, 18, 18)



        card_layout.setSpacing(12)



        self.lbl_total = QLabel("0")



        self.lbl_en_cours = QLabel("0")



        self.lbl_recus = QLabel("0")



        for lbl in (self.lbl_total, self.lbl_en_cours, self.lbl_recus):



            lbl.setStyleSheet("font-size:28px; font-weight:600;")



            lbl.setFixedHeight(40)



            card_layout.addWidget(lbl)



        layout.addWidget(card_view)



        # --- Graphique des envois (barres) ---



        self.graph_envois = FigureCanvas(plt.Figure())



        layout.addWidget(self.graph_envois)



        # --- Liste des derniers envois ---



        self.table_envois = QTableWidget()



        self.table_envois.setObjectName("table_envois")



        self.table_envois.setColumnCount(6)



        self.table_envois.setHorizontalHeaderLabels(

            [

                "ID",

                "Rà©fà©rence,

                "Expéditeur,

                "Destinataire",

                "Date d'envoi",

                "Statut",

            ]

        )



        self.table_envois.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)



        layout.addWidget(self.table_envois)



        # --- Footer avec bouton d'action ---



        footer = QFrame()



        footer.setObjectName("cardX")



        footer.setFixedHeight(60)



        layout.addWidget(footer)



        footer_layout = QHBoxLayout(footer)



        footer_layout.setContentsMargins(18, 0, 18, 0)



        footer_layout.setSpacing(12)



        btn_nouveau = QPushButton("Nouveau envoi")



        btn_nouveau.setFixedHeight(40)



        btn_nouveau.setStyleSheet("font-size:16px;")



        btn_nouveau.clicked.connect(self._do_nouveau_envoi)



        footer_layout.addWidget(btn_nouveau)



        # --- Spacer pour pousser le footer en bas ---



        layout.addStretch(1)



        # --- Timer pour mise à  jour automatique ---



        self.timer_dashboard = QTimer(self)



        self.timer_dashboard.timeout.connect(self._refresh_dashboard)



        self.timer_dashboard.start(30000)  # 30 seconds



    def _build_create(self):

        ""Construit l'interface de crà©ation dun nouvel envoi."""



        layout = QVBoxLayout(self.tab_create)



        layout.setContentsMargins(12, 12, 12, 12)



        layout.setSpacing(12)



        form_layout = QFormLayout()



        form_layout.setLabelAlignment(Qt.AlignLeft)



        self.in_ref = QLineEdit()



        self.in_desc = QLineEdit()



        # expéditeur : pré-rempli depuis la session et non modifiable



        self.in_expediteur = QLineEdit()



        try:



            self.in_expediteur.setText(self.username or ")



        except Exception:



            pass



        self.in_expediteur.setReadOnly(True)



        self.in_destinataire = QLineEdit()



        self.in_adresse = QTextEdit()



        self.in_date_envoi = QDateTimeEdit()



        self.in_date_envoi.setDisplayFormat("yyyy-MM-dd HH:mm:ss")



        self.in_statut = QComboBox()



        self.in_statut.addItems(["En cours", "Reà§u])



        self.in_qte_prevue = QSpinBox()



        self.in_qte_prevue.setRange(1, 10000)



        self.in_qte_recue = QSpinBox()



        self.in_qte_recue.setRange(0, 10000)



        self.in_delai_calcule = QLineEdit()



        self.in_receptionnaire = QLineEdit()



        self.in_date_reception = QDateTimeEdit()



        self.in_date_reception.setDisplayFormat("yyyy-MM-dd HH:mm:ss")



        self.in_commentaire_recep = QTextEdit()



        self.in_etat_recep = QComboBox()



        self.in_etat_recep.addItems(["OK", "Problà¨me])



        self.in_poids_kg = QDoubleSpinBox()



        self.in_poids_kg.setRange(0.1, 1000.0)



        self.in_mode_transport = QLineEdit()



        self.in_cout_transport = QDoubleSpinBox()



        self.in_cout_transport.setRange(0.0, 100000.0)



        for field in [

            "Rà©fà©rence,

            "Description",

            "Expéditeur,

            "Destinataire",

            "Adresse",

            "Date d'envoi",

            "Statut",

            "Qté prévue,

            "Qté reçue,

            "Délai (calculà©),

            "Réceptionnaire,

            "Date de rà©ception,

            "Commentaire réception,

            "État réception,

            "Poids (kg)",

            "Transporteur",

            "Mode",

            "Coût transport,

        ]:



            form_layout.addRow(

                QLabel(field), eval(f"self.in_{field.lower().replace(' ', '_')}")

            )



        layout.addLayout(form_layout)



        # --- Actions buttons ---



        btns_layout = QHBoxLayout()



        btns_layout.setSpacing(12)



        self.btn_save = QPushButton("Enregistrer")



        self.btn_save.setProperty("primary", True)



        self.btn_save.clicked.connect(self._do_save_envoi)



        btns_layout.addWidget(self.btn_save)



        self.btn_cancel = QPushButton("Annuler")



        self.btn_cancel.clicked.connect(self._do_annuler_envoi)



        btns_layout.addWidget(self.btn_cancel)



        layout.addLayout(btns_layout)



        # --- Auto-fill demo data ---



        self._demo_envoi_data()



    def _build_list(self):

        """Construit l'interface de suivi des envois."""



        layout = QVBoxLayout(self.tab_list)



        layout.setContentsMargins(12, 12, 12, 12)



        layout.setSpacing(12)



        # --- Filtre supà©rieur ---



        filter_layout = QHBoxLayout()



        filter_layout.setContentsMargins(0, 0, 0, 0)



        filter_layout.setSpacing(12)



        self.in_filter_ref = QLineEdit()



        self.in_filter_ref.setPlaceholderText(Filtrer par rà©fà©rence")



        self.in_filter_desc = QLineEdit()



        self.in_filter_desc.setPlaceholderText("filtrer par description")



        self.in_filter_statut = QComboBox()



        self.in_filter_statut.addItem("Tous")



        self.in_filter_statut.addItems(["En cours", "Reà§u])



        self.btn_filter = QPushButton("Filtrer")



        self.btn_filter.clicked.connect(self._apply_filter)



        self.btn_clear_filter = QPushButton("Effacer")



        self.btn_clear_filter.clicked.connect(self._clear_filter)



        for w in [self.in_filter_ref, self.in_filter_desc, self.in_filter_statut]:



            w.setFixedHeight(40)



            w.setStyleSheet("font-size:16px;")



            filter_layout.addWidget(w)



        filter_layout.addWidget(self.btn_filter)



        filter_layout.addWidget(self.btn_clear_filter)



        layout.addLayout(filter_layout)



        # --- Table des envois ---



        self.table_envois_list = QTableWidget()



        self.table_envois_list.setObjectName("table_envois_list")



        self.table_envois_list.setColumnCount(6)



        self.table_envois_list.setHorizontalHeaderLabels(

            [

                "ID",

                "Rà©fà©rence,

                "Expéditeur,

                "Destinataire",

                "Date d'envoi",

                "Statut",

            ]

        )



        self.table_envois_list.horizontalHeader().setSectionResizeMode(

            QHeaderView.Stretch

        )



        layout.addWidget(self.table_envois_list)



        # --- Footer avec bouton d'action ---



        footer = QFrame()



        footer.setObjectName("cardX")



        footer.setFixedHeight(60)



        layout.addWidget(footer)



        footer_layout = QHBoxLayout(footer)



        footer_layout.setContentsMargins(18, 0, 18, 0)



        footer_layout.setSpacing(12)



        btn_nouveau = QPushButton("Nouveau envoi")



        btn_nouveau.setFixedHeight(40)



        btn_nouveau.setStyleSheet("font-size:16px;")



        btn_nouveau.clicked.connect(self._do_nouveau_envoi)



        footer_layout.addWidget(btn_nouveau)



        # --- Spacer pour pousser le footer en bas ---



        layout.addStretch(1)



    def _build_stats(self):

        """Construit l'interface des statistiques (graphiques)."""



        layout = QVBoxLayout(self.tab_stats)



        layout.setContentsMargins(12, 12, 12, 12)



        layout.setSpacing(12)



        # --- Graphique des envois par statut ---



        self.graph_stats_envois = FigureCanvas(plt.Figure())



        layout.addWidget(self.graph_stats_envois)



        # --- Graphique des coà»ts par transporteur ---



        self.graph_stats_couts = FigureCanvas(plt.Figure())



        layout.addWidget(self.graph_stats_couts)



        # --- Timer pour mise à  jour automatique ---



        self.timer_stats = QTimer(self)



        self.timer_stats.timeout.connect(self._refresh_stats)



        self.timer_stats.start(30000)  # 30 seconds



    def _build_users(self):

        ""Construit l'interface de gestion des utilisateurs (admin)."""



        layout = QVBoxLayout(self.tab_users)



        layout.setContentsMargins(12, 12, 12, 12)



        layout.setSpacing(12)



        # --- Liste des utilisateurs ---



        self.table_users = QTableWidget()



        self.table_users.setObjectName("table_users")



        self.table_users.setColumnCount(3)



        self.table_users.setHorizontalHeaderLabels(

            ["Identifiant", "Niveau d'accà¨s", "Date de crà©ation]

        )



        self.table_users.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)



        layout.addWidget(self.table_users)



        # --- Actions buttons ---



        btns_layout = QHBoxLayout()



        btns_layout.setSpacing(12)



        self.btn_create_user = QPushButton("Créer un utilisateur)



        self.btn_create_user.setProperty("primary", True)



        self.btn_create_user.clicked.connect(self._do_create_user)



        btns_layout.addWidget(self.btn_create_user)



        self.btn_delete_user = QPushButton("Supprimer l'utilisateur")



        self.btn_delete_user.clicked.connect(self._do_delete_user)



        btns_layout.addWidget(self.btn_delete_user)



        layout.addLayout(btns_layout)



        # --- Timer pour mise à  jour automatique ---



        self.timer_users = QTimer(self)



        self.timer_users.timeout.connect(self._refresh_users_list)



        self.timer_users.start(30000)  # 30 seconds



    def _do_save(self):

        ""Enregistre les donnà©es actuelles (envoi ou utilisateur) selon l'onglet actif."""



        try:



            if self.tabs.currentWidget() == self.tab_create:



                self._do_save_envoi()



            elif self.tabs.currentWidget() == self.tab_users:



                self._do_save_user()



        except Exception as e:



            QMessageBox.critical(self, "Erreur", f"à‰chec de l'enregistrement: {e}")



    def _do_save_as(self):

        """Enregistre les donnà©es actuelles sous un nouveau nom (fonctionnalità© limità©e à  l'exportation CSV pour l'instant)."""



        try:



            if self.tabs.currentWidget() == self.tab_list:



                self._export_envois_csv()



        except Exception as e:



            QMessageBox.critical(

                self, "Erreur", f"à‰chec de l'enregistrement sous: {e}"

            )



    def _do_nouveau_envoi(self):

        """Crà©e un nouvel envoi (ligne) vide dans le tableau de suivi.""



        try:



            # Forcer l'onglet Suivi des envois



            self.tabs.setCurrentWidget(self.tab_list)



            row_count = self.table_envois_list.rowCount()



            self.table_envois_list.insertRow(row_count)



            for col in range(self.table_envois_list.columnCount()):



                self.table_envois_list.setItem(

                    row_count, col, QTableWidgetItem("")

                )  # Cellules vides



            self.table_envois_list.scrollToBottom()



        except Exception as e:



            QMessageBox.critical(

                self, "Erreur", f"à‰chec de la crà©ation d'un nouvel envoi: {e}"

            )



    def _do_save_envoi(self):

        """Enregistre les donnà©es du formulaire de crà©ation ou d'à©dition dun envoi."""



        try:



            data = {

                "reference": self.in_ref.text().strip(),

                "description": self.in_desc.text().strip(),

                "expediteur": self.in_expediteur.text().strip(),

                "destinataire": self.in_destinataire.text().strip(),

                "adresse": self.in_adresse.toPlainText().strip(),

                "date_envoi": self.in_date_envoi.dateTime().toString(

                    "yyyy-MM-dd HH:mm:ss"

                ),

                "statut": self.in_statut.currentText(),

                "quantite_prevue": self.in_qte_prevue.value(),

                "quantite_receptionnee": self.in_qte_recue.value(),

                "delai_calcule": self.in_delai_calcule.text().strip(),

                "receptionnaire": self.in_receptionnaire.text().strip(),

                "date_reception": self.in_date_reception.dateTime().toString(

                    "yyyy-MM-dd HH:mm:ss"

                ),

                "commentaire_recep": self.in_commentaire_recep.toPlainText().strip(),

                "etat_recep": self.in_etat_recep.currentText(),

                "poids_kg": self.in_poids_kg.value(),

                "mode_transport": self.in_mode_transport.text().strip(),

                "cout_transport": self.in_cout_transport.value(),

            }



            # Validation simple



            if (

                not data["reference"]

                or not data["expediteur"]

                or not data["destinataire"]

            ):



                QMessageBox.warning(

                    self,

                    "Validation",

                    "Rà©fà©rence, Expéditeur et Destinataire sont requis.,

                )



                return



            # Enregistrement via le data layer



            if self._data_layer:



                envoi_id = self._data_layer.create_envoi(data)



                QMessageBox.information(

                    self, "Succà¨s, f"Envoi crà©à© avec l'ID: {envoi_id}"

                )



                self._refresh_tab()



            else:



                QMessageBox.warning(self, "Erreur", "Data layer non disponible.")



        except Exception as e:



            QMessageBox.critical(

                self, "Erreur", f"à‰chec de l'enregistrement de l'envoi: {e}"

            )



    def _do_save_user(self):

        """Enregistre les donnà©es du nouvel utilisateur (admin).""



        try:



            username = self.in_user.text().strip()



            password = self.in_pass.text().strip()



            niveau = self.in_niveau.currentText()



            # Validation simple



            if not username or not password:



                QMessageBox.warning(

                    self, "Validation", "Identifiant et Mot de passe sont requis."

                )



                return



            # Enregistrement via le gestionnaire d'utilisateurs



            ok, error = self.user_manager.create_user(username, password, niveau)



            if ok:



                QMessageBox.information(

                    self, "Succà¨s, "Utilisateur crà©à© avec succà¨s.

                )



                self._refresh_users_list()



            else:



                QMessageBox.critical(

                    self, "Erreur", f"à‰chec de la crà©ation de l'utilisateur: {error}"

                )



        except Exception as e:



            QMessageBox.critical(

                self, "Erreur", f"à‰chec de l'enregistrement de l'utilisateur: {e}"

            )



    def _do_delete_user(self, username):

        """Supprime l'utilisateur sà©lectionnà© dans la liste."""



        try:



            selected = self.table_users.selectedItems()



            if not selected:



                QMessageBox.warning(

                    self, "Suppression", "Aucun utilisateur sà©lectionnà©.

                )



                return



            username = selected[0].text()



            if username == "admin":



                QMessageBox.warning(

                    self,

                    "Suppression",

                    "L'utilisateur 'admin' ne peut pas être supprimà©.",

                )



                return



            confirm = QMessageBox.question(

                self,

                "Confirmer la suppression",

                f"Êtes-vous sà»r de vouloir supprimer l'utilisateur '{username}' ?",

                QMessageBox.Yes | QMessageBox.No,

            )



            if confirm == QMessageBox.Yes:



                ok, error = self.user_manager.delete_user(username)



                if ok:



                    QMessageBox.information(

                        self, "Succà¨s, "Utilisateur supprimà© avec succà¨s.

                    )



                    self._refresh_users_list()



                else:



                    QMessageBox.critical(

                        self,

                        "Erreur",

                        f"à‰chec de la suppression de l'utilisateur: {error}",

                    )



        except Exception as e:



            QMessageBox.critical(

                self, "Erreur", f"à‰chec de la suppression de l'utilisateur: {e}"

            )



    def _refresh_envois_list(self):

        """Rafraà®chit la liste des envois dans l'onglet Suivi."""



        try:



            envois = self._data_layer.get_all_envois()



            rows, headers = self._convert_envois_to_rows(envois)



            self.table_envois_list.setRowCount(len(rows))



            for row_idx, row in enumerate(rows):



                for col_idx, value in enumerate(row):



                    self.table_envois_list.setItem(

                        row_idx, col_idx, QTableWidgetItem(str(value))

                    )



        except Exception as e:



            QMessageBox.critical(

                self,

                "Erreur",

                f"à‰chec du rafraà®chissement de la liste des envois: {e},

            )



    def _refresh_stats(self):

        """Rafraà®chit les graphiques des statistiques.""



        try:



            # Exemple: Statistiques des envois par statut



            envois = self._data_layer.get_all_envois()



            statuts = {}



            for envoi in envois:



                statut = envoi.statut



                if statut not in statuts:



                    statuts[statut] = 0



                statuts[statut] += 1



            fig, ax = plt.subplots()



            ax.bar(statuts.keys(), statuts.values())



            ax.set_title("Envois par statut")



            ax.set_xlabel("Statut")



            ax.set_ylabel("Nombre d'envois")



            self.graph_stats_envois.figure.clear()



            self.graph_stats_envois.figure.add_subplot(fig.axes[0])



            self.graph_stats_envois.draw()



            # Autres graphiques...



        except Exception as e:



            QMessageBox.critical(

                self, "Erreur", f"à‰chec du rafraà®chissement des statistiques: {e}

            )



    def _refresh_users_list(self):

        """Rafraà®chit la liste des utilisateurs dans l'onglet Admin."""



        try:



            users = self.user_manager.get_users()



            self.table_users.setRowCount(len(users))



            for row_idx, user_data in enumerate(users):



                for col_idx, value in enumerate(user_data):



                    self.table_users.setItem(

                        row_idx, col_idx, QTableWidgetItem(str(value))

                    )



        except Exception as e:



            QMessageBox.critical(

                self,

                "Erreur",

                f"à‰chec du rafraà®chissement de la liste des utilisateurs: {e},

            )



    def _apply_filter(self):

        """Applique le filtre sur la liste des envois."""



        try:



            ref_filter = self.in_filter_ref.text().strip()



            desc_filter = self.in_filter_desc.text().strip()



            statut_filter = self.in_filter_statut.currentText()



            envois = self._data_layer.get_all_envois()



            filtered_envois = [

                envoi

                for envoi in envois

                if (

                    ref_filter in envoi.reference

                    and desc_filter in envoi.description

                    and (statut_filter == "Tous" or envoi.statut == statut_filter)

                )

            ]



            rows, headers = self._convert_envois_to_rows(filtered_envois)



            self.table_envois_list.setRowCount(len(rows))



            for row_idx, row in enumerate(rows):



                for col_idx, value in enumerate(row):



                    self.table_envois_list.setItem(

                        row_idx, col_idx, QTableWidgetItem(str(value))

                    )



        except Exception as e:



            QMessageBox.critical(

                self, "Erreur", f"à‰chec de l'application du filtre: {e}"

            )



    def _clear_filter(self):

        """Efface le filtre sur la liste des envois."""



        try:



            self.in_filter_ref.clear()



            self.in_filter_desc.clear()



            self.in_filter_statut.setCurrentIndex(0)



            self._refresh_envois_list()



        except Exception as e:



            QMessageBox.critical(

                self, "Erreur", f"à‰chec de l'effacement du filtre: {e}"

            )



    def _export_envois_csv(self):

        """Exporte la liste des envois au format CSV."""



        try:



            options = QFileDialog.Options()



            file_name, _ = QFileDialog.getSaveFileName(

                self,

                "Enregistrer sous",

                "",

                "Fichiers CSV (*.csv);;Tous les fichiers (*)",

                options=options,

            )



            if not file_name:



                return



            if not file_name.endswith(".csv"):



                file_name += ".csv"



            with open(file_name, "w", newline="", encoding="utf-8-sig") as csvfile:



                writer = csv.writer(

                    csvfile, delimiter=";", quotechar='"', quoting=csv.QUOTE_MINIMAL

                )



                # à‰crire les en-têtes



                writer.writerow(

                    [

                        "ID",

                        "Type",

                        "Rà©fà©rence,

                        "Description",

                        "Expéditeur,

                        "Destinataire",

                        "Adresse",

                        "Date d'envoi",

                        "Statut",

                        "Qté prévue,

                        "Qté reçue,

                        "Écart,

                        "Délai (calculà©),

                        "Réceptionnaire,

                        "Date de rà©ception,

                        "Commentaire réception,

                        "État réception,

                        "Date prévue,

                        "Poids (kg)",

                        "Transporteur",

                        "Mode",

                        "Coût transport,

                    ]

                )



                # à‰crire les donnà©es



                for envoi in self._data_layer.get_all_envois():



                    writer.writerow(

                        [

                            envoi.id,

                            envoi.type_envoi,

                            envoi.reference,

                            envoi.description,

                            envoi.expediteur,

                            envoi.destinataire,

                            envoi.adresse,

                            (

                                envoi.date_envoi.strftime("%Y-%m-%d %H:%M:%S")

                                if envoi.date_envoi

                                else ""

                            ),

                            envoi.statut,

                            envoi.quantite_prevue,

                            envoi.quantite_receptionnee,

                            envoi.delai_calcule,

                            envoi.receptionnaire,

                            (

                                envoi.date_reception.strftime("%Y-%m-%d %H:%M:%S")

                                if envoi.date_reception

                                else ""

                            ),

                            envoi.commentaire_recep,

                            envoi.etat_recep,

                            envoi.date_prevue,

                            envoi.poids_kg,

                            envoi.transporteur,

                            envoi.mode_transport,

                            envoi.cout_transport,

                        ]

                    )



            QMessageBox.information(self, "Succà¨s, "Exportation terminà©e.)



        except Exception as e:



            QMessageBox.critical(self, "Erreur", f"à‰chec de l'exportation CSV: {e}")



    def _import_envois_csv(self):

        """Importe une liste d'envois depuis un fichier CSV."""



        try:



            options = QFileDialog.Options()



            file_name, _ = QFileDialog.getOpenFileName(

                self,

                "Ouvrir un fichier CSV",

                "",

                "Fichiers CSV (*.csv);;Tous les fichiers (*)",

                options=options,

            )



            if not file_name:



                return



            with open(file_name, "r", newline="", encoding="utf-8") as csvfile:



                reader = csv.DictReader(csvfile, delimiter=";")



                for row in reader:



                    # Créer un dictionnaire pour chaque envoi



                    envoi_data = {

                        reference": row["Rà©fà©rence],

                        "description": row["Description"],

                        "expediteur": row["Expéditeur],

                        "destinataire": row["Destinataire"],

                        "adresse": row["Adresse"],

                        "date_envoi": row["Date d'envoi"],

                        "statut": row["Statut"],

                        "quantite_prevue": row["Qté prévue],

                        "quantite_receptionnee": row["Qté reçue],

                        "delai_calcule": row["Délai (calculà©)],

                        "receptionnaire": row["Réceptionnaire],

                        "date_reception": row["Date de rà©ception],

                        "commentaire_recep": row["Commentaire réception],

                        "etat_recep": row["État réception],

                        "date_prevue": row["Date prévue],

                        "poids_kg": row["Poids (kg)"],

                        "transporteur": row["Transporteur"],

                        "mode_transport": row["Mode"],

                        "cout_transport": row["Coût transport],

                    }



                    # Enregistrer via le data layer



                    self._data_layer.create_envoi(envoi_data)



            QMessageBox.information(self, "Succà¨s, "Importation terminà©e.)



            self._refresh_envois_list()



        except Exception as e:



            QMessageBox.critical(self, "Erreur", f"à‰chec de l'importation CSV: {e}")



    def _show_error(self, message):

        """Affiche un message d'erreur."""



        QMessageBox.critical(self, "Erreur", message)



    def _show_info(self, message):

        """Affiche un message d'information."""



        QMessageBox.information(self, "Information", message)

