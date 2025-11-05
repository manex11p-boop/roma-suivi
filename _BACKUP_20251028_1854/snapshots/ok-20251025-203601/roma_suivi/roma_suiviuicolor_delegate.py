# -*- coding: utf-8 -*-

from __future__ import annotations


"""Delegate Qt pour la coloration conditionnelle des envois."""


from PyQt5.QtCore import Qt

from PyQt5.QtGui import QColor, QBrush

from PyQt5.QtWidgets import QStyledItemDelegate


from ..models.shipment import Shipment, determiner_couleur

from ..config import RomaConfig


class RowColorDelegate(QStyledItemDelegate):
    """Applique des couleurs de fond selon le statut."""

    def __init__(self, config: RomaConfig, parent=None):

        super().__init__(parent)

        self.config = config

    def paint(self, painter, option, index):  # pragma: no cover - nà©cessite Qt

        shipment = index.data(role=Qt.UserRole)

        if isinstance(shipment, Shipment):

            hex_color = determiner_couleur(shipment, self.config)

            option.backgroundBrush = QBrush(QColor(hex_color))

        super().paint(painter, option, index)
