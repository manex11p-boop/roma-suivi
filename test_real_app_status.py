#!/usr/bin/env python3

"""Test avec l'application réelle pour diagnostiquer le problème de statut"""


import sys

import os


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_real_app_status():
    """Test avec l'application réelle"""

    print("🔍 Test avec l'application réelle")

    try:

        # Importer main_app pour tester la vraie fonction

        # Créer des headers comme dans l'app réelle (obtenir depuis SQLiteAdapter)

        # Nous utiliserons les headers typiques de SQLiteAdapter

        real_headers = [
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
            "Commentaire réception",
            "État réception",
            "Coût transport",
            "Transporteur",
            "Mode",
        ]

        print(f"📊 Headers réels: {real_headers}")

        # Créer une instance MainWindow (factice)

        class MockMainWindow:

            def _idx(self, headers):

                H = {h.lower(): i for i, h in enumerate(headers)}

                return {
                    "id": H.get("id", 0),
                    "statut": H.get("statut", 7),
                    "date_envoi": H.get("date d'envoi", 6),
                    "date_prev": H.get("date prévue", 16),
                    "ecart": H.get("écart", 10),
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
                    "etat_reception": H.get(
                        "état réception", H.get("etat réception", 16)
                    ),
                    "commentaire_recep": H.get("commentaire réception", 15),
                    "receptionnaire": H.get("réceptionnaire", 13),
                }

            def _calculate_official_status(self, envoi_row, idx):
                """Copie de la vraie fonction pour debug"""

                try:

                    print("🔍 _calculate_official_status RÉEL appelée")

                    print(f"   📊 Row length: {len(envoi_row)}")

                    print(f"   📋 Idx keys: {list(idx.keys())}")

                    # Import des fonctions helper de main_app

                    from main_app import safe_get_column, to_float

                    # Récupération sécurisée des données avec safe_get_column

                    qte_recue = to_float(safe_get_column(envoi_row, idx, "qrec", 0), 0)

                    ecart = to_float(safe_get_column(envoi_row, idx, "ecart", 0), 0)

                    date_reception_effective = safe_get_column(
                        envoi_row, idx, "date_recep", ""
                    )

                    date_envoi = safe_get_column(envoi_row, idx, "date_envoi", "")

                    date_prevue = safe_get_column(envoi_row, idx, "date_prev", "")

                    etat_reception = safe_get_column(
                        envoi_row, idx, "etat_reception", ""
                    )

                    print("   📊 Données extraites:")

                    print(f"      qte_recue: {qte_recue}")

                    print(f"      ecart: {ecart}")

                    print(f"      etat_reception: '{etat_reception}'")

                    # 🎯 PRIORITÉ ADMINISTRATIVE ABSOLUE

                    print("   🔍 Vérification priorité admin...")

                    commentaire_recp = safe_get_column(
                        envoi_row, idx, "commentaire_recep", ""
                    )

                    print(f"      commentaire_recep: '{commentaire_recp}'")

                    print(f"      Type: {type(commentaire_recp)}")

                    print(f"      Longueur: {len(str(commentaire_recp))}")

                    print(f"      Après strip(): '{str(commentaire_recp).strip()}'")

                    print(
                        f"      Condition strip(): {bool(str(commentaire_recp).strip())}"
                    )

                    print(
                        f"      Condition != 'None': {str(commentaire_recp) != 'None'}"
                    )

                    if (
                        commentaire_recp
                        and str(commentaire_recp).strip()
                        and str(commentaire_recp) != "None"
                    ):

                        print("   ✅ PRIORITÉ ADMIN: Retour 'Conforme'")

                        return "Conforme"

                    else:

                        print("   ❌ PRIORITÉ ADMIN NON ACTIVÉE")

                    # Suite de la logique (extrait simplifié)

                    qte_prevue = to_float(
                        safe_get_column(envoi_row, idx, "qprev", 0), 0
                    )

                    if qte_prevue <= 0:

                        print(f"   → Quantité prévue invalide: {qte_prevue}")

                        return "Action requise"

                    if ecart != 0 and qte_recue > 0:

                        print(f"   → Écart détecté: {ecart}")

                        return "Action requise"

                    if etat_reception and str(etat_reception).lower() in [
                        "endommagé",
                        "incomplet",
                        "non-conforme",
                        "refusé",
                    ]:

                        print(f"   → État non conforme: '{etat_reception}'")

                        return "Action requise"

                    print("   → Calcul automatique: 'Conforme'")

                    return "Conforme"

                except Exception as e:

                    print(f"   ❌ ERREUR: {e}")

                    import traceback

                    traceback.print_exc()

                    return "Erreur"

        mock_window = MockMainWindow()

        # Test avec envoi ayant un commentaire de résolution

        test_row = [
            1,
            "REF001",
            "Standard",
            "Test description",
            "Expéditeur",
            "Destinataire",
            "Adresse test",
            "2024-01-01",
            "Action requise",
            10.0,
            8.0,
            -2.0,
            5.0,  # Écart de -2
            "2024-01-02",
            "Admin",
            "Résolution administrative: conforme malgré écart mineur",
            "Reçu",
            100.0,
            "Transport",
            "Standard",
        ]

        print("\n🧪 TEST AVEC APPLICATION RÉELLE")

        print("=" * 60)

        idx = mock_window._idx(real_headers)

        print(f"📋 Index mapping: {idx}")

        result = mock_window._calculate_official_status(test_row, idx)

        print(f"\n🎯 RÉSULTAT: '{result}'")

        if result == "Conforme":

            print("✅ La fonction fonctionne correctement!")

            print(
                "💡 Le problème doit être ailleurs (peut-être dans la sauvegarde ou l'affichage)"
            )

        else:

            print(f"❌ Problème dans la fonction: attendu 'Conforme', reçu '{result}'")

    except Exception as e:

        print(f"❌ Erreur générale: {e}")

        import traceback

        traceback.print_exc()


if __name__ == "__main__":

    test_real_app_status()
