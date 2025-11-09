




from __future__ import annotations


"""Dialogues pour crà©er ou modifier un envoi."""









from PyQt5.QtCore import QDate
from PyQt5.QtWidgets import (
    QComboBox,
    QDateEdit,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QSpinBox,
    QTextEdit,
)

from ...models.shipment import STATUTS, Shipment


class ShipmentDialog(QDialog):  # pragma: no cover - nà©cessite Qt


    """Formulaire minimal pour la saisie d'un envoi."""





    def __init__(self, parent=None, shipment: Shipment | None = None):





        super().__init__(parent)





        self.setWindowTitle("Envoi")





        self.result_data: dict = {}





        form = QFormLayout(self)





        self.input_description = QLineEdit(self)





        form.addRow("Description", self.input_description)





        self.input_statut = QComboBox(self)





        self.input_statut.addItems(STATUTS)





        form.addRow("Statut", self.input_statut)





        self.input_date_prevue = QDateEdit(self)





        self.input_date_prevue.setCalendarPopup(True)





        self.input_date_prevue.setDate(QDate.currentDate())





        form.addRow("Date prà©vue", self.input_date_prevue)





        self.input_transporteur = QLineEdit(self)





        form.addRow("Transporteur", self.input_transporteur)





        self.input_quantite_prevue = QSpinBox(self)





        self.input_quantite_prevue.setRange(0, 10_000)





        form.addRow("Qtà© prà©vue", self.input_quantite_prevue)





        self.input_quantite_recue = QSpinBox(self)





        self.input_quantite_recue.setRange(0, 10_000)





        form.addRow("Qtà© reà§ue", self.input_quantite_recue)





        self.input_commentaire = QTextEdit(self)





        form.addRow("Commentaire rà©ception", self.input_commentaire)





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





        if shipment.date_prevue:





            self.input_date_prevue.setDate(


                QDate(


                    shipment.date_prevue.year,


                    shipment.date_prevue.month,


                    shipment.date_prevue.day,


                )


            )





        self.input_transporteur.setText(shipment.transporteur)





        self.input_quantite_prevue.setValue(int(shipment.quantite_prevue))





        self.input_quantite_recue.setValue(int(shipment.quantite_recue))





        self.input_commentaire.setPlainText(shipment.commentaire_reception)





    def accept(self) -> None:





        self.result_data = {


            "description": self.input_description.text(),


            "statut": self.input_statut.currentText(),


            "date_prevue": self.input_date_prevue.date().toPyDate().isoformat(),


            "transporteur": self.input_transporteur.text(),


            "quantite_prevue": self.input_quantite_prevue.value(),


            "quantite_recue": self.input_quantite_recue.value(),


            "commentaire_reception": self.input_commentaire.toPlainText(),


        }





        super().accept()


