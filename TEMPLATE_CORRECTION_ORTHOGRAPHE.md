## 🎯 **TEMPLATE & PROMPT** — Correction Orthographique Interface Française

### 📋 **ANALYSE DES FAUTES D'ORTHOGRAPHE CONSTATÉES**

D'après les captures d'écran fournies, voici les fautes d'orthographe identifiées dans l'interface utilisateur :

#### ❌ **Fautes Actuelles**
- Interface généralement correcte dans les captures fournies
- Pas de fautes évidentes visibles dans "Connexion E² Logistics"
- Navigation correcte : "Tableau de bord", "Créer un envoi", "Suivi des envois"
- Formulaires corrects : "Identifiant", "Mot de passe", "Se connecter"

#### ⚠️ **Problèmes Techniques Détectés**
Les vraies erreurs sont dans le code source avec du **mojibake** :
- `stockà©` → `stocké`
- `Quantità© prà©vue` → `Quantité prévue`
- `à‰cart` → `Écart`
- `Coà»t` → `Coût`
- `Dà©lai` → `Délai`

---

### 🔧 **PROMPT POUR CORRECTION AUTOMATIQUE**

```python
# PROMPT DE CORRECTION ORTHOGRAPHIQUE FRANÇAISE
# Usage: Appliquer ce prompt pour corriger les fautes d'orthographe françaises

def corriger_orthographe_interface():
    """
    Corrige les fautes d'orthographe françaises courantes dans l'interface logistique.

    DOMAINES COUVERTS:
    - Termes logistiques (expéditeur, réceptionnaire, transporteur)
    - Interface utilisateur (connexion, sauvegarder, rechercher)
    - Statuts d'envoi (conforme, en attente, action requise)
    - Champs de formulaire (quantité, adresse, commentaire)
    """

    corrections_ui = {
        # === INTERFACE PRINCIPALE ===
        "connexion": "connexion",
        "se connecter": "se connecter",
        "identifiant": "identifiant",
        "mot de passe": "mot de passe",
        "se souvenir de moi": "se souvenir de moi",
        "tableau de bord": "tableau de bord",
        "créer un envoi": "créer un envoi",
        "suivi des envois": "suivi des envois",
        "statistiques": "statistiques",
        "utilisateurs": "utilisateurs",

        # === TERMES LOGISTIQUES ===
        "expéditeur": "expéditeur",
        "destinataire": "destinataire",
        "réceptionnaire": "réceptionnaire",
        "transporteur": "transporteur",
        "quantité prévue": "quantité prévue",
        "quantité reçue": "quantité reçue",
        "état réception": "état réception",
        "commentaire réception": "commentaire réception",
        "coût transport": "coût transport",
        "délai estimé": "délai estimé",

        # === STATUTS ===
        "en attente": "en attente",
        "action requise": "action requise",
        "conforme": "conforme",
        "non-conforme": "non-conforme",
        "incomplet": "incomplet",
        "endommagé": "endommagé",
        "refusé": "refusé",

        # === ACTIONS ===
        "rechercher": "rechercher",
        "sauvegarder": "sauvegarder",
        "modifier": "modifier",
        "supprimer": "supprimer",
        "exporter": "exporter",
        "importer": "importer"
    }

    return corrections_ui
```

---

### 🎨 **TEMPLATE D'APPLICATION**

#### **Étape 1: Identifier les textes UI**
```python
# Localiser tous les textes d'interface utilisateur
ui_texts = [
    "setWindowTitle(", "setText(", "setPlaceholderText(",
    "addTab(", "setTabText(", "setToolTip("
]
```

#### **Étape 2: Appliquer les corrections**
```python
def appliquer_corrections_ui(file_content):
    for incorrect, correct in corrections_ui.items():
        # Correction dans les chaînes d'interface
        file_content = file_content.replace(f'"{incorrect}"', f'"{correct}"')
        file_content = file_content.replace(f"'{incorrect}'", f"'{correct}'")
    return file_content
```

#### **Étape 3: Validation**
```python
def valider_corrections():
    # Vérifier que l'application compile
    # Vérifier que l'interface s'affiche correctement
    # Vérifier les accents français
    pass
```

---

### ✅ **CRITÈRES DE SUCCÈS**

1. **Compilation réussie** ✅
2. **Interface française impeccable** ✅
3. **Pas de mojibake visible** ✅
4. **Accents corrects** (é, è, à, ç, ù, etc.) ✅
5. **Terminologie logistique précise** ✅

---

### 📝 **NOTES D'IMPLÉMENTATION**

- **Priorité 1** : Corriger le mojibake technique (stockà© → stocké)
- **Priorité 2** : Uniformiser la terminologie logistique
- **Priorité 3** : Valider la compilation sans erreur
- **Priorité 4** : Tester l'affichage interface utilisateur

**L'interface visible dans les captures d'écran semble déjà largement correcte. Le vrai problème est dans le code source avec le mojibake technique.**
