# -*- coding: utf-8 -*-
# main_app.py  — Version renforcée (SQLite local + Supabase optionnel + PyQt5)

from pathlib import Path
print("Dossier du script :", Path(__file__).resolve().parent)

import sys, os, csv, hashlib, glob, threading, queue, time
from datetime import datetime, timedelta, date

from gestion import apply_role              # ← doit exister dans gestion.py
from datastore_sqlite import DataStore      # ← stockage local (roma.db)

# ----- .env (SUPABASE_URL / SUPABASE_ANON_KEY) -----
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass  # facultatif

# --------------------- Qt ---------------------
from PyQt5.QtCore import Qt, QSettings, QSize, QTimer
from PyQt5.QtGui import QPixmap, QColor, QBrush, QImage, QPainter, QFont
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QDialog, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QHBoxLayout, QFormLayout, QTabWidget, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QComboBox, QFileDialog, QInputDialog, QFrame,
    QGraphicsDropShadowEffect, QCheckBox, QToolBar, QTextEdit
)

# ----------------- Matplotlib (embedding) -----------------
import matplotlib
matplotlib.use("Qt5Agg")
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
import matplotlib.pyplot as plt

# ----------------- PDF (reportlab) -----------------
try:
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Spacer
    from reportlab.lib import colors
    HAS_PDF = True
except Exception:
    HAS_PDF = False

# ----------------- Excel (xlsxwriter) -----------------
try:
    import xlsxwriter
    HAS_XLSX = True
except Exception:
    xlsxwriter = None
    HAS_XLSX = False

# =========================== Constantes / Schéma ===========================
CURRENCY = "USD $"
DEFAULT_ALERT_COST_PER_KG = 2000.0

# Table/Colonnes pour ENVOIS (avec tolérances/aliases)
T_ENVOIS = "envois"
ENVOIS_FIELDS = {
    "id": ("id",),
    "type": ("type_envoi", "type"),
    "description": ("description", "desc"),
    "expediteur": ("expediteur", "sender"),
    "destinataire": ("destinataire", "recipient"),
    "adresse": ("adresse", "address"),
    "date_envoi": ("date_envoi", "dateDepart", "sent_at"),
    "statut": ("statut", "status"),
    "q_prev": ("quantite_prevue", "qte_prevue", "qprev"),
    "q_rec": ("quantite_receptionnee", "qte_receptionnee", "qrec"),
    "ecart": ("ecart", "delta"),
    "receptionnaire": ("receptionnaire", "receiver"),
    "date_reception": ("date_reception", "received_at"),
    "commentaire_recep": ("commentaire_recep", "comment"),
    "etat_recep": ("etat_recep", "state"),
    "date_prevue": ("date_prevue", "deadline_at"),
    "poids_kg": ("poids_kg", "poids", "weight_kg"),
    "transporteur": ("transporteur", "carrier"),
    "mode": ("mode_transport", "mode"),
    "cout": ("cout_transport", "cout", "cost_transport"),
}

ENVOIS_HEADERS = [
    "ID","Type","Description","Expéditeur","Destinataire","Adresse",
    "Date d'envoi","Statut","Qté prévue","Qté reçue","Écart",
    "Délai (calculé)","Réceptionnaire","Date de réception",
    "Commentaire réception","État réception","Date prévue",
    "Poids (kg)","Transporteur","Mode","Coût transport"
]

# Table/Colonnes pour UTILISATEURS (avec tolérances/aliases)
T_USERS = "utilisateurs"
USERS_FIELDS = {
    "username": ("username", "login", "user"),
    "password": ("password", "pwd_hash"),
    "niveau": ("niveau_acces", "level", "role"),
    "created": ("creation_date", "created"),
}

# =========================== Outils généraux ===========================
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
        return f"{float(v):,.0f} {CURRENCY}".replace(",", " ")
    except Exception:
        return f"{v} {CURRENCY}"

def now_str():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def parse_date(s, fmts=("%%Y-%%m-%%d %%H:%%M:%%S","%%Y-%%m-%%d")):
    if not s:
        return None
    for f in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(str(s), f)
        except Exception:
            continue
    return None

def is_overdue(date_envoi_str, date_prev_str):
    try:
        if not date_prev_str:
            return False
        date_prev = parse_date(date_prev_str)
        return bool(date_prev and datetime.now() > date_prev)
    except Exception:
        return False

def pick(data: dict, *candidates, default=None):
    for k in candidates:
        if k in data and data[k] not in (None, ""):
            return data[k]
    return default

def ensure_str(x):
    return "" if x is None else str(x)

# =========================== Supabase (optionnel) ===========================
SUPABASE_URL = os.getenv("SUPABASE_URL", "").strip()
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY", "").strip()
HAS_SB_CONF = bool(
    SUPABASE_URL.startswith("https://") and
    len(SUPABASE_ANON_KEY.split(".")) == 3
)

try:
    from supabase import create_client  # supabase-py v2
    _SUPABASE_AVAILABLE = True
except Exception:
    _SUPABASE_AVAILABLE = False
    create_client = None

class SupabaseManager:
    """Client cloud (facultatif). Si indisponible → self.sb = None."""
    def __init__(self):
        self.sb = None
        self._rt_q = queue.Queue()
        self._stop = threading.Event()
        self._rt_ok = False

        if not (_SUPABASE_AVAILABLE and HAS_SB_CONF):
            print("[Supabase] Non configuré ou librairie absente. L’app fonctionne sans cloud.")
            return

        try:
            self.sb = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)
        except Exception as e:
            print("[Supabase] create_client a échoué:", e)
            self.sb = None
            return

        try:
            ch = (self.sb.channel("envois_changes")
                  .on("postgres_changes",
                      {"event": "*", "schema": "public", "table": T_ENVOIS},
                      lambda payload: self._rt_q.put(payload))
                  .subscribe())
            self._rt_ok = True
            threading.Thread(target=self._keepalive, daemon=True).start()
        except Exception as e:
            print("[Supabase] Realtime indisponible:", e)

    def _keepalive(self):
        while not self._stop.is_set():
            time.sleep(0.5)

    def close(self):
        self._stop.set()

# =========================== UI: Widgets dessinés ===========================
class CoverLabel(QLabel):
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
        pen = p.pen(); pen.setColor(QColor("#2563FF")); pen.setWidth(1); p.setPen(pen)
        p.drawRoundedRect(rect.adjusted(0, 0, -1, -1), 12, 12)
        if self._pm:
            scaled = self._pm.scaled(rect.size(), Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
            x = rect.x() + (rect.width() - scaled.width()) // 2
            y = rect.y() + (rect.height() - scaled.height()) // 2
            p.drawPixmap(x, y, scaled)
        else:
            p.setPen(QColor("#94A3B8"))
            font = QFont(self.font()); font.setPointSize(font.pointSize() + 1); p.setFont(font)
            p.drawText(rect, Qt.AlignCenter, self._hint)
        p.end()

class HeroWithLogo(QWidget):
    def __init__(self, parent=None, hint_bg="Place login-hero.jpg / login-hero.png", hint_logo="Place logo-fixed.png"):
        super().__init__(parent)
        self._bg = None
        self._logo = None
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
            p = QPainter(out); p.setRenderHint(QPainter.SmoothPixmapTransform, True)
            p.drawImage(0, 0, img); p.end()
            img = out
        self._logo = img if not img.isNull() else None
        self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        rect = self.rect()
        p.fillRect(rect, Qt.white)
        pen = p.pen(); pen.setColor(QColor("#2563FF")); pen.setWidth(1); p.setPen(pen)
        p.drawRoundedRect(rect.adjusted(0, 0, -1, -1), 12, 12)

        if self._bg:
            bg = self._bg.scaled(rect.size(), Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
            bx = rect.x() + (rect.width() - bg.width()) // 2
            by = rect.y() + (rect.height() - bg.height()) // 2
            p.drawPixmap(bx, by, bg)
        else:
            p.setPen(QColor("#94A3B8"))
            p.drawText(rect, Qt.AlignCenter, self._hint_bg)

        margin = int(min(rect.width(), rect.height()) * 0.07)
        card = rect.adjusted(margin, margin, -margin, -margin)
        shadow = QColor(0, 0, 0, 45)
        p.setBrush(shadow); p.setPen(Qt.NoPen)
        p.drawRoundedRect(card.adjusted(4, 6, 4, 8), 20, 20)
        p.setBrush(QColor("white")); p.setPen(QColor("#E5E7EB"))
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

# ----------------------------- Style (QSS) ----------------------------------
APP_QSS = """
* { font-family:'Segoe UI','Inter',Arial; font-size:12px; color:#12263F; }
QMainWindow { background:#F8FAFF; }
QFrame#cardX, QFrame#loginCard { background:#FFFFFF; border:1px solid #2563FF; border-radius:12px; }
QLineEdit, QComboBox, QTextEdit { background:white; border:1px solid #2563FF; border-radius:10px; padding:8px 10px; }
QCheckBox { padding:2px; }
QPushButton[primary="true"]{ background:#2563FF; color:white; border:none; border-radius:10px; padding:10px 14px; }
QPushButton[primary="true"]:hover{ background:#1F49E7; }
QPushButton[secondary="true"]{ background:#EEF4FF; color:#1F2A44; border:1px solid #BFD2FF; border-radius:10px; padding:9px 13px; }
QLabel[hint="true"]{ color:#6B7A90; }
QTableWidget{ background:white; border:1px solid #E7ECF3; border-radius:12px; gridline-color:#EFF3FA; }
QHeaderView::section{ background:#F3F7FF; color:#334155; border:0; border-bottom:1px solid #E7ECF3; padding:8px; }
"""

# =========================== Dialog Login ===========================
class LoginDialog(QDialog):
    def __init__(self, fb):   # ← fb = DataStore OU SupabaseManager
        super().__init__()
        self.fb = fb
        self.setWindowTitle("Connexion — Logistics")
        self.setMinimumSize(980, 580)
        self.setStyleSheet(APP_QSS)
        self._build_ui()

    def _shadow(self, w):
        eff = QGraphicsDropShadowEffect(self); eff.setBlurRadius(24); eff.setOffset(0,8); eff.setColor(QColor(17,24,39,30)); w.setGraphicsEffect(eff)

    def _primary_btn(self, txt):
        b = QPushButton(txt); b.setProperty("primary", True); return b

    # --- RÉSOLUTION DE RESSOURCES (compatible PyInstaller onefile) ---
    def _resource_bases(self):
        """
        Retourne, par priorité, tous les répertoires à fouiller pour trouver des fichiers
        (dossier temporaire PyInstaller, dossier de l'exe/script, assets/, cwd, etc.).
        """
        bases = []

        # 1) Répertoire temporaire de PyInstaller (mode -F)
        base_meipass = getattr(sys, "_MEIPASS", None)
        if base_meipass:
            bases += [base_meipass, os.path.join(base_meipass, "assets")]

        # 2) Répertoire de l'exécutable / script
        here = os.path.dirname(os.path.abspath(sys.argv[0]))
        bases += [here, os.path.join(here, "assets")]

        # 3) Répertoire courant (si lancé depuis un terminal)
        cwd = os.getcwd()
        bases += [cwd, os.path.join(cwd, "assets")]

        # 4) Répertoires "habituels" additionnels
        extras = ["", "logistics-app", "images", "img", "res", "resources"]
        out = []
        for b in bases:
            out.append(b)
            for e in extras:
                if e:
                    out.append(os.path.join(b, e))

        # Déduplique en conservant l'ordre
        seen, ordered = set(), []
        for p in out:
            if p not in seen:
                seen.add(p)
                ordered.append(p)
        return ordered

    def _find_any(self, patterns):
        """
        Cherche le premier fichier qui matche l'une des patterns
        (nom exact, glob simple, glob récursif) dans toutes les bases.
        """
        for base in self._resource_bases():
            for pat in patterns:
                # chemin exact
                p = os.path.join(base, pat)
                if os.path.isfile(p):
                    return p
                # glob à ce niveau
                for hit in glob.glob(os.path.join(base, pat)):
                    if os.path.isfile(hit):
                        return hit
                # glob récursif
                for hit in glob.glob(os.path.join(base, "**", pat), recursive=True):
                    if os.path.isfile(hit):
                        return hit
        return ""

    def _build_ui(self):
        root = QHBoxLayout(self); root.setContentsMargins(14,14,14,14); root.setSpacing(12)

        # Colonne gauche
        left = QFrame(); left.setObjectName("loginCard"); self._shadow(left)
        root.addWidget(left, 3)
        vl = QVBoxLayout(left); vl.setContentsMargins(18,18,18,18); vl.setSpacing(12)
        title = QLabel("Bienvenue"); title.setStyleSheet("font-size:22px;font-weight:800;")
        hint  = QLabel("Connectez-vous pour accéder au tableau de bord"); hint.setProperty("hint", True)
        vl.addWidget(title); vl.addWidget(hint)

        self.hero = CoverLabel(parent=self)
        vl.addWidget(self.hero, 1)
        hero_path = self._find_any(["login-hero.jpg", "login-hero.png", "login-hero.jpeg", "bg*.png", "bg*.jpg"])
        self.hero.setPixmapSrc(hero_path)

        # Colonne droite
        right = QFrame(); right.setObjectName("loginCard"); self._shadow(right)
        root.addWidget(right, 2)
        vr = QVBoxLayout(right); vr.setContentsMargins(18,18,18,18); vr.setSpacing(10)

        form = QFormLayout(); form.setLabelAlignment(Qt.AlignLeft)
        self.in_user = QLineEdit(); self.in_user.setPlaceholderText("Identifiant")
        self.in_pass = QLineEdit(); self.in_pass.setPlaceholderText("Mot de passe"); self.in_pass.setEchoMode(QLineEdit.Password)
        form.addRow(QLabel("Identifiant"), self.in_user)
        form.addRow(QLabel("Mot de passe"), self.in_pass)
        vr.addLayout(form)

        self.chk_rem = QCheckBox("Se souvenir de moi"); self.chk_rem.setChecked(True); vr.addWidget(self.chk_rem)
        self.btn_login = self._primary_btn("Se connecter"); self.btn_login.clicked.connect(self._do_login); vr.addWidget(self.btn_login)

        self.hero_with_logo = HeroWithLogo(parent=self)
        vr.addWidget(self.hero_with_logo, 1)
        self.hero_with_logo.setBackgroundPixmap(hero_path)

        logo_path = self._find_any(["logo-fixed.png", "logo.png", "logo.jpg", "logo*.png", "logo*.jpg", "**/logo*"])
        self.hero_with_logo.setLogoImage(logo_path)

        s = QSettings("ROMA", "GestionEnvois")
        self.in_user.setText(s.value("last_user", ""))

        # [RT] Alerte si backend cloud absent
        if not getattr(self.fb, "sb", None):
            lab = QLabel("Mode hors-ligne: backend non configuré.\nL'interface s'ouvre mais les données ne seront pas persistées.")
            lab.setProperty("hint", True)
            vr.addWidget(lab)

    def _do_login(self):
        user = self.in_user.text().strip()
        pwd  = self.in_pass.text().strip()

        # Pas de backend cloud → autoriser "admin/admin" pour tester l'UI avec SQLite
        if not getattr(self.fb, "sb", None):
            if user == "admin" and pwd == "admin":
                self.user_level = 1
                self.username = "admin"
                if self.chk_rem.isChecked():
                    QSettings("ROMA","GestionEnvois").setValue("last_user", user)
                self.accept()
                return
            QMessageBox.warning(self, "Login", "Backend absent. Utilise admin/admin pour test UI.")
            return

        # Si tu actives Supabase un jour :
        ok, level = self.fb.check_login(user, pwd)
        if not ok:
            QMessageBox.warning(self, "Login", "Identifiants invalides")
            return

        self.user_level = int(level or 0)
        if self.chk_rem.isChecked():
            QSettings("ROMA", "GestionEnvois").setValue("last_user", user)
        self.username = user
        self.accept()

# =========================== Main Window ===========================
class MainWindow(QMainWindow):
    def __init__(self, fb, level: int, username: str):
        super().__init__()
        self.fb = fb
        self.user_level = int(level or 0)
        self.username = username

        self.setWindowTitle("Gestion des Envois")
        self.resize(1380, 900)
        self.setStyleSheet(APP_QSS)
        self.alert_cost_per_kg = DEFAULT_ALERT_COST_PER_KG

        # Rôle par défaut au démarrage (opérateur)
        self.is_admin = False
        apply_role(self, 0)
        self.setWindowTitle("Gestion des Envois — OPÉRATEUR")

        # Tabs
        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        self.tab_dash   = QWidget()
        self.tab_create = QWidget()
        self.tab_list   = QWidget()
        self.tab_stats  = QWidget()
        self.tab_users  = QWidget()

        self.tabs.addTab(self.tab_dash,   "Tableau de bord")
        self.tabs.addTab(self.tab_create, "Créer un envoi")
        self.tabs.addTab(self.tab_list,   "Suivi des envois")
        self.tabs.addTab(self.tab_stats,  "Statistiques")
        self.tabs.addTab(self.tab_users,  "Utilisateurs")

        self._inject_topbar()
        self._build_dashboard()
        self._build_create()
        self._build_list()
        self._build_stats()
        self._build_users()

        # Appliquer rôle réel
        apply_role(self, self.user_level)
        self.setWindowTitle(f"Gestion des Envois — {'ADMIN' if self.is_admin else 'OPÉRATEUR'}")

        # Rafraîchissements
        self.tabs.currentChanged.connect(self._refresh_tab)
        self._refresh_tab()

        # [RT] Timer pour poller la file realtime sans bloquer
        self._rt_timer = QTimer(self)
        self._rt_timer.timeout.connect(self._poll_realtime)
        self._rt_timer.start(400)

    # [RT] lit la queue d’évènements et rafraîchit l’onglet visible
    def _poll_realtime(self):
        q = getattr(self.fb, "_rt_q", None)
        if not q:
            return
        changed = False
        try:
            while True:
                _ = q.get_nowait()
                changed = True
        except Exception:
            pass
        if changed:
            self._refresh_tab()

    # --- helpers UI
    def _shadowize(self, w, blur=24):
        eff = QGraphicsDropShadowEffect(self); eff.setBlurRadius(blur); eff.setOffset(0,8); eff.setColor(QColor(17,24,39,30)); w.setGraphicsEffect(eff)

    def _card(self):
        c = QFrame(); c.setObjectName("cardX"); self._shadowize(c); return c

    def _primary_btn(self, t):
        b = QPushButton(t); b.setProperty("primary", True); return b

    def _kpi_card(self, title, accent="#2563FF"):
        card = self._card(); lay = QVBoxLayout(card); lay.setContentsMargins(14,12,14,12); lay.setSpacing(4)
        top = QHBoxLayout(); t = QLabel(title); t.setStyleSheet("color:#6B7A90;font-size:12px;")
        dot = QLabel(); dot.setFixedSize(8,8); dot.setStyleSheet(f"background:{accent};border-radius:4px;")
        top.addWidget(t); top.addStretch(1); top.addWidget(dot); val = QLabel("0"); val.setStyleSheet("color:#12263F;font-size:28px;font-weight:800;")
        lay.addLayout(top); lay.addWidget(val); return card, val

    def _inject_topbar(self):
        tb = QToolBar(); tb.setMovable(False); tb.setFloatable(False); tb.setStyleSheet("QToolBar{background:#F7F9FC;border:0;padding:4px 8px;}")
        avatar = QPushButton(self.username.upper() if self.username else "USER"); avatar.setProperty("secondary", True)
        avatar.setStyleSheet("QPushButton[secondary='true']{padding:6px 10px;border-radius:999px;background:#EDF2FF;color:#1D2B4D;}"); avatar.setDisabled(True)
        tb.addWidget(QWidget()); tb.addWidget(avatar); self.addToolBar(tb)

    # ---------------- Dashboard ----------------
    def _build_dashboard(self):
        w = self.tab_dash; root = QVBoxLayout(w); root.setContentsMargins(18,12,18,18); root.setSpacing(12)
        row = QHBoxLayout(); root.addLayout(row)
        self.k1c, self.k1v = self._kpi_card("Total", "#CBD5E1")
        self.k2c, self.k2v = self._kpi_card("En cours", "#60A5FA")
        self.k3c, self.k3v = self._kpi_card("Clôturés", "#22C55E")
        self.k4c, self.k4v = self._kpi_card("En retard", "#EF4444")
        self.k5c, self.k5v = self._kpi_card("Action requise", "#F59E0B")
        self.k6c, self.k6v = self._kpi_card(f"Coût total (30 j)", "#7C3AED")
        for c in (self.k1c,self.k2c,self.k3c,self.k4c,self.k5c,self.k6c): row.addWidget(c)

        card = self._card(); root.addWidget(card, 1); v = QVBoxLayout(card); v.setContentsMargins(14,14,14,14); v.addWidget(QLabel("Activité (30 jours)"))
        self.fig_d = plt.figure(figsize=(8,3), facecolor="#FFFFFF"); self.canvas_d = FigureCanvas(self.fig_d); v.addWidget(self.canvas_d, 1)

    def _daily_count(self, rows, headers, days):
        try: i_date = headers.index("Date d'envoi")
        except ValueError: i_date = 6
        today = datetime.now().date(); start = today - timedelta(days=days-1)
        bucket = { (start+timedelta(days=i)): 0 for i in range(days) }
        for r in rows:
            d = parse_date(r[i_date])
            if d:
                dd = d.date()
                if start <= dd <= today: bucket[dd] += 1
        labels = [(start+timedelta(days=i)).strftime("%d/%m") for i in range(days)]
        values = [bucket[start+timedelta(days=i)] for i in range(days)]
        return labels, values

    def _cost_on_day(self, row, idx):
        d = parse_date(row[idx["date_envoi"]])
        if d:
            today = datetime.now().date(); start = today - timedelta(days=29)
            if start <= d.date() <= today:
                return to_float(row[idx["cout"]], 0.0)
        return 0.0

    def _refresh_dashboard(self):
        rows, headers = self.fb.get_all_envois(); idx = self._idx(headers)
        total = len(rows); clos = sum(1 for r in rows if str(r[idx["statut"]]).lower() == "clôturé")
        action = sum(1 for r in rows if "action" in str(r[idx["statut"]]).lower())
        late = sum(1 for r in rows if is_overdue(r[idx["date_envoi"]], r[idx["date_prev"]]) and str(r[idx["statut"]]).lower() != "clôturé")
        encours = total - clos
        self.k1v.setText(str(total)); self.k2v.setText(str(encours)); self.k3v.setText(str(clos)); self.k4v.setText(str(late)); self.k5v.setText(str(action))
        cost_30 = sum(self._cost_on_day(r, idx) for r in rows)
        self.k6v.setText(fmt_money(cost_30))

        _, values = self._daily_count(rows, headers, 30); self.fig_d.clear(); ax = self.fig_d.add_subplot(111)
        ax.plot(values, linewidth=2.2, color="#2563FF"); ax.fill_between(range(len(values)), values, color="#2563FF", alpha=0.10)
        ax.grid(axis='y', color="#EEF2F8"); ax.set_facecolor("#FFFFFF"); self.fig_d.patch.set_facecolor("#FFFFFF"); self.canvas_d.draw()

    # ---------------- Créer un envoi ----------------
    def _build_create(self):
        root = QVBoxLayout(self.tab_create); root.setContentsMargins(18,12,18,18); root.setSpacing(12)
        card = self._card(); root.addWidget(card); form = QFormLayout(card); form.setContentsMargins(18,18,18,18); form.setSpacing(10)

        self.in_id = QLineEdit(); self.in_id.setPlaceholderText("Laisser vide pour auto")
        self.in_type = QComboBox(); self.in_type.addItems(["Pièces","Machines","Autre"])
        self.in_desc = QLineEdit(); self.in_desc.setPlaceholderText("Description détaillée")
        self.in_qprev = QLineEdit(); self.in_qprev.setPlaceholderText("Quantité prévue")
        self.in_exped = QLineEdit(); self.in_exped.setPlaceholderText("Nom expéditeur")
        self.in_dest = QLineEdit(); self.in_dest.setPlaceholderText("Nom destinataire")
        self.in_addr = QLineEdit(); self.in_addr.setPlaceholderText("Adresse de destination")
        self.in_prevdate = QLineEdit(); self.in_prevdate.setPlaceholderText("Date prévue (YYYY-MM-DD HH:MM:SS)")
        self.in_delay = QLineEdit(); self.in_delay.setPlaceholderText("Nombre de jours (optionnel)")
        self.in_poids = QLineEdit(); self.in_poids.setPlaceholderText("Poids en kg (ex: 123.4)")
        self.in_transp = QLineEdit(); self.in_transp.setPlaceholderText("Transporteur")
        self.in_mode = QComboBox(); self.in_mode.addItems(["Route","Mer","Air","Rail","Autre"])
        self.in_cout = QLineEdit(); self.in_cout.setPlaceholderText(f"Coût du transport ({CURRENCY})")

        form.addRow("ID (laisser vide pour auto)", self.in_id)
        form.addRow("Type de matériel", self.in_type)
        form.addRow("Description", self.in_desc)
        form.addRow("Quantité prévue", self.in_qprev)
        form.addRow("Expéditeur", self.in_exped)
        form.addRow("Destinataire", self.in_dest)
        form.addRow("Adresse", self.in_addr)
        form.addRow("Date de livraison prévue", self.in_prevdate)
        form.addRow("Délai (jours)", self.in_delay)
        form.addRow("Poids (kg)", self.in_poids)
        form.addRow("Transporteur", self.in_transp)
        form.addRow("Mode de transport", self.in_mode)
        form.addRow(f"Coût transport ({CURRENCY})", self.in_cout)

        btns = QHBoxLayout(); btns.addStretch(1)
        self.bt_save = self._primary_btn("Sauvegarder l'envoi"); self.bt_save.clicked.connect(self._create_envoi); btns.addWidget(self.bt_save)
        root.addLayout(btns)

    def _create_envoi(self):
        try:
            envoi_id = self.in_id.text().strip() or f"ENVOI-{int(datetime.now().timestamp())}"
            type_envoi = self.in_type.currentText()
            desc = self.in_desc.text().strip()
            qprev_text = self.in_qprev.text().strip()
            exp = self.in_exped.text().strip(); dest = self.in_dest.text().strip(); addr = self.in_addr.text().strip()
            dprev = self.in_prevdate.text().strip(); delay = self.in_delay.text().strip()
            poids = to_float(self.in_poids.text().strip(), 0.0)
            transp = self.in_transp.text().strip(); mode = self.in_mode.currentText(); cout = to_float(self.in_cout.text().strip(), 0.0)

            if not type_envoi or qprev_text=="" or not exp or not dest:
                QMessageBox.warning(self, "Champs manquants", "Complète au moins Type, Qté prévue, Expéditeur, Destinataire."); return
            qprev = safe_int(qprev_text, 0)

            if not dprev and delay:
                try:
                    days = int(delay); dprev = (datetime.now()+timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
                except ValueError:
                    QMessageBox.warning(self, "Délai", "Le délai doit être un nombre de jours."); return
            elif dprev and not parse_date(dprev):
                QMessageBox.warning(self, "Date prévue", "Format attendu: YYYY-MM-DD ou YYYY-MM-DD HH:MM:SS"); return

            payload = {
                "id": envoi_id, "type_envoi": type_envoi, "description": desc,
                "quantite_prevue": qprev, "quantite_receptionnee": 0, "ecart": qprev,
                "expediteur": exp, "destinataire": dest, "adresse": addr,
                "date_envoi": now_str(),
                "statut": "En attente", "receptionnaire": "", "date_reception": "",
                "etat_recep": "", "commentaire_recep": "", "date_prevue": dprev,
                "poids_kg": poids, "transporteur": transp, "mode_transport": mode, "cout_transport": cout
            }
            ok, err = self.fb.create_envoi(payload)
            if ok:
                QMessageBox.information(self, "Succès", f"Envoi {envoi_id} créé."); self._refresh_tab()
                for w in (self.in_id,self.in_desc,self.in_qprev,self.in_exped,self.in_dest,self.in_addr,self.in_prevdate,self.in_delay,self.in_poids,self.in_transp,self.in_cout):
                    w.clear()
            else:
                QMessageBox.critical(self, "Erreur", f"Impossible de créer: {err}")
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Création impossible: {e}")

    # ---------------- Suivi ----------------
    def _idx(self, headers):
        H = {h.lower(): i for i, h in enumerate(headers)}
        return {
            "id": H.get("id",0), "statut": H.get("statut",7), "date_envoi": H.get("date d'envoi",6),
            "date_prev": H.get("date prévue",16), "ecart": H.get("écart",10), "qprev": H.get("qté prévue",8),
            "qrec": H.get("qté reçue",9), "dest": H.get("destinataire",4), "delai": H.get("délai (calculé)",11),
            "date_recep": H.get("date de réception",13), "cout": H.get("coût transport",20), "poids": H.get("poids (kg)",17),
            "transp": H.get("transporteur",18), "mode": H.get("mode",19)
        }

    def _build_list(self):
        root = QVBoxLayout(self.tab_list); root.setContentsMargins(18,12,18,18); root.setSpacing(12)
        filter_card = self._card(); root.addWidget(filter_card)
        fl = QHBoxLayout(filter_card); fl.setContentsMargins(12,12,12,12)
        self.search = QLineEdit(); self.search.setPlaceholderText("Recherche (ID, destinataire, transporteur, etc.)")
        self.filter_statut = QComboBox(); self.filter_statut.addItems(["Tous","En attente","Clôturé","Action requise"])
        self.filter_mode = QComboBox(); self.filter_mode.addItems(["Tous","Route","Mer","Air","Rail","Autre"])
        self.filter_transp = QComboBox(); self.filter_transp.addItem("Tous")
        btn = self._primary_btn("Rechercher"); btn.clicked.connect(self._populate_list)
        fl.addWidget(QLabel("Filtres :")); fl.addWidget(self.search,5); fl.addWidget(self.filter_statut,2); fl.addWidget(self.filter_mode,2); fl.addWidget(self.filter_transp,2); fl.addWidget(btn)

        table_card = self._card(); root.addWidget(table_card, 1); v = QVBoxLayout(table_card); v.setContentsMargins(12,12,12,12)
        self.table = QTableWidget(); v.addWidget(self.table)

        act = QHBoxLayout(); act.addStretch(1)
        self.btn_rec = self._primary_btn("Marquer reçu"); self.btn_rec.clicked.connect(self._mark_received)
        self.btn_del = self._primary_btn("Supprimer"); self.btn_del.clicked.connect(self._delete_envoi)
        self.btn_csv = self._primary_btn("Export CSV"); self.btn_csv.clicked.connect(self._export_csv)
        self.btn_pdf = self._primary_btn("Export PDF"); self.btn_pdf.clicked.connect(self._export_pdf)
        self.btn_late = self._primary_btn("Vérifier retards"); self.btn_late.clicked.connect(self._check_late)
        for b in (self.btn_rec,self.btn_del,self.btn_csv,self.btn_pdf,self.btn_late): act.addWidget(b)
        root.addLayout(act)

    def _populate_list(self):
        rows, headers = self.fb.get_all_envois(); idx = self._idx(headers)
        transports = sorted({ str(r[idx["transp"]]).strip() for r in rows if str(r[idx["transp"]]).strip() })
        cur_t = self.filter_transp.currentText() if self.filter_transp.count()>0 else "Tous"
        self.filter_transp.clear(); self.filter_transp.addItem("Tous"); [self.filter_transp.addItem(t) for t in transports]
        if cur_t in transports or cur_t=="Tous": self.filter_transp.setCurrentText(cur_t)

        term = self.search.text().lower().strip(); filt = self.filter_statut.currentText(); mode_sel = self.filter_mode.currentText(); transp_sel = self.filter_transp.currentText()
        data = []
        for r in rows:
            statut = str(r[idx["statut"]])
            ok = (filt=="Tous" or statut==filt)
            if ok and term:
                ok = term in " ".join([str(x) for x in r]).lower()
            if ok and mode_sel!="Tous":
                ok = str(r[idx["mode"]]).strip().lower()==mode_sel.lower()
            if ok and transp_sel!="Tous":
                ok = str(r[idx["transp"]]).strip().lower()==transp_sel.lower()
            if ok: data.append(r)

        self.table.setColumnCount(len(headers)); self.table.setHorizontalHeaderLabels(headers)
        self.table.setRowCount(len(data)); self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); self.table.verticalHeader().setVisible(False)
        self.table.setStyleSheet(self.table.styleSheet()+" QTableWidget::item{padding:6px;}")

        for i, r in enumerate(data):
            denv = parse_date(r[idx["date_envoi"]])
            drec = parse_date(r[idx["date_recep"]]) or datetime.now()
            if denv:
                delta = drec - denv
                r[idx["delai"]] = f"{delta.days}j {int(delta.seconds/3600)}h"
            else:
                r[idx["delai"]] = ""
            for j, val in enumerate(r):
                it = QTableWidgetItem(str(val)); it.setFlags(it.flags() ^ Qt.ItemIsEditable); self.table.setItem(i, j, it)

            statut = str(r[idx["statut"]]).lower(); ecart = safe_int(r[idx["ecart"]],0); poids = to_float(r[idx["poids"]],0.0); cout = to_float(r[idx["cout"]],0.0)
            cost_per_kg = (cout/poids) if poids>0 else 0.0
            cell_stat = self.table.item(i, idx["statut"])
            if "clôturé" in statut:
                cell_stat.setBackground(QColor("#E8FFF3")); cell_stat.setForeground(QColor("#065F46")); cell_stat.setText("Clôturé")
            elif "action" in statut:
                cell_stat.setBackground(QColor("#FFF7E6")); cell_stat.setForeground(QColor("#7C2D12")); cell_stat.setText("Action requise")
            elif is_overdue(r[idx["date_envoi"]], r[idx["date_prev"]]) and statut != "clôturé":
                cell_stat.setBackground(QColor("#FFECEC")); cell_stat.setForeground(QColor("#7F1D1D"))
                if "action" not in cell_stat.text().lower(): cell_stat.setText("En retard")
            else:
                cell_stat.setBackground(QColor("#F1F5F9")); cell_stat.setForeground(QColor("#1F2A44"))
            cell_ecart = self.table.item(i, idx["ecart"])
            if ecart != 0: cell_ecart.setBackground(QColor("#EF4444")); cell_ecart.setForeground(Qt.white)
            if poids>0 and cost_per_kg>self.alert_cost_per_kg:
                for col in range(self.table.columnCount()):
                    it = self.table.item(i, col)
                    if it: it.setBackground(QBrush(QColor(255,239,214)))
                cell_stat.setBackground(QColor("#FFF7E6")); cell_stat.setForeground(QColor("#7C2D12"))
                if ecart!=0: cell_ecart.setBackground(QColor("#EF4444")); cell_ecart.setForeground(Qt.white)

    def _mark_received(self):
        row = self.table.currentRow()
        if row<0: QMessageBox.information(self, "Sélection", "Choisis une ligne."); return
        envoi_id = self.table.item(row,0).text()
        qrec, ok = QInputDialog.getInt(self, "Qté reçue", "Entrez la quantité reçue :", 0, 0)
        if not ok: return
        etat, ok = QInputDialog.getItem(self, "État de réception", "État :", ["Conforme","Incomplet","Endommagé"], 0, False)
        if not ok: return
        comment, ok = QInputDialog.getMultiLineText(self, "Commentaire", "Détail :", "")
        if not ok: comment = ""
        rows, headers = self.fb.get_all_envois(); idx = self._idx(headers); qprev = 0
        for r in rows:
            if str(r[idx["id"]]) == envoi_id: qprev = safe_int(r[idx["qprev"]],0); break
        ecart = qprev - qrec
        updates = {
            "quantite_receptionnee": qrec, "ecart": ecart, "date_reception": now_str(),
            "receptionnaire": self.username or "Opérateur", "etat_recep": etat, "commentaire_recep": comment,
            "statut": "Clôturé" if ecart==0 and etat=="Conforme" else "Action requise"
        }
        ok, err = self.fb.update_envoi(envoi_id, updates)
        if not ok: QMessageBox.critical(self, "Erreur", f"Mise à jour impossible: {err}")
        self._populate_list(); self._refresh_stats(); self._refresh_dashboard()

    def _delete_envoi(self):
        row = self.table.currentRow()
        if row<0: QMessageBox.information(self, "Sélection", "Choisis une ligne."); return
        envoi_id = self.table.item(row,0).text()
        if QMessageBox.question(self, "Confirmer", f"Supprimer {envoi_id} ?") != QMessageBox.Yes: return
        ok, err = self.fb.delete_envoi(envoi_id)
        if not ok: QMessageBox.critical(self, "Erreur", f"Suppression impossible: {err}")
        self._populate_list(); self._refresh_stats(); self._refresh_dashboard()

    def _export_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, "Exporter CSV", "envois.csv", "CSV (*.csv)")
        if not path: return
        rows, headers = self.fb.get_all_envois()
        try:
            with open(path, "w", newline="", encoding="utf-8") as f:
                wr = csv.writer(f); wr.writerow(headers); [wr.writerow(r) for r in rows]
            QMessageBox.information(self, "OK", f"Exporté vers:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Erreur", str(e))

    def _export_pdf(self):
        if not HAS_PDF:
            QMessageBox.warning(self, "Dépendance manquante", "Le module 'reportlab' n'est pas installé.")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Exporter PDF", "envois.pdf", "PDF (*.pdf)")
        if not path: return
        rows, headers = self.fb.get_all_envois()
        try:
            doc = SimpleDocTemplate(path, pagesize=letter); story = [Spacer(1,12)]
            data = [headers] + rows; table = Table(data)
            table.setStyle(TableStyle([
                ('BACKGROUND',(0,0),(-1,0), colors.HexColor("#2563FF")),
                ('TEXTCOLOR',(0,0),(-1,0), colors.white),
                ('ALIGN',(0,0),(-1,-1),'CENTER'),
                ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),
                ('GRID',(0,0),(-1,-1), 0.5, colors.HexColor("#E7ECF3")),
            ]))
            story.append(table); doc.build(story); QMessageBox.information(self, "OK", f"PDF exporté:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Erreur", str(e))

    def _check_late(self):
        rows, headers = self.fb.get_all_envois(); idx = self._idx(headers); late = []
        for r in rows:
            if is_overdue(r[idx["date_envoi"]], r[idx["date_prev"]]) and str(r[idx["statut"]]).lower()!="clôturé":
                late.append(str(r[idx["id"]]))
        if late: QMessageBox.warning(self, "En retard", "Envois en retard :\n"+"\n".join(late))
        else: QMessageBox.information(self, "OK", "Aucun retard.")

    # ---------------- Stats ----------------
    def _period_days(self):
        txt = self.periode.currentText(); return {"7 j":7, "30 j":30, "90 j":90, "12 mois":365}.get(txt, 30)

    def _filter_rows(self, rows, headers):
        idx = self._idx(headers); mode_sel = self.s_mode.currentText(); transp_sel = self.s_transp.currentText(); days = self._period_days()
        today = datetime.now().date(); start = today - timedelta(days=days-1); out = []
        for r in rows:
            d = parse_date(r[idx["date_envoi"]])
            if not d: continue
            if not (start<=d.date()<=today): continue
            if mode_sel!="Tous" and str(r[idx["mode"]]).strip().lower()!=mode_sel.lower(): continue
            if transp_sel!="Tous" and str(r[idx["transp"]]).strip().lower()!=transp_sel.lower(): continue
            out.append(r)
        return out

    def _daily_cost(self, rows, headers, days):
        try: i_date = headers.index("Date d'envoi")
        except ValueError: i_date = 6
        try: i_cost = headers.index("Coût transport")
        except ValueError: i_cost = 20
        today = datetime.now().date(); start = today - timedelta(days=days-1)
        bucket = { (start+timedelta(days=i)): 0.0 for i in range(days) }
        for r in rows:
            d = parse_date(r[i_date])
            if d:
                dd = d.date()
                if start<=dd<=today: bucket[dd] += to_float(r[i_cost],0.0)
        labels = [(start+timedelta(days=i)).strftime("%d/%m") for i in range(days)]
        values = [bucket[start+timedelta(days=i)] for i in range(days)]
        return labels, values

    def _sma(self, data, w=7):
        if not data: return data
        out = []
        for i in range(len(data)):
            a = max(0, i-w+1); chunk = data[a:i+1]; out.append(sum(chunk)/len(chunk))
        return out

    def _build_stats(self):
        root = QVBoxLayout(self.tab_stats); root.setContentsMargins(18,12,18,18); root.setSpacing(12)
        fcard = self._card(); root.addWidget(fcard)
        fl = QHBoxLayout(fcard); fl.setContentsMargins(12,12,12,12)
        self.s_mode = QComboBox(); self.s_mode.addItems(["Tous","Route","Mer","Air","Rail","Autre"])
        self.s_transp = QComboBox(); self.s_transp.addItem("Tous")
        self.periode = QComboBox(); self.periode.addItems(["7 j","30 j","90 j","12 mois"]); self.periode.setCurrentText("30 j")
        self.ed_alert = QLineEdit(str(int(DEFAULT_ALERT_COST_PER_KG))); self.ed_alert.setFixedWidth(100)
        b = self._primary_btn("Appliquer"); b.clicked.connect(self._apply_stats_filters)
        export_btn = self._primary_btn("Export Excel"); export_btn.clicked.connect(self._export_excel)
        fl.addWidget(QLabel("Mode :")); fl.addWidget(self.s_mode)
        fl.addWidget(QLabel("Transporteur :")); fl.addWidget(self.s_transp,2)
        fl.addWidget(QLabel("Période :")); fl.addWidget(self.periode)
        fl.addStretch(1)
        fl.addWidget(QLabel("Seuil coût/kg :")); fl.addWidget(self.ed_alert)
        fl.addWidget(b); fl.addWidget(export_btn)

        k = QHBoxLayout(); root.addLayout(k)
        self.tC,self.tV = self._kpi_card("Total","#CBD5E1")
        self.eC,self.eV = self._kpi_card("En cours","#60A5FA")
        self.cC,self.cV = self._kpi_card("Clôturés","#22C55E")
        self.lC,self.lV = self._kpi_card("En retard","#EF4444")
        self.aC,self.aV = self._kpi_card("Action requise","#F59E0B")
        self.coC,self.coV = self._kpi_card("Coût total (période)","#7C3AED")
        self.avgKgC,self.avgKgV = self._kpi_card("Coût moyen / kg","#0EA5E9")
        self.cpU_C,self.cpU_V = self._kpi_card("Coût / unité","#10B981")
        for x in (self.tC,self.eC,self.cC,self.lC,self.aC,self.coC,self.avgKgC,self.cpU_C): k.addWidget(x)

        body = QHBoxLayout(); root.addLayout(body,1)
        left = QVBoxLayout(); body.addLayout(left,3)

        card1 = self._card(); left.addWidget(card1,1); v1 = QVBoxLayout(card1); v1.setContentsMargins(14,14,14,14)
        v1.addWidget(QLabel("<b>Expéditions par jour</b>"))
        self.figL = plt.figure(figsize=(7.2,3.2), facecolor="#FFFFFF"); self.canL = FigureCanvas(self.figL); v1.addWidget(self.canL,1)

        card2 = self._card(); left.addWidget(card2,1); v2 = QVBoxLayout(card2); v2.setContentsMargins(14,14,14,14)
        v2.addWidget(QLabel("<b>Coût total par jour</b>"))
        self.figCost = plt.figure(figsize=(7.2,3.2), facecolor="#FFFFFF"); self.canCost = FigureCanvas(self.figCost); v2.addWidget(self.canCost,1)

        right = QVBoxLayout(); body.addLayout(right,2)
        pieC = self._card(); right.addWidget(pieC); vP = QVBoxLayout(pieC); vP.setContentsMargins(14,14,6,6)
        vP.addWidget(QLabel("<b>Répartition du coût par mode</b>"))
        self.figP = plt.figure(figsize=(4,2.4), facecolor="#FFFFFF"); self.canP = FigureCanvas(self.figP); vP.addWidget(self.canP,1)

        barC = self._card(); right.addWidget(barC); vB = QVBoxLayout(barC); vB.setContentsMargins(14,14,14,14)
        vB.addWidget(QLabel("<b>Top transporteurs (coût)</b>"))
        self.figB = plt.figure(figsize=(4,2.4), facecolor="#FFFFFF"); self.figB.subplots_adjust(bottom=0.25, left=0.20)
        self.canB = FigureCanvas(self.figB); vB.addWidget(self.canB,1)

        recap_wrap = self._card(); right.addWidget(recap_wrap); vr = QVBoxLayout(recap_wrap); vr.setContentsMargins(14,14,14,14); vr.setSpacing(10)
        vr.addWidget(QLabel("<b>Récapitulatif coût</b>"))
        labg = QHBoxLayout(); vr.addLayout(labg)
        labg.addWidget(QLabel("Par semaine (ISO)")); labg.addStretch(1)
        self.tbl_week = QTableWidget(); self.tbl_week.setColumnCount(5)
        self.tbl_week.setHorizontalHeaderLabels(["Période","Expéditions","Coût total","Poids total (kg)","Coût/kg"])
        self.tbl_week.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        vr.addWidget(self.tbl_week,1)
        labm = QHBoxLayout(); vr.addLayout(labm)
        labm.addWidget(QLabel("Par mois")); labm.addStretch(1)
        self.tbl_month = QTableWidget(); self.tbl_month.setColumnCount(5)
        self.tbl_month.setHorizontalHeaderLabels(["Période","Expéditions","Coût total","Poids total (kg)","Coût/kg"])
        self.tbl_month.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        vr.addWidget(self.tbl_month,1)

    def _apply_stats_filters(self):
        try:
            self.alert_cost_per_kg = float(self.ed_alert.text().replace(",", "."))
        except Exception:
            self.alert_cost_per_kg = DEFAULT_ALERT_COST_PER_KG; self.ed_alert.setText(str(int(DEFAULT_ALERT_COST_PER_KG)))
        self._refresh_stats(); self._populate_list()

    def _refresh_stats(self):
        rows, headers = self.fb.get_all_envois(); idx = self._idx(headers)
        transports = sorted({ str(r[idx["transp"]]).strip() for r in rows if str(r[idx["transp"]]).strip() })
        cur = self.s_transp.currentText() if self.s_transp.count()>0 else "Tous"
        self.s_transp.clear(); self.s_transp.addItem("Tous"); [self.s_transp.addItem(t) for t in transports]
        if cur in transports or cur=="Tous": self.s_transp.setCurrentText(cur)

        frows = self._filter_rows(rows, headers)
        total=len(frows); clos=sum(1 for r in frows if str(r[idx["statut"]]).strip().lower()=="clôturé")
        action=sum(1 for r in frows if "action" in str(r[idx["statut"]]).strip().lower())
        late=sum(1 for r in frows if is_overdue(r[idx["date_envoi"]], r[idx["date_prev"]]) and str(r[idx["statut"]]).lower()!="clôturé")
        encours=total-clos
        self.tV.setText(str(total)); self.eV.setText(str(encours)); self.cV.setText(str(clos)); self.lV.setText(str(late)); self.aV.setText(str(action))

        total_cost=sum(to_float(r[idx["cout"]],0.0) for r in frows)
        total_weight=sum(to_float(r[idx["poids"]],0.0) for r in frows)
        total_units=0
        for r in frows:
            qrec=safe_int(r[idx["qrec"]],0); qprev=safe_int(r[idx["qprev"]],0)
            total_units += qrec if qrec>0 else qprev
        self.coV.setText(fmt_money(total_cost))
        self.avgKgV.setText("—" if total_weight<=0 else fmt_money(total_cost/total_weight)+"/kg")
        self.cpU_V.setText("—" if total_units<=0 else fmt_money(total_cost/total_units)+"/u")

        days=self._period_days()
        _, values = self._daily_count(frows, headers, days); sma = self._sma(values, 7)
        self.figL.clear(); ax = self.figL.add_subplot(111)
        ax.plot(range(len(values)), values, marker='o', linewidth=2.2, markersize=5, color="#2563FF")
        ax.fill_between(range(len(values)), values, color="#2563FF", alpha=0.10)
        ax.plot(range(len(sma)), sma, linewidth=2.2, color="#06A77D")
        ax.grid(axis='y', color="#EEF2F8"); ax.set_facecolor("#FFFFFF"); self.figL.patch.set_facecolor("#FFFFFF"); self.canL.draw()

        _, valuesC = self._daily_cost(frows, headers, days); smaC = self._sma(valuesC, 7)
        self.figCost.clear(); ac = self.figCost.add_subplot(111)
        ac.plot(range(len(valuesC)), valuesC, linewidth=2.2, color="#7C3AED")
        ac.fill_between(range(len(valuesC)), valuesC, color="#7C3AED", alpha=0.10)
        ac.plot(range(len(smaC)), smaC, linewidth=2.2, color="#9333EA")
        ac.grid(axis='y', color="#EEF2F8"); ac.set_facecolor("#FFFFFF"); self.figCost.patch.set_facecolor("#FFFFFF"); self.canCost.draw()

        try: i_mode=headers.index("Mode")
        except ValueError: i_mode=19
        try: i_cost=headers.index("Coût transport")
        except ValueError: i_cost=20
        cost_mode={}
        for r in frows:
            m=(str(r[i_mode]) or "Autre").capitalize(); cost_mode[m]=cost_mode.get(m,0.0)+to_float(r[i_cost],0.0)
        ls=list(cost_mode.keys()); vs=[cost_mode[k] for k in ls]
        self.figP.clear(); ap=self.figP.add_subplot(111)
        if sum(vs)==0:
            ap.text(0.5,0.5,"Aucune donnée",ha='center',va='center',color="#94A3B8"); ap.axis("off")
        else:
            ap.pie(vs, labels=ls, startangle=90, autopct=lambda p:f"{p:.0f}%")
        self.canP.draw()

        try: i_transp=headers.index("Transporteur")
        except ValueError: i_transp=18
        cost_transp={}
        for r in frows:
            t=str(r[i_transp]).strip() or "—"; cost_transp[t]=cost_transp.get(t,0.0)+to_float(r[i_cost],0.0)
        top=sorted(cost_transp.items(), key=lambda x:x[1], reverse=True)[:5]
        labels_b=[t[0] for t in reversed(top)]; vals_b=[t[1] for t in reversed(top)]
        self.figB.clear(); ab=self.figB.add_subplot(111)
        if not labels_b:
            ab.text(0.5,0.5,"Aucune donnée",ha='center',va='center',color="#94A3B8"); ab.axis("off")
        else:
            ab.barh(labels_b, vals_b)
            ab.grid(axis='x', color="#EEF2F8"); ab.set_xlim(left=0)
            ab.tick_params(axis='x', labelsize=9, pad=2)
            self.figB.subplots_adjust(bottom=0.25, left=0.25)
            for i,v in enumerate(vals_b):
                ab.text(v + (max(vals_b)*0.03 if max(vals_b)>0 else 0.1), i, f"{v:,.0f}".replace(",", " "), va='center', color="#12263F")
        self.canB.draw()

        self._fill_recap_tables(frows, headers)

    def _week_key(self, d: date):
        iso_year, iso_week, _ = d.isocalendar(); return f"{iso_year}-W{iso_week:02d}"

    def _month_key(self, d: date):
        return d.strftime("%Y-%m")

    def _fill_recap_tables(self, rows, headers):
        try: i_date=headers.index("Date d'envoi")
        except ValueError: i_date=6
        try: i_cost=headers.index("Coût transport")
        except ValueError: i_cost=20
        try: i_weight=headers.index("Poids (kg)")
        except ValueError: i_weight=17
        week_b = {}; month_b = {}
        for r in rows:
            d = parse_date(r[i_date])
            if not d: continue
            dd = d.date()
            wk=self._week_key(dd); mo=self._month_key(dd)
            cost=to_float(r[i_cost],0.0); w=to_float(r[i_weight],0.0)
            if wk not in week_b: week_b[wk] = {"count":0,"cost":0.0,"w":0.0}
            if mo not in month_b: month_b[mo] = {"count":0,"cost":0.0,"w":0.0}
            week_b[wk]["count"]+=1; week_b[wk]["cost"]+=cost; week_b[wk]["w"]+=w
            month_b[mo]["count"]+=1; month_b[mo]["cost"]+=cost; month_b[mo]["w"]+=w
        wk_keys = sorted(week_b.keys()); self.tbl_week.setRowCount(len(wk_keys))
        for i,k in enumerate(wk_keys):
            c=week_b[k]; cost_per_kg=(c["cost"]/c["w"]) if c["w"]>0 else 0.0
            vals=[k, str(c["count"]), fmt_money(c["cost"]), f"{c['w']:,.1f}".replace(","," "), fmt_money(cost_per_kg)+"/kg" if c["w"]>0 else "—"]
            for j,val in enumerate(vals):
                it=QTableWidgetItem(val); it.setFlags(it.flags() ^ Qt.ItemIsEditable); self.tbl_week.setItem(i,j,it)
        mo_keys = sorted(month_b.keys()); self.tbl_month.setRowCount(len(mo_keys))
        for i,k in enumerate(mo_keys):
            c=month_b[k]; cost_per_kg=(c["cost"]/c["w"]) if c["w"]>0 else 0.0
            vals=[k, str(c["count"]), fmt_money(c["cost"]), f"{c['w']:,.1f}".replace(","," "), fmt_money(cost_per_kg)+"/kg" if c["w"]>0 else "—"]
            for j,val in enumerate(vals):
                it=QTableWidgetItem(val); it.setFlags(it.flags() ^ Qt.ItemIsEditable); self.tbl_month.setItem(i,j,it)

    def _export_excel(self):
        if not HAS_XLSX:
            QMessageBox.warning(self, "Dépendance manquante", "Le module 'xlsxwriter' n'est pas installé.\nInstalle-le avec :\n\npip install xlsxwriter")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Exporter Excel", "logistique.xlsx", "Excel (*.xlsx)")
        if not path: return
        rows, headers = self.fb.get_all_envois()
        frows = self._filter_rows(rows, headers)
        days = self._period_days(); _, day_values = self._daily_count(frows, headers, days); _, day_costs = self._daily_cost(frows, headers, days)
        try: i_date=headers.index("Date d'envoi")
        except ValueError: i_date=6
        try: i_cost=headers.index("Coût transport")
        except ValueError: i_cost=20
        try: i_weight=headers.index("Poids (kg)")
        except ValueError: i_weight=17
        week_b = {}; month_b = {}
        for r in frows:
            d = parse_date(r[i_date])
            if not d: continue
            dd = d.date()
            wk=self._week_key(dd); mo=self._month_key(dd)
            cost=to_float(r[i_cost],0.0); w=to_float(r[i_weight],0.0)
            if wk not in week_b: week_b[wk] = {"count":0,"cost":0.0,"w":0.0}
            if mo not in month_b: month_b[mo] = {"count":0,"cost":0.0,"w":0.0}
            week_b[wk]["count"]+=1; week_b[wk]["cost"]+=cost; week_b[wk]["w"]+=w
            month_b[mo]["count"]+=1; month_b[mo]["cost"]+=cost; month_b[mo]["w"]+=w
        try:
            wb=xlsxwriter.Workbook(path)
            fmt_head=wb.add_format({"bold":True,"bg_color":"#2563FF","font_color":"#FFFFFF","align":"center"})
            fmt_moneyf=wb.add_format({"num_format":"#,##0"})
            fmt_center=wb.add_format({"align":"center"})
            fmt_kg=wb.add_format({"num_format":"#,##0.0"})
            ws1=wb.add_worksheet("Suivi")
            for j,h in enumerate(headers): ws1.write(0,j,h,fmt_head)
            for i,r in enumerate(rows, start=1):
                for j,val in enumerate(r):
                    if j<len(headers):
                        if headers[j]=="Coût transport": ws1.write_number(i,j,to_float(val,0.0), fmt_moneyf)
                        elif headers[j]=="Poids (kg)": ws1.write_number(i,j,to_float(val,0.0), fmt_kg)
                        else: ws1.write(i,j, val)
            ws1.autofilter(0,0, max(1,len(rows)), len(headers)-1); ws1.freeze_panes(1,0)
            ws2=wb.add_worksheet("Jour"); ws2.write(0,0,"Index",fmt_head); ws2.write(0,1,"Expéditions",fmt_head); ws2.write(0,2,"Coût total",fmt_head)
            for i,val in enumerate(day_values, start=1): ws2.write_number(i,1,val,fmt_center); ws2.write(i,0,i-1,fmt_center)
            for i,val in enumerate(day_costs, start=1):  ws2.write_number(i,2,val,fmt_moneyf); ws2.freeze_panes(1,0)
            ws3=wb.add_worksheet("Semaine"); ws3.write(0,0,"Période",fmt_head); ws3.write(0,1,"Expéditions",fmt_head); ws3.write(0,2,"Coût total",fmt_head); ws3.write(0,3,"Poids total (kg)",fmt_head); ws3.write(0,4,"Coût/kg",fmt_head)
            for i,k in enumerate(sorted(week_b.keys()), start=1):
                c=week_b[k]; ws3.write(i,0,k); ws3.write_number(i,1,c["count"],fmt_center); ws3.write_number(i,2,c["cost"],fmt_moneyf); ws3.write_number(i,3,c["w"],fmt_kg); ws3.write_number(i,4,(c["cost"]/c["w"]) if c["w"]>0 else 0, fmt_moneyf)
            ws3.freeze_panes(1,0)
            ws4=wb.add_worksheet("Mois"); ws4.write(0,0,"Période",fmt_head); ws4.write(0,1,"Expéditions",fmt_head); ws4.write(0,2,"Coût total",fmt_head); ws4.write(0,3,"Poids total (kg)",fmt_head); ws4.write(0,4,"Coût/kg",fmt_head)
            for i,k in enumerate(sorted(month_b.keys()), start=1):
                c=month_b[k]; ws4.write(i,0,k); ws4.write_number(i,1,c["count"],fmt_center); ws4.write_number(i,2,c["cost"],fmt_moneyf); ws4.write_number(i,3,c["w"],fmt_kg); ws4.write_number(i,4,(c["cost"]/c["w"]) if c["w"]>0 else 0, fmt_moneyf)
            ws4.freeze_panes(1,0)
            wb.close(); QMessageBox.information(self,"Excel",f"Fichier Excel exporté :\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Erreur Excel", f"Impossible d'exporter : {e}")

    def _refresh_tab(self):
        cur = self.tabs.currentWidget()
        if cur is self.tab_list: self._populate_list()
        elif cur is self.tab_stats: self._refresh_stats()
        elif cur is self.tab_dash: self._refresh_dashboard()
        elif cur is self.tab_users: self._refresh_users()

    def _build_users(self):
        root = QVBoxLayout(self.tab_users); root.setContentsMargins(18,12,18,18); root.setSpacing(12)
        card = self._card(); root.addWidget(card); v = QVBoxLayout(card); v.setContentsMargins(14,14,14,14)
        form = QHBoxLayout(); v.addLayout(form)
        self.u_name = QLineEdit(); self.u_name.setPlaceholderText("Identifiant…")
        self.u_pwd = QLineEdit(); self.u_pwd.setPlaceholderText("Mot de passe…"); self.u_pwd.setEchoMode(QLineEdit.Password)
        self.u_lvl = QComboBox(); self.u_lvl.addItems(["1 - Administrateur","2 - Direction","3 - Cadres","4 - Opérateurs"])
        b = self._primary_btn("Créer"); b.clicked.connect(self._create_user)
        for w in (self.u_name,self.u_pwd,self.u_lvl,b): form.addWidget(w)
        self.user_table = QTableWidget(); v.addWidget(self.user_table)

    def _refresh_users(self):
        data = self.fb.get_users()
        self.user_table.setColumnCount(3); self.user_table.setHorizontalHeaderLabels(["Identifiant","Niveau","Création"])
        self.user_table.setRowCount(len(data)); self.user_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); self.user_table.verticalHeader().setVisible(False)
        for i,r in enumerate(data):
            for j,val in enumerate(r):
                it=QTableWidgetItem(str(val)); it.setFlags(it.flags() ^ Qt.ItemIsEditable); self.user_table.setItem(i,j,it)

    def _create_user(self):
        name=self.u_name.text().strip(); pwd=self.u_pwd.text().strip(); lvl=int(self.u_lvl.currentText().split(" ")[0])
        if not name or not pwd: QMessageBox.warning(self,"Champs","Identifiant et mot de passe requis."); return
        ok,err=self.fb.create_user(name,pwd,lvl)
        if ok: QMessageBox.information(self,"OK",f"Utilisateur {name} créé."); self.u_name.clear(); self.u_pwd.clear(); self._refresh_users()
        else: QMessageBox.critical(self,"Erreur",str(err))

# ----------------------------- main -------------------------------
def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(APP_QSS)

    # Base locale SQLite (fichier portable à côté du script)
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "roma.db")
    fb = DataStore(db_path)           # ← stockage local (hors-ligne OK)

    # Bootstrap "admin/admin" si base vide
    if not fb.get_users():
        fb.create_user("admin", "admin", 1)

    dlg = LoginDialog(fb)
    if dlg.exec_() != QDialog.Accepted:
        try: fb.close()
        except Exception: pass
        sys.exit(0)

    try:
        mw = MainWindow(fb, dlg.user_level, dlg.username)
        mw.show()
        ret = app.exec_()
    finally:
        try: fb.close()
        except Exception: pass

    sys.exit(ret)

if __name__ == "__main__":
    main()

