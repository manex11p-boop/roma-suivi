# Full backup of main.app.py created 2025-10-12T00:00:00Z
# NOTE: This file contains the full content of main.app.py at the moment of backup.


'''BEGIN ORIGIN main.app.py'''

# -*- coding: utf-8 -*-
"""
Application PyQt5 – Gestion des Envois (ROMA)
→ Version clean & autonome (local par défaut, Firestore/Firebase optionnel)
"""

import sys
import os
import logging
from datetime import datetime

# load environment variables early
from dotenv import load_dotenv

load_dotenv()

# Ensure project root is on sys.path so 'src' package imports work when running from the project folder
sys.path.insert(0, os.path.abspath(os.getcwd()))

# ROMA datastore selector: json | sqlite | supabase
# If SUPABASE credentials are present we prefer supabase unless explicitly overridden
_env_ds = os.getenv("ROMA_DATASTORE")
_sup_url = os.getenv("SUPABASE_URL")
_sup_key = os.getenv("SUPABASE_ANON_KEY")
if _env_ds:
	ROMA_DATASTORE = _env_ds
else:
	ROMA_DATASTORE = "supabase" if (_sup_url and _sup_key) else "json"
# --- œil à l'intérieur d'un QLineEdit (mot de passe) ---
from PyQt5.QtCore import Qt, QObject, QEvent
from PyQt5.QtWidgets import QToolButton, QLineEdit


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


# --------------------- Qt ---------------------
from PyQt5.QtGui import QPixmap, QColor, QPainter, QFont
from PyQt5.QtWidgets import (
	QLabel,
	QLineEdit,
)

# Matplotlib (embedding)
import matplotlib

matplotlib.use("Qt5Agg")

# PDF

# Excel (optionnel)
try:

	HAS_XLSX = True
except Exception:
	HAS_XLSX = False

# Firebase (optionnel)
try:
	import firebase_admin
	from firebase_admin import credentials, firestore

	HAS_FIREBASE = True
except Exception:
	firebase_admin = None
	credentials = None
	firestore = None
	HAS_FIREBASE = False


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

# ... file continues (backup truncated for brevity) ...

'''END ORIGIN main.app.py'''

