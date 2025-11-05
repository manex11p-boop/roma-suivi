#!/usr/bin/env python3

"""Test final de la priorité administrative - méthodes isolées"""


import sys

import os


# Ajouter le répertoire racine au chemin

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def safe_get_column(row, idx, key, default=""):
    """Copie de la fonction safe_get_column de main_app"""

    try:

        col_idx = idx.get(key, -1)

        if col_idx >= 0 and col_idx < len(row):

            val = row[col_idx]

            return val if val is not None else default

        return default

    except (IndexError, KeyError, TypeError):

        return default


def test_idx_function():
    """Test de la fonction _idx pour créer le mapping"""

    # Reproduire la logique de _idx de MainWindow

    def _idx(headers):

        H = {h.lower(): i for i, h in enumerate(headers)}

        return {
            "id": H.get("id", 0),
            "statut": H.get("statut", 7),
            "date_envoi": H.get("date d'envoi", 6),
            "date_prev": H.get("date prévue", 16),
            "ecart": H.get("écart", 10),
            # ✅ CORRECTION : Support both SQLiteAdapter and FirebaseManager headers (minuscules)
            "qprev": H.get("quantité prévue", H.get("qté prévue", 8)),
            "qrec": H.get("quantité réceptionnée", H.get("qté reçue", 9)),
            "dest": H.get("destinataire", 4),
            "reference": H.get("référence", 3),
            "delai": H.get("délai (calculé)", 11),
            "date_recep": H.get("date de réception", 13),
            "cout": H.get("coût transport", 20),
            "poids": H.get("poids (kg)", 17),
            "transp": H.get("transporteur", 18),
            "mode": H.get("mode", 19),
            # ✅ CORRECTION : Ajouter les mappings manquants pour les autres colonnes
            "etat_reception": H.get("état réception", H.get("etat réception", 16)),
            "commentaire_recep": H.get("commentaire réception", 15),
            "receptionnaire": H.get("réceptionnaire", 13),
        }

    # Headers de test (français comme dans SQLiteAdapter)

    test_headers = [
        "ID",
        "Référence",
        "Type",
        "Description",
        "Expéditeur",
        "Destinataire",
        "Adresse",
        "Date d'envoi",
        "Statut",
        "Qté prévue",
        "Qté reçue",
        "Écart",
        "Poids (kg)",
        "Date de réception",
        "Réceptionnaire",
        "Commentaire réception",  # Index 15 - IMPORTANT!
        "État réception",
        "Coût transport",
        "Transporteur",
        "Mode",
    ]

    print("🧪 Test de la fonction _idx")

    print(f"📊 Headers: {test_headers}")

    # Créer l'index

    idx = _idx(test_headers)

    print(f"🗂️ Mapping créé: {idx}")

    # Vérifier la clé commentaire_recep

    if "commentaire_recep" in idx:

        col_index = idx["commentaire_recep"]

        print(f"✅ Clé 'commentaire_recep' → Index: {col_index}")

        # Vérifier que l'index pointe bien vers "Commentaire réception"

        if col_index < len(test_headers):

            header_name = test_headers[col_index]

            print(f"📍 Index {col_index} → Header: '{header_name}'")

            if header_name == "Commentaire réception":

                print("✅ Mapping correct!")

                return idx, col_index

            else:

                print(
                    f"❌ Mapping incorrect! Attendu 'Commentaire réception', trouvé '{header_name}'"
                )

        else:

            print(f"❌ Index {col_index} hors limite (headers: {len(test_headers)})")

    else:

        print("❌ Clé 'commentaire_recep' NOT trouvée!")

        print(f"   Clés disponibles: {list(idx.keys())}")

    return None, None


def test_calculate_official_status_logic():
    """Test de la logique de priorité administrative"""

    print("\n🧪 Test de la logique de priorité administrative")

    # Reproduire la logique simplifiée de _calculate_official_status

    def _calculate_official_status_simplified(envoi_row, idx):

        try:

            # 🚨 PRIORITÉ ABSOLUE : Si validation administrative existe, ignorer tous les autres critères

            commentaire_recp = safe_get_column(envoi_row, idx, "commentaire_recep", "")

            if (
                commentaire_recp
                and commentaire_recp.strip()
                and commentaire_recp != "None"
            ):

                return "Conforme"  # Validation administrative = priorité absolue

            # Sinon, calcul automatique basique (pour test)

            ecart = safe_get_column(envoi_row, idx, "ecart", 0)

            if ecart == 0:

                return "Conforme"

            else:

                return "Non conforme"

        except Exception as e:

            print(f"❌ Erreur dans calcul: {e}")

            return "Erreur"

    # Récupérer l'index de test

    idx, commentaire_col = test_idx_function()

    if idx is None:

        print("❌ Impossible de continuer sans mapping correct")

        return

    # Ligne de test avec commentaire de résolution

    test_row = [
        1,  # ID (0)
        "REF001",  # Référence (1)
        "Standard",  # Type (2)
        "Test description",  # Description (3)
        "Expéditeur Test",  # Expéditeur (4)
        "Destinataire Test",  # Destinataire (5)
        "Adresse Test",  # Adresse (6)
        "2024-01-01",  # Date d'envoi (7)
        "En attente",  # Statut (8)
        10,  # Qté prévue (9)
        8,  # Qté reçue (10)
        -2,  # Écart (11) -> normalement "Non conforme"
        5.5,  # Poids (kg) (12)
        "2024-01-02",  # Date de réception (13)
        "Réceptionnaire Test",  # Réceptionnaire (14)
        "Résolution administrative - conforme malgré écart",  # Commentaire réception (15) - CLEF!
        "Reçu",  # État réception (16)
        100.0,  # Coût transport (17)
        "Transporteur Test",  # Transporteur (18)
        "Standard",  # Mode (19)
    ]

    print(f"📦 Ligne de test créée avec {len(test_row)} colonnes")

    print(
        f"📝 Commentaire résolution (index {commentaire_col}): '{test_row[commentaire_col]}'"
    )

    print(f"🔢 Écart (normalement cause 'Non conforme'): {test_row[idx['ecart']]}")

    # TEST 1: Avec commentaire (doit être "Conforme" malgré écart)

    print("\n🧪 TEST 1: Avec commentaire de résolution")

    statut1 = _calculate_official_status_simplified(test_row, idx)

    print(f"🎯 Résultat: '{statut1}'")

    if statut1 == "Conforme":

        print("✅ SUCCÈS: Priorité administrative respectée!")

    else:

        print(f"❌ ÉCHEC: Attendu 'Conforme', reçu '{statut1}'")

    # TEST 2: Sans commentaire (calcul automatique)

    print("\n🧪 TEST 2: Sans commentaire de résolution")

    test_row_sans_commentaire = test_row.copy()

    test_row_sans_commentaire[commentaire_col] = ""  # Vider le commentaire

    statut2 = _calculate_official_status_simplified(test_row_sans_commentaire, idx)

    print(f"🎯 Résultat: '{statut2}'")

    print("ℹ️  (Attendu 'Non conforme' à cause de l'écart de -2)")

    # RÉSUMÉ

    print("\n📊 Résumé:")

    print(
        f"  Test 1 (avec commentaire): {'✅ RÉUSSI' if statut1 == 'Conforme' else '❌ ÉCHOUÉ'}"
    )

    print(
        f"  Test 2 (sans commentaire): {'✅ RÉUSSI' if statut2 == 'Non conforme' else '❌ ÉCHOUÉ'}"
    )


def main():
    """Fonction principale"""

    print("🧪 Tests isolés de la priorité administrative absolue")

    print("=" * 60)

    try:

        test_calculate_official_status_logic()

    except Exception as e:

        print(f"❌ Erreur générale: {e}")

        import traceback

        traceback.print_exc()


if __name__ == "__main__":

    main()
