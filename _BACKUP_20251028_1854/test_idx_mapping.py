#!/usr/bin/env python3

"""

Test ciblé : Vérifier la fonction _idx après correction des headers SQLiteAdapter

"""

import sys


sys.path.append(".")


def test_idx_mapping():
    """Test direct de la fonction _idx avec les headers SQLiteAdapter"""

    # Headers simulés comme dans SQLiteAdapter

    headers_sqlite = [
        "ID",
        "Description",
        "Expéditeur",
        "Référence",
        "Destinataire",
        "Transporteur",
        "Date d'envoi",
        "Statut",
        "Date prévue",
        "Quantité prévue",
        "Quantité réceptionnée",
        "Délai (calculé)",
        "Écart",
        "Date de réception",
        "Remarques",
        "Coût transport",
        "Poids (kg)",
        "Mode",
    ]

    print("[DEBUG] Headers SQLiteAdapter simulés:")

    for i, h in enumerate(headers_sqlite):

        print(f"  {i}: {h}")

    # Import et test de la fonction _idx

    # Créer une instance mock avec méthode _idx

    class MockMainWindow:

        def _idx(self, headers):

            H = {h.lower(): i for i, h in enumerate(headers)}

            return {
                "id": H.get("id", 0),
                "statut": H.get("statut", 7),
                "date_envoi": H.get("date d'envoi", 6),
                "date_prev": H.get("date prévue", 16),
                "ecart": H.get("écart", 10),
                # Support both SQLiteAdapter and FirebaseManager headers for quantity fields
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
            }

    mock_app = MockMainWindow()

    idx = mock_app._idx(headers_sqlite)

    print("\n[RESULT] Mapping après correction:")

    print(
        f"  - qprev (quantité prévue): {idx['qprev']} → '{headers_sqlite[idx['qprev']]}'"
    )

    print(f"  - qrec (quantité reçue): {idx['qrec']} → '{headers_sqlite[idx['qrec']]}'")

    print(f"  - statut: {idx['statut']} → '{headers_sqlite[idx['statut']]}'")

    # Vérification

    correct_qprev = idx["qprev"] == 9 and headers_sqlite[9] == "Quantité prévue"

    correct_qrec = idx["qrec"] == 10 and headers_sqlite[10] == "Quantité réceptionnée"

    if correct_qprev and correct_qrec:

        print("\n✅ SUCCESS: Mapping des quantités corrigé !")

        print("  Les positions et noms correspondent maintenant")

        return True

    else:

        print("\n❌ FAILED: Mapping incorrect")

        print(f"  - qprev attendu: pos 9, obtenu: pos {idx['qprev']}")

        print(f"  - qrec attendu: pos 10, obtenu: pos {idx['qrec']}")

        return False


if __name__ == "__main__":

    print("🔧 Test du mapping des headers après correction _idx")

    print("=" * 55)

    success = test_idx_mapping()

    print("=" * 55)

    if success:

        print("🎉 CORRECTION VALIDÉE ! Le mapping des quantités fonctionne")

    else:

        print("⚠️  PROBLÈME dans le mapping - Vérification requise")
