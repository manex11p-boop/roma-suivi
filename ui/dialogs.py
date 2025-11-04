"""
Module de dialogues centralisés pour l'application SUIVI.
Fournit des helpers standardisés pour success, warning et error avec formatage uniforme.
"""
import os
import subprocess
import sys
from pathlib import Path
from typing import Optional, Dict, Any

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (
    QMessageBox, 
    QDialog, 
    QVBoxLayout, 
    QHBoxLayout, 
    QLabel, 
    QTextEdit, 
    QPushButton,
    QScrollArea,
    QWidget
)


class DialogHelper:
    """Helper class pour afficher des dialogues standardisés avec formatage uniforme."""
    
    def __init__(self, parent=None):
        """
        Initialise le helper de dialogues.
        
        Args:
            parent: Widget parent pour les dialogues (optionnel)
        """
        self.parent = parent
    
    def show_success(self, message: str) -> None:
        """
        Affiche un dialogue de succès avec icône et formatage standardisé.
        
        Args:
            message: Message de succès à afficher
        """
        msg_box = QMessageBox(self.parent)
        msg_box.setIcon(QMessageBox.Information)
        msg_box.setWindowTitle("Succès")
        msg_box.setText(f"<b>Opération réussie</b>")
        msg_box.setInformativeText(message)
        msg_box.setStandardButtons(QMessageBox.Ok)
        msg_box.exec_()
    
    def show_warning(self, message: str) -> None:
        """
        Affiche un dialogue d'avertissement avec icône et formatage standardisé.
        
        Args:
            message: Message d'avertissement à afficher
        """
        msg_box = QMessageBox(self.parent)
        msg_box.setIcon(QMessageBox.Warning)
        msg_box.setWindowTitle("Avertissement")
        msg_box.setText(f"<b>Attention</b>")
        msg_box.setInformativeText(message)
        msg_box.setStandardButtons(QMessageBox.Ok)
        msg_box.exec_()
    
    def show_error(self, title: str, details: str, debug_info: Optional[Dict[str, Any]] = None) -> None:
        """
        Affiche un dialogue d'erreur avec détails scrollables et bouton pour ouvrir les logs.
        
        Args:
            title: Titre de l'erreur (affiché en gras)
            details: Détails de l'erreur (zone scrollable monospace)
            debug_info: Informations de debug optionnelles (dict)
        """
        dialog = ErrorDialog(self.parent, title, details, debug_info)
        dialog.exec_()


class ErrorDialog(QDialog):
    """Dialogue d'erreur personnalisé avec détails scrollables et accès aux logs."""
    
    def __init__(self, parent, title: str, details: str, debug_info: Optional[Dict[str, Any]] = None):
        super().__init__(parent)
        self.setWindowTitle("Erreur")
        self.setModal(True)
        self.resize(600, 400)
        
        # Layout principal
        layout = QVBoxLayout()
        
        # Titre en gras
        title_label = QLabel(f"<b>{title}</b>")
        title_label.setWordWrap(True)
        layout.addWidget(title_label)
        
        # Zone de détails scrollable (monospace)
        details_text = QTextEdit()
        details_text.setReadOnly(True)
        details_text.setPlainText(details)
        
        # Police monospace pour les détails
        font = QFont("Consolas", 9)
        if not font.exactMatch():
            font = QFont("Courier New", 9)
        details_text.setFont(font)
        
        layout.addWidget(details_text)
        
        # Ajout des infos de debug si disponibles
        if debug_info:
            debug_text = "\n--- Informations de debug ---\n"
            for key, value in debug_info.items():
                debug_text += f"{key}: {value}\n"
            details_text.append(debug_text)
        
        # Layout des boutons
        button_layout = QHBoxLayout()
        
        # Bouton "Voir les logs"
        log_button = QPushButton("Voir les logs")
        log_button.clicked.connect(self._open_logs)
        button_layout.addWidget(log_button)
        
        # Spacer
        button_layout.addStretch()
        
        # Bouton OK
        ok_button = QPushButton("OK")
        ok_button.clicked.connect(self.accept)
        ok_button.setDefault(True)
        button_layout.addWidget(ok_button)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
    
    def _open_logs(self) -> None:
        """Ouvre le fichier de logs dans l'explorateur ou l'éditeur par défaut de l'OS."""
        try:
            # Chemin vers le fichier de logs
            log_path = Path("logs/app.log")
            
            # Vérifier si le fichier existe
            if not log_path.exists():
                QMessageBox.warning(self, "Logs non trouvés", 
                                  f"Le fichier de logs '{log_path}' n'existe pas encore.")
                return
            
            # Ouvrir le fichier selon l'OS
            if sys.platform == "win32":
                os.startfile(str(log_path))
            elif sys.platform == "darwin":  # macOS
                subprocess.run(["open", str(log_path)])
            else:  # Linux et autres Unix
                subprocess.run(["xdg-open", str(log_path)])
                
        except Exception as e:
            QMessageBox.critical(self, "Erreur", 
                               f"Impossible d'ouvrir les logs:\n{str(e)}")


# Fonctions de commodité globales
def show_success(parent, message: str) -> None:
    """Fonction de commodité pour afficher un succès."""
    helper = DialogHelper(parent)
    helper.show_success(message)


def show_warning(parent, message: str) -> None:
    """Fonction de commodité pour afficher un avertissement."""
    helper = DialogHelper(parent)
    helper.show_warning(message)


def show_error(parent, title: str, details: str, debug_info: Optional[Dict[str, Any]] = None) -> None:
    """Fonction de commodité pour afficher une erreur."""
    helper = DialogHelper(parent)
    helper.show_error(title, details, debug_info)