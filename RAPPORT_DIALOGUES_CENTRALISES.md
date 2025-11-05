# Rapport: Centralisation des dialogues avec raccourci vers les logs

## Résumé de l'implémentation

### Nouveau module `ui/dialogs.py`
- **Framework détecté**: PyQt5 (selon les imports existants dans `main_app.py`)
- **Classes créées**:
  - `DialogHelper`: Classe principale pour gérer les dialogues standardisés
  - `ErrorDialog`: Dialogue personnalisé pour les erreurs avec détails scrollables

### Fonctionnalités implémentées

#### 1. Méthodes de dialogue centralisées
- `show_success(message: str)`: Affichage de succès avec icône Information
- `show_warning(message: str)`: Affichage d'avertissement avec icône Warning
- `show_error(title: str, details: str, debug_info: dict | None)`: Affichage d'erreur avec détails avancés

#### 2. Formatage uniforme
- **Titre**: Affiché en gras (`<b>titre</b>`)
- **Détails**: Zone scrollable avec police monospace (Consolas/Courier New)
- **Debug info**: Section optionnelle pour informations techniques

#### 3. Bouton "Voir les logs"
- **Fonctionnalité**: Ouvre le fichier `logs/app.log` dans l'OS par défaut
- **Support multi-OS**:
  - Windows: `os.startfile()`
  - macOS: `subprocess.run(["open", path])`
  - Linux: `subprocess.run(["xdg-open", path])`
- **Gestion d'erreur**: Vérification d'existence + dialogue d'erreur si problème

#### 4. Fonctions de commodité globales
```python
from ui.dialogs import show_success, show_warning, show_error

show_success(parent, "Message de succès")
show_warning(parent, "Message d'avertissement")
show_error(parent, "Titre", "Détails", {"debug": "info"})
```

### Intégration dans `main_app.py`

#### Modifications apportées
1. **Import ajouté**:
   ```python
   from ui.dialogs import DialogHelper
   ```

2. **Initialisation dans MainWindow**:
   ```python
   # Dans __init__()
   self.dialog_helper = DialogHelper(self)
   ```

3. **Remplacements effectués** (exemples):
   ```python
   # AVANT
   QMessageBox.information(self, "Succès", "Envoi créé.")
   # APRÈS
   self.dialog_helper.show_success("Envoi créé.")

   # AVANT
   QMessageBox.critical(self, "Erreur", "Identifiants invalides.")
   # APRÈS
   self.dialog_helper.show_error("Erreur d'authentification", "Identifiants invalides.")
   ```

### Tests de validation

#### 1. Test des dialogues (`test_dialogs.py`)
- Validation du helper avec parent
- Test des fonctions de commodité
- Test du dialogue d'erreur avec debug info et bouton logs

#### 2. Log factice créé (`logs/app.log`)
- Fichier de test avec entrées variées (INFO, WARNING, ERROR, DEBUG)
- Validation de l'ouverture par le bouton "Voir les logs"

### Commit réalisé
```
commit 41e3f47f
feat(ui): centralize success/error dialogs with log shortcut
```

## Avantages de cette implémentation

### 1. Centralisation
- Un seul point de contrôle pour tous les dialogues
- Cohérence visuelle garantie dans toute l'application
- Facilité de maintenance et évolution

### 2. Fonctionnalités avancées
- Détails scrollables pour messages longs
- Informations de debug structurées
- Accès direct aux logs pour diagnostic

### 3. Réutilisabilité
- Helper réutilisable dans toutes les fenêtres
- Fonctions globales pour usage ponctuel
- Pattern extensible pour nouveaux types de dialogues

### 4. Robustesse
- Gestion d'erreur pour ouverture des logs
- Support multi-OS automatique
- Validation des paramètres

## Usage recommandé

### Dans une classe avec DialogHelper
```python
class MyWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.dialog_helper = DialogHelper(self)

    def on_success(self):
        self.dialog_helper.show_success("Opération réussie!")

    def on_error(self):
        debug_info = {"timestamp": datetime.now(), "user": self.username}
        self.dialog_helper.show_error("Erreur critique",
                                     "Détails de l'erreur...", debug_info)
```

### Usage ponctuel
```python
from ui.dialogs import show_error

def handle_error(parent, error):
    show_error(parent, "Erreur", str(error))
```

## Migration continue

Pour compléter la migration, il reste à remplacer les autres occurrences de `QMessageBox` dans `main_app.py`:
- Environ 15-20 occurrences restantes
- Pattern similaire de remplacement
- Tests de régression nécessaires

Cette implémentation fournit une base solide pour l'évolution future des dialogues de l'application.
