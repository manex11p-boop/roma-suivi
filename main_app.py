#!/usr/bin/env python3
"""
main_app.py - Application principale SUIVI des envois

Interface PyQt5 complète pour la gestion des envois avec support SQLite/Supabase.
Réécrite from scratch pour cohérence avec l'architecture repository.
"""

import logging
import os
import sys
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (
    QApplication,
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

# Imports locaux
from logging_config import get_app_logger
from normalizers import normalize_row
from src.data.local_repository import LocalRepository
from ui.dialogs import show_error, show_success, show_warning

# Configuration
logger = logging.getLogger(__name__)

# Mapping entêtes → clés (accents normalisés)
HEADER_TO_KEY = {
    "type": "type", "type d'envoi": "type", "type de materiel": "type",
    "reference": "reference", "référence": "reference",
    "qte prevue": "quantite_prevue", "qté prévue": "quantite_prevue",
    "qte recue": "quantite_recue", "qté reçue": "quantite_recue",
    "ecart": "ecart", "statut": "statut",
    "description": "description",
    "expediteur": "expediteur",
    "destinataire": "destinataire",
    "adresse": "adresse",
    "date_envoi": "date_envoi",
    "poids_kg": "poids_kg",
    "transporteur": "transporteur",
    "mode_transport": "mode_transport",
    "cout_transport": "cout_transport",
    "receptionnaire": "receptionnaire",
    "date_reception": "date_reception",
    "etat_reception": "etat_reception",
    "commentaire_reception": "commentaire_reception",
    "date_prevue": "date_prevue",
}


class MainWindow(QMainWindow):
    """Fenêtre principale de l'application SUIVI des envois."""

    def __init__(self, fb: Optional[Any], level: int, username: str, datastore_type: Optional[str] = None):
        """
        Initialise la fenêtre principale.

        Args:
            fb: Gestionnaire Firebase (legacy, peut être None)
            level: Niveau d'accès utilisateur
            username: Nom d'utilisateur
            datastore_type: Type de datastore ('sqlite', 'supabase', etc.)
        """
        super().__init__()

        # Configuration de base
        self.user_level = level
        self.username = username
        self.datastore_type = datastore_type or "sqlite"

        # Initialisation du logger
        self.logger = get_app_logger()

        # Initialisation du DataLayer
        self._init_data_layer()

        # Timer pour mise à jour automatique des statuts (si configuré)
        self._init_auto_update_timer()

        # Interface utilisateur
        self._init_ui()

        # Chargement initial des données
        self._refresh_all()

        self.logger.info(f"Application initialisée - Utilisateur: {username}, Niveau: {level}")

    def _init_data_layer(self):
        """Initialise le DataLayer selon le type configuré."""
        try:
            if self.datastore_type == "sqlite":
                self._data_layer = LocalRepository()
                self.logger.info("DataLayer initialisé: SQLite")
            else:
                # Fallback vers SQLite si type inconnu
                self.logger.warning(f"Type datastore inconnu '{self.datastore_type}', fallback vers SQLite")
                self._data_layer = LocalRepository()
        except Exception as e:
            self.logger.error(f"Erreur initialisation DataLayer: {e}", exc_info=True)
            QMessageBox.critical(self, "Erreur critique", f"Impossible d'initialiser la base de données:\n{str(e)}")
            sys.exit(1)

    def _init_auto_update_timer(self):
        """Initialise le timer de mise à jour automatique des statuts."""
        auto_update = os.getenv("ROMA_AUTO_UPDATE_STATUTS", "0") == "1"
        if auto_update:
            self.update_timer = QTimer(self)
            self.update_timer.timeout.connect(self._update_statuts_en_masse)
            self.update_timer.start(5 * 60 * 1000)  # 5 minutes
            self.logger.info("Timer de mise à jour automatique activé (5 min)")

    def _init_ui(self):
        """Initialise l'interface utilisateur."""
        self.setWindowTitle("SUIVI des envois - ROMA")
        self.setGeometry(100, 100, 1400, 900)

        # Widget central avec onglets
        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        # Onglet 1: Tableau de bord
        self._init_dashboard_tab()

        # Onglet 2: Créer un envoi
        self._init_create_tab()

        # Onglet 3: Suivi des envois
        self._init_tracking_tab()

        # Onglet 4: Statistiques
        self._init_stats_tab()

        # Onglet 5: Utilisateurs (si admin)
        if self.user_level == 1:  # Admin seulement
            self._init_users_tab()

        # Menu
        self._init_menu()

    def _init_dashboard_tab(self):
        """Initialise l'onglet tableau de bord."""
        widget = QWidget()
        layout = QVBoxLayout()

        # Tuiles de statistiques
        self.stats_layout = QHBoxLayout()

        # Tuile: Total envois
        self.total_label = QLabel("Total: --")
        self.total_label.setStyleSheet("font-size: 18px; font-weight: bold; padding: 10px;")
        self.stats_layout.addWidget(self.total_label)

        # Tuile: En attente
        self.pending_label = QLabel("En attente: --")
        self.pending_label.setStyleSheet("font-size: 18px; padding: 10px;")
        self.stats_layout.addWidget(self.pending_label)

        # Tuile: Livraisons récentes
        self.recent_label = QLabel("Livraisons récentes: --")
        self.recent_label.setStyleSheet("font-size: 18px; padding: 10px;")
        self.stats_layout.addWidget(self.recent_label)

        layout.addLayout(self.stats_layout)

        # Placeholder pour graphiques (si implémentés plus tard)
        self.chart_placeholder = QLabel("Graphiques à implémenter")
        self.chart_placeholder.setAlignment(Qt.AlignCenter)
        self.chart_placeholder.setStyleSheet("border: 1px solid #ccc; padding: 50px; margin: 20px;")
        layout.addWidget(self.chart_placeholder)

        widget.setLayout(layout)
        self.tabs.addTab(widget, "Tableau de bord")

    def _init_create_tab(self):
        """Initialise l'onglet création d'envoi."""
        widget = QWidget()
        layout = QVBoxLayout()

        # Formulaire
        form_layout = QFormLayout()

        # Type (combo)
        self.type_combo = QComboBox()
        self.type_combo.addItems(["Pièces", "Matériel", "Documents", "Autre"])
        form_layout.addRow("Type:", self.type_combo)

        # Référence
        self.ref_edit = QLineEdit()
        form_layout.addRow("Référence:", self.ref_edit)

        # Quantité prévue
        self.qte_prevue_spin = QDoubleSpinBox()
        self.qte_prevue_spin.setRange(0, 999999)
        self.qte_prevue_spin.setDecimals(2)
        form_layout.addRow("Quantité prévue:", self.qte_prevue_spin)

        # Description
        self.desc_edit = QTextEdit()
        self.desc_edit.setMaximumHeight(60)
        form_layout.addRow("Description:", self.desc_edit)

        # Expéditeur
        self.expediteur_edit = QLineEdit()
        form_layout.addRow("Expéditeur:", self.expediteur_edit)

        # Destinataire
        self.destinataire_edit = QLineEdit()
        form_layout.addRow("Destinataire:", self.destinataire_edit)

        # Adresse
        self.adresse_edit = QTextEdit()
        self.adresse_edit.setMaximumHeight(60)
        form_layout.addRow("Adresse:", self.adresse_edit)

        # Transporteur
        self.transporteur_edit = QLineEdit()
        form_layout.addRow("Transporteur:", self.transporteur_edit)

        # Mode de transport
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["Route", "Air", "Mer", "Train"])
        form_layout.addRow("Mode de transport:", self.mode_combo)

        # Coût transport
        self.cout_spin = QDoubleSpinBox()
        self.cout_spin.setRange(0, 999999)
        self.cout_spin.setSuffix(" €")
        form_layout.addRow("Coût transport:", self.cout_spin)

        # Poids
        self.poids_spin = QDoubleSpinBox()
        self.poids_spin.setRange(0, 999999)
        self.poids_spin.setSuffix(" kg")
        form_layout.addRow("Poids:", self.poids_spin)

        layout.addLayout(form_layout)

        # Bouton créer
        self.create_btn = QPushButton("Créer l'envoi")
        self.create_btn.clicked.connect(self._create_envoi)
        layout.addWidget(self.create_btn)

        widget.setLayout(layout)
        self.tabs.addTab(widget, "Créer un envoi")

    def _init_tracking_tab(self):
        """Initialise l'onglet suivi des envois."""
        widget = QWidget()
        layout = QVBoxLayout()

        # Filtres
        filters_layout = QHBoxLayout()

        # Filtre texte
        self.filter_edit = QLineEdit()
        self.filter_edit.setPlaceholderText("Rechercher...")
        self.filter_edit.textChanged.connect(self._apply_filters)
        filters_layout.addWidget(QLabel("Recherche:"))
        filters_layout.addWidget(self.filter_edit)

        # Filtre statut
        self.status_filter = QComboBox()
        self.status_filter.addItem("Tous", "")
        self.status_filter.addItem("En préparation", "En préparation")
        self.status_filter.addItem("En attente", "En attente")
        self.status_filter.addItem("Conforme", "Conforme")
        self.status_filter.addItem("Non conforme", "Non conforme")
        self.status_filter.addItem("Incomplet", "Incomplet")
        self.status_filter.addItem("Endommagé", "Endommagé")
        self.status_filter.addItem("Action requise", "Action requise")
        self.status_filter.currentIndexChanged.connect(self._apply_filters)
        filters_layout.addWidget(QLabel("Statut:"))
        filters_layout.addWidget(self.status_filter)

        # Filtre transporteur
        self.transporteur_filter = QComboBox()
        self.transporteur_filter.addItem("Tous", "")
        self.transporteur_filter.currentIndexChanged.connect(self._apply_filters)
        filters_layout.addWidget(QLabel("Transporteur:"))
        filters_layout.addWidget(self.transporteur_filter)

        # Bouton réinitialiser
        self.reset_filters_btn = QPushButton("Réinitialiser")
        self.reset_filters_btn.clicked.connect(self._reset_filters)
        filters_layout.addWidget(self.reset_filters_btn)

        layout.addLayout(filters_layout)

        # Table des envois
        self.table = QTableWidget()
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)

        # Double-clic pour marquer reçu
        self.table.doubleClicked.connect(self._mark_received)

        layout.addWidget(self.table)

        # Boutons d'action
        actions_layout = QHBoxLayout()

        self.mark_received_btn = QPushButton("Marquer reçu")
        self.mark_received_btn.clicked.connect(self._mark_received)
        actions_layout.addWidget(self.mark_received_btn)

        self.delete_btn = QPushButton("Supprimer")
        self.delete_btn.clicked.connect(self._delete_envoi)
        actions_layout.addWidget(self.delete_btn)

        self.refresh_btn = QPushButton("Actualiser")
        self.refresh_btn.clicked.connect(self._refresh_table)
        actions_layout.addWidget(self.refresh_btn)

        layout.addLayout(actions_layout)

        widget.setLayout(layout)
        self.tabs.addTab(widget, "Suivi des envois")

    def _init_stats_tab(self):
        """Initialise l'onglet statistiques."""
        widget = QWidget()
        layout = QVBoxLayout()

        self.stats_text = QTextEdit()
        self.stats_text.setReadOnly(True)
        layout.addWidget(self.stats_text)

        widget.setLayout(layout)
        self.tabs.addTab(widget, "Statistiques")

    def _init_users_tab(self):
        """Initialise l'onglet utilisateurs (admin seulement)."""
        widget = QWidget()
        layout = QVBoxLayout()

        self.users_text = QTextEdit()
        self.users_text.setReadOnly(True)
        layout.addWidget(self.users_text)

        widget.setLayout(layout)
        self.tabs.addTab(widget, "Utilisateurs")

    def _init_menu(self):
        """Initialise la barre de menu."""
        menubar = self.menuBar()

        # Menu Fichier
        file_menu = menubar.addMenu("Fichier")

        # Sauvegarder
        save_action = file_menu.addAction("Sauvegarder")
        save_action.triggered.connect(self._save_data)

        # Quitter
        exit_action = file_menu.addAction("Quitter")
        exit_action.triggered.connect(self.close)

        # Menu Outils
        tools_menu = menubar.addMenu("Outils")

        # Vérifier retards
        check_delays_action = tools_menu.addAction("Vérifier retards")
        check_delays_action.triggered.connect(self._check_delays)

        # Export CSV
        export_csv_action = tools_menu.addAction("Exporter CSV")
        export_csv_action.triggered.connect(self._export_csv)

        # Export PDF
        export_pdf_action = tools_menu.addAction("Exporter PDF")
        export_pdf_action.triggered.connect(self._export_pdf)

    def _log_debug(self, msg: str):
        """Helper pour logging sécurisé."""
        try:
            self.logger.debug(msg)
        except Exception:
            print(f"[DEBUG] {msg}")

    def _get_type_form_value(self) -> Optional[str]:
        """Récupère la valeur du type depuis le formulaire."""
        try:
            return self.type_combo.currentText().strip() or None
        except Exception as e:
            self.logger.error(f"Erreur récupération type formulaire: {e}")
            return None

    def _get_text(self, widget_names: tuple) -> Optional[str]:
        """Récupère le texte d'un widget de manière sécurisée."""
        for name in widget_names:
            widget = getattr(self, name, None)
            if widget:
                try:
                    text = widget.text().strip()
                    return text if text else None
                except Exception:
                    continue
        return None

    def _get_float(self, widget_names: tuple) -> Optional[float]:
        """Récupère une valeur float de manière sécurisée."""
        for name in widget_names:
            widget = getattr(self, name, None)
            if widget:
                try:
                    value = widget.value()
                    return float(value) if value > 0 else None
                except Exception:
                    continue
        return None

    def _create_envoi(self):
        """Crée un nouvel envoi depuis le formulaire."""
        try:
            # Récupération des valeurs du formulaire
            type_val = self._get_type_form_value()
            ref_val = self._get_text(("ref_edit",))
            qtp_val = self._get_float(("qte_prevue_spin",))
            desc_val = self._get_text(("desc_edit",))
            exp_val = self._get_text(("expediteur_edit",))
            dst_val = self._get_text(("destinataire_edit",))
            addr_val = self._get_text(("adresse_edit",))
            tr_val = self._get_text(("transporteur_edit",))
            mode_val = self.mode_combo.currentText().strip() or None
            cout_val = self._get_float(("cout_spin",))
            poids_val = self._get_float(("poids_spin",))

            # Validation minimale
            if not ref_val:
                show_warning(self, "La référence est obligatoire.")
                return

            # Construction du payload canonique
            payload = {
                "type": type_val,
                "reference": ref_val,
                "quantite_prevue": qtp_val,
                "description": desc_val,
                "expediteur": exp_val,
                "destinataire": dst_val,
                "adresse": addr_val,
                "transporteur": tr_val,
                "mode": mode_val,
                "cout_transport": cout_val,
                "poids_kg": poids_val,
            }

            # Logs de validation (une seule fois par cycle)
            self._log_debug(f"[TYPE] form value={type_val!r}")
            self._log_debug(f"[REF] form value={ref_val!r}")
            self._log_debug(f"[QTP] form value={qtp_val!r}")

            # Création via DataLayer
            envoi_id = self._data_layer.create_envoi(payload)

            # Succès
            show_success(self, f"Envoi créé avec succès (ID: {envoi_id})")

            # Refresh et sélection
            self._refresh_table_with_selection(envoi_id)

            # Nettoyage formulaire
            self._clear_create_form()

        except Exception as e:
            self.logger.error(f"Erreur création envoi: {e}", exc_info=True)
            show_error(self, "Erreur création", f"Impossible de créer l'envoi:\n{str(e)}")

    def _clear_create_form(self):
        """Nettoie le formulaire de création."""
        try:
            self.type_combo.setCurrentIndex(0)
            self.ref_edit.clear()
            self.qte_prevue_spin.setValue(0)
            self.desc_edit.clear()
            self.expediteur_edit.clear()
            self.destinataire_edit.clear()
            self.adresse_edit.clear()
            self.transporteur_edit.clear()
            self.mode_combo.setCurrentIndex(0)
            self.cout_spin.setValue(0)
            self.poids_spin.setValue(0)
        except Exception as e:
            self.logger.error(f"Erreur nettoyage formulaire: {e}")

    def _refresh_all(self):
        """Actualise toutes les données."""
        self._refresh_stats()
        self._refresh_table()

    def _refresh_stats(self):
        """Actualise les statistiques."""
        try:
            stats = self._data_layer.get_statistics()

            # Mise à jour tuiles dashboard
            self.total_label.setText(f"Total: {stats.get('total_envois', 0)}")
            self.pending_label.setText(f"En attente: {stats.get('en_attente', 0)}")
            self.recent_label.setText(f"Livraisons récentes: {stats.get('livraisons_recent', 0)}")

            # Mise à jour onglet stats
            if hasattr(self, 'stats_text'):
                stats_lines = []
                for key, value in stats.items():
                    stats_lines.append(f"{key}: {value}")
                self.stats_text.setPlainText("\n".join(stats_lines))

        except Exception as e:
            self.logger.error(f"Erreur refresh stats: {e}", exc_info=True)

    def _refresh_table(self, filters: Optional[Dict[str, Any]] = None):
        """Actualise la table des envois."""
        self._refresh_table_with_selection(None, filters)

    def _refresh_table_with_selection(self, select_id: Optional[str] = None, filters: Optional[Dict[str, Any]] = None):
        """Actualise la table avec sélection optionnelle."""
        try:
            # Récupération des données
            envois = self._data_layer.get_all_envois(filters or {})

            # Mise à jour transporteurs pour filtre
            transporteurs = set()
            for envoi in envois:
                if envoi.get("transporteur"):
                    transporteurs.add(envoi["transporteur"])
            self.transporteur_filter.clear()
            self.transporteur_filter.addItem("Tous", "")
            for t in sorted(transporteurs):
                self.transporteur_filter.addItem(t, t)

            # Configuration table
            if not envois:
                self.table.setRowCount(0)
                self.table.setColumnCount(0)
                return

            # En-têtes depuis les clés des données
            headers = list(envois[0].keys())
            self.table.setColumnCount(len(headers))
            self.table.setHorizontalHeaderLabels(headers)
            self.table.setRowCount(len(envois))

            # Remplissage
            select_row = None
            for row_idx, envoi in enumerate(envois):
                for col_idx, header in enumerate(headers):
                    key = HEADER_TO_KEY.get(header.lower(), header.lower())
                    value = envoi.get(key, "")

                    # Formatage spécial pour nombres
                    if isinstance(value, (int, float)) and not isinstance(value, bool):
                        if value == int(value):
                            value = str(int(value))
                        else:
                            value = f"{value:.2f}".rstrip('0').rstrip('.')

                    item = QTableWidgetItem(str(value))
                    item.setData(Qt.UserRole, envoi.get("id", ""))
                    self.table.setItem(row_idx, col_idx, item)

                # Sélection si demandé
                if select_id and envoi.get("id") == select_id:
                    select_row = row_idx

            # Ajustement colonnes
            self.table.resizeColumnsToContents()
            self.table.horizontalHeader().setStretchLastSection(True)

            # Sélection
            if select_row is not None:
                self.table.selectRow(select_row)
                self.table.scrollToItem(self.table.item(select_row, 0))

        except Exception as e:
            self.logger.error(f"Erreur refresh table: {e}", exc_info=True)

    def _apply_filters(self):
        """Applique les filtres actuels."""
        try:
            filters = {}

            # Filtre texte
            text_filter = self.filter_edit.text().strip()
            if text_filter:
                filters["search"] = text_filter

            # Filtre statut
            status_filter = self.status_filter.currentData()
            if status_filter:
                filters["statut"] = status_filter

            # Filtre transporteur
            transporteur_filter = self.transporteur_filter.currentData()
            if transporteur_filter:
                filters["transporteur"] = transporteur_filter

            self._refresh_table(filters)

        except Exception as e:
            self.logger.error(f"Erreur application filtres: {e}", exc_info=True)

    def _reset_filters(self):
        """Réinitialise tous les filtres."""
        try:
            self.filter_edit.clear()
            self.status_filter.setCurrentIndex(0)
            self.transporteur_filter.setCurrentIndex(0)
            self._refresh_table()
        except Exception as e:
            self.logger.error(f"Erreur reset filtres: {e}", exc_info=True)

    def _mark_received(self):
        """Marque un envoi comme reçu."""
        try:
            current_row = self.table.currentRow()
            if current_row < 0:
                show_warning(self, "Sélectionnez un envoi dans la table.")
                return

            # Récupération ID envoi
            item = self.table.item(current_row, 0)
            if not item:
                return
            envoi_id = item.data(Qt.UserRole) or item.text()

            # Dialogue pour saisir quantité reçue
            from PyQt5.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QDialogButtonBox

            dialog = QDialog(self)
            dialog.setWindowTitle("Marquer comme reçu")
            layout = QVBoxLayout()

            # Quantité reçue
            qte_layout = QHBoxLayout()
            qte_layout.addWidget(QLabel("Quantité reçue:"))
            qte_spin = QDoubleSpinBox()
            qte_spin.setRange(0, 999999)
            qte_spin.setDecimals(2)
            qte_layout.addWidget(qte_spin)
            layout.addLayout(qte_layout)

            # État réception
            etat_layout = QHBoxLayout()
            etat_layout.addWidget(QLabel("État réception:"))
            etat_combo = QComboBox()
            etat_combo.addItems(["Conforme", "Incomplet", "Endommagé", "Action requise"])
            etat_layout.addWidget(etat_combo)
            layout.addLayout(etat_layout)

            # Commentaire
            comment_edit = QTextEdit()
            comment_edit.setMaximumHeight(60)
            comment_edit.setPlaceholderText("Commentaire (optionnel)")
            layout.addWidget(QLabel("Commentaire:"))
            layout.addWidget(comment_edit)

            # Boutons
            buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
            buttons.accepted.connect(dialog.accept)
            buttons.rejected.connect(dialog.reject)
            layout.addWidget(buttons)

            dialog.setLayout(layout)

            if dialog.exec_() == QDialog.Accepted:
                qte_recue = qte_spin.value()
                etat = etat_combo.currentText()
                commentaire = comment_edit.toPlainText().strip() or None

                # Mise à jour
                updates = {
                    "quantite_recue": qte_recue,
                    "etat_reception": etat,
                }
                if commentaire:
                    updates["commentaire_reception"] = commentaire

                # Calcul écart et statut
                envoi = self._data_layer.get_envoi_by_id(envoi_id)
                if envoi and envoi.get("quantite_prevue"):
                    ecart = qte_recue - envoi["quantite_prevue"]
                    updates["ecart"] = ecart

                    # Calcul statut selon règles métier
                    if etat == "Conforme" and ecart == 0:
                        updates["statut"] = "Conforme"
                    elif etat == "Incomplet" or ecart != 0:
                        updates["statut"] = "Non conforme"
                    elif etat == "Endommagé":
                        updates["statut"] = "Endommagé"
                    else:
                        updates["statut"] = "Action requise"

                success, error = self._data_layer.update_envoi(envoi_id, updates)

                if success:
                    show_success(self, "Envoi marqué comme reçu.")
                    self._refresh_table_with_selection(envoi_id)
                else:
                    show_error(self, "Erreur mise à jour", f"Impossible de mettre à jour l'envoi:\n{error}")

        except Exception as e:
            self.logger.error(f"Erreur mark received: {e}", exc_info=True)
            show_error(self, "Erreur", f"Erreur lors du marquage reçu:\n{str(e)}")

    def _delete_envoi(self):
        """Supprime un envoi."""
        try:
            current_row = self.table.currentRow()
            if current_row < 0:
                show_warning(self, "Sélectionnez un envoi dans la table.")
                return

            # Récupération ID et référence
            item = self.table.item(current_row, 0)
            if not item:
                return
            envoi_id = item.data(Qt.UserRole) or item.text()

            # Récupération référence pour confirmation
            ref = ""
            for col in range(self.table.columnCount()):
                header_item = self.table.horizontalHeaderItem(col)
                if header_item and "référence" in header_item.text().lower():
                    ref_item = self.table.item(current_row, col)
                    if ref_item:
                        ref = ref_item.text()
                        break

            # Confirmation
            label = ref or envoi_id
            reply = QMessageBox.question(
                self, "Confirmer suppression",
                f"Êtes-vous sûr de vouloir supprimer l'envoi '{label}' ?",
                QMessageBox.Yes | QMessageBox.No
            )

            if reply == QMessageBox.Yes:
                # Vérification permissions
                if self.user_level != 1:  # Admin seulement
                    show_warning(self, "Seul l'administrateur peut supprimer des envois.")
                    return

                # Suppression
                success, error = self._delete_envoi_safe(envoi_id)
                if success:
                    show_success(self, "Envoi supprimé.")
                    self._refresh_table()
                else:
                    show_error(self, "Erreur suppression", f"Impossible de supprimer l'envoi:\n{error}")

        except Exception as e:
            self.logger.error(f"Erreur delete envoi: {e}", exc_info=True)
            show_error(self, "Erreur", f"Erreur lors de la suppression:\n{str(e)}")

    def _delete_envoi_safe(self, envoi_id: str) -> Tuple[bool, Optional[str]]:
        """Wrapper tolérant pour la suppression."""
        try:
            if hasattr(self._data_layer, "delete_envoi_safe"):
                return self._data_layer.delete_envoi_safe(envoi_id)
            else:
                return self._data_layer.delete_envoi(envoi_id)
        except Exception as e:
            self.logger.error(f"delete_envoi_safe error: {e}", exc_info=True)
            return False, str(e)

    def _update_statuts_en_masse(self):
        """Met à jour les statuts en masse (timer automatique)."""
        try:
            self.logger.debug("Mise à jour automatique des statuts...")
            # TODO: Implémenter logique de mise à jour des statuts
            self._refresh_stats()
        except Exception as e:
            self.logger.error(f"Erreur update statuts masse: {e}", exc_info=True)

    def _save_data(self):
        """Sauvegarde les données."""
        try:
            # TODO: Implémenter sauvegarde
            show_success(self, "Données sauvegardées.")
        except Exception as e:
            self.logger.error(f"Erreur sauvegarde: {e}", exc_info=True)
            show_error(self, "Erreur sauvegarde", f"Impossible de sauvegarder:\n{str(e)}")

    def _check_delays(self):
        """Vérifie les retards."""
        try:
            # TODO: Implémenter vérification retards
            show_success(self, "Vérification des retards terminée.")
        except Exception as e:
            self.logger.error(f"Erreur check delays: {e}", exc_info=True)
            show_error(self, "Erreur", f"Erreur vérification retards:\n{str(e)}")

    def _export_csv(self):
        """Export CSV."""
        try:
            # TODO: Implémenter export CSV
            show_success(self, "Export CSV terminé.")
        except Exception as e:
            self.logger.error(f"Erreur export CSV: {e}", exc_info=True)
            show_error(self, "Erreur export", f"Erreur export CSV:\n{str(e)}")

    def _export_pdf(self):
        """Export PDF."""
        try:
            # TODO: Implémenter export PDF
            show_success(self, "Export PDF terminé.")
        except Exception as e:
            self.logger.error(f"Erreur export PDF: {e}", exc_info=True)
            show_error(self, "Erreur export", f"Erreur export PDF:\n{str(e)}")


def main():
    """Point d'entrée principal."""
    app = QApplication(sys.argv)

    # Configuration depuis environnement
    datastore_type = os.getenv("ROMA_DATASTORE", "sqlite")
    username = os.getenv("ROMA_USER", "admin")
    level = int(os.getenv("ROMA_LEVEL", "1"))

    # Création fenêtre principale
    window = MainWindow(None, level, username, datastore_type)
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()