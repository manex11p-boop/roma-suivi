from __future__ import annotations

"""Dialogues pour crÃ©er ou modifier un envoi."""


from datetime import date, datetime, timezone, timedelta
from typing import Dict, Optional

from PyQt5.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QSpinBox,
    QTextEdit,
    QLabel,
    QFrame,
    QHBoxLayout,
    QWidget,
)

from ...models.shipment import Shipment, STATUTS


class ShipmentDialog(QDialog):  # pragma: no cover - nÃ©cessite Qt
    """Formulaire minimal pour la saisie d'un envoi."""

    def __init__(self, parent=None, shipment: Optional[Shipment] = None):
        super().__init__(parent)
        self.setWindowTitle("Envoi")
        self.result_data: Dict = {}

        form = QFormLayout(self)

        self.input_description = QLineEdit(self)
        form.addRow("Description", self.input_description)

        self.input_statut = QComboBox(self)
        self.input_statut.addItems(STATUTS)
        form.addRow("Statut", self.input_statut)

        # ETA input now uses relative compact fields (days + hours) + read-only preview
        self.in_eta_days = QSpinBox(self)
        self.in_eta_days.setRange(0, 365)
        self.in_eta_days.setValue(0)
        self.in_eta_days.setToolTip("Nombre de jours à ajouter à maintenant")

        self.in_eta_hours = QSpinBox(self)
        self.in_eta_hours.setRange(0, 23)
        self.in_eta_hours.setValue(0)
        self.in_eta_hours.setToolTip("Nombre d'heures supplémentaires")

        eta_block = QFrame(self)
        eta_block.setObjectName("etaBlock")
        eta_inner = QHBoxLayout(eta_block)
        eta_inner.setContentsMargins(0, 0, 0, 0)
        eta_inner.setSpacing(6)
        eta_inner.addWidget(QLabel("Jours"))
        eta_inner.addWidget(self.in_eta_days)
        eta_inner.addWidget(QLabel("Heures"))
        eta_inner.addWidget(self.in_eta_hours)
        eta_inner.addStretch(1)

        self.lbl_eta_calc = QLabel("")
        self.lbl_eta_calc.setStyleSheet("color:#6B7A90;font-size:12px;padding-top:6px;")

        eta_container = QWidget(self)
        QFormLayout(eta_container)
        # we will place the compact block and the preview below via a small wrapper
        form.addRow("Délai estimé", eta_block)
        form.addRow(self.lbl_eta_calc)

        # connect changes
        self.in_eta_days.valueChanged.connect(self._recalc_eta_preview)
        self.in_eta_hours.valueChanged.connect(self._recalc_eta_preview)
        try:
            self._recalc_eta_preview()
        except Exception:
            self.lbl_eta_calc.setText("")

        self.input_transporteur = QLineEdit(self)
        form.addRow("Transporteur", self.input_transporteur)

        self.input_quantite_prevue = QSpinBox(self)
        self.input_quantite_prevue.setRange(0, 10_000)
        form.addRow("QtÃ© prÃ©vue", self.input_quantite_prevue)

        self.input_quantite_recue = QSpinBox(self)
        self.input_quantite_recue.setRange(0, 10_000)
        form.addRow("QtÃ© reÃ§ue", self.input_quantite_recue)

        self.input_commentaire = QTextEdit(self)
        form.addRow("Commentaire rÃ©ception", self.input_commentaire)

        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel, parent=self
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        form.addRow(buttons)

        if shipment:
            self._load_shipment(shipment)

    def _load_shipment(self, shipment: Shipment) -> None:
        self.input_description.setText(shipment.description)
        self.input_statut.setCurrentText(shipment.statut)
        # If an absolute ETA exists, initialize the relative controls to show the delta
        try:
            if shipment.date_prevue:
                # shipment.date_prevue can be a date/datetime or string
                dt = None
                if isinstance(shipment.date_prevue, str):
                    try:
                        dt = datetime.fromisoformat(shipment.date_prevue)
                    except Exception:
                        try:
                            dt = datetime.strptime(shipment.date_prevue, "%Y-%m-%d")
                        except Exception:
                            dt = None
                elif isinstance(shipment.date_prevue, datetime):
                    dt = shipment.date_prevue
                elif isinstance(shipment.date_prevue, date):
                    dt = datetime.combine(shipment.date_prevue, datetime.min.time())

                if dt is not None:
                    # compute delta from now (UTC-aware when possible)
                    try:
                        now = datetime.now(timezone.utc)
                        if dt.tzinfo is None:
                            dt = dt.replace(tzinfo=timezone.utc)
                    except Exception:
                        now = datetime.utcnow().replace(tzinfo=timezone.utc)
                    delta = dt - now
                    if delta.total_seconds() > 0:
                        days = max(0, delta.days)
                        hours = max(
                            0,
                            int((delta - timedelta(days=days)).total_seconds() // 3600),
                        )
                        self.in_eta_days.setValue(days)
                        self.in_eta_hours.setValue(hours)
                        self._recalc_eta_preview()
        except Exception:
            pass
        self.input_transporteur.setText(shipment.transporteur)
        self.input_quantite_prevue.setValue(int(shipment.quantite_prevue))
        self.input_quantite_recue.setValue(int(shipment.quantite_recue))
        self.input_commentaire.setPlainText(shipment.commentaire_reception)

    def accept(self) -> None:
        # Validate relative ETA: must be non-zero and not in the past
        days = int(self.in_eta_days.value())
        hours = int(self.in_eta_hours.value())
        if days == 0 and hours == 0:
            from PyQt5.QtWidgets import QMessageBox

            QMessageBox.warning(
                self, "Date invalide", "Le délai estimé ne peut pas être nul."
            )
            return
        now = datetime.now(timezone.utc)
        eta = now + timedelta(days=days, hours=hours)
        if eta < now:
            from PyQt5.QtWidgets import QMessageBox

            QMessageBox.warning(
                self, "Date invalide", "L'ETA calculée est passée. Ajuste le délai."
            )
            return

        # Store ETA as ISO8601 UTC
        eta_iso = eta.astimezone(timezone.utc).isoformat()

        self.result_data = {
            "description": self.input_description.text(),
            "statut": self.input_statut.currentText(),
            "date_prevue": eta_iso,
            "transporteur": self.input_transporteur.text(),
            "quantite_prevue": self.input_quantite_prevue.value(),
            "quantite_recue": self.input_quantite_recue.value(),
            "commentaire_reception": self.input_commentaire.toPlainText(),
        }
        super().accept()

    def _recalc_eta_preview(self) -> None:
        """Recalculate ETA preview label from spinboxes and display a friendly ISO preview."""
        try:
            days = int(self.in_eta_days.value())
            hours = int(self.in_eta_hours.value())
            now = datetime.now(timezone.utc)
            eta = now + timedelta(days=days, hours=hours)
            # show local representation for convenience, but store UTC when saving
            try:
                local = eta.astimezone().strftime("%Y-%m-%d %H:%M %Z")
            except Exception:
                local = eta.strftime("%Y-%m-%d %H:%M")
            self.lbl_eta_calc.setText(f"ETA estimée : {local} (stocké en UTC)")
        except Exception:
            self.lbl_eta_calc.setText("")
