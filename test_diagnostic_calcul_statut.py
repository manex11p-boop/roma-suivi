#!/usr/bin/env python3

"""Test de diagnostic de la fonction _calculate_official_status"""


import sys

import os


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_calculate_official_status_diagnostic():
    """Test diagnostic de la fonction _calculate_official_status"""

    print("🔍 Diagnostic de _calculate_official_status")

    try:

        # Reproduire safe_get_column exactement comme dans main_app

        def safe_get_column(row, idx, column_name, default=0):
            """Accès sécurisé aux colonnes avec gestion robuste des erreurs"""

            try:

                if column_name in idx:

                    return row[idx[column_name]]

                return default

            except (IndexError, KeyError, TypeError):

                return default

        def to_float(value, default=0.0):
            """Conversion sécurisée vers float"""

            try:

                return float(value) if value is not None else default

            except (ValueError, TypeError):

                return default

        # Reproduire _idx exactement

        def _idx(headers):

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
                "etat_reception": H.get("état réception", H.get("etat réception", 16)),
                "commentaire_recep": H.get("commentaire réception", 15),
                "receptionnaire": H.get("réceptionnaire", 13),
            }

        # Reproduire la logique de _calculate_official_status

        def _calculate_official_status_debug(envoi_row, idx):

            print("🔍 DEBUG: Entrée de _calculate_official_status")

            print(f"   📊 Row: {envoi_row}")

            print(f"   📋 Idx: {idx}")

            try:

                # Récupération sécurisée des données avec safe_get_column

                qte_recue = to_float(safe_get_column(envoi_row, idx, "qrec", 0), 0)

                ecart = to_float(safe_get_column(envoi_row, idx, "ecart", 0), 0)

                date_reception_effective = safe_get_column(
                    envoi_row, idx, "date_recep", ""
                )

                date_envoi = safe_get_column(envoi_row, idx, "date_envoi", "")

                date_prevue = safe_get_column(envoi_row, idx, "date_prev", "")

                etat_reception = safe_get_column(envoi_row, idx, "etat_reception", "")

                print("   📊 Variables extraites:")

                print(f"      qte_recue: {qte_recue}")

                print(f"      ecart: {ecart}")

                print(f"      date_reception_effective: '{date_reception_effective}'")

                print(f"      etat_reception: '{etat_reception}'")

                # 🎯 PRIORITÉ ADMINISTRATIVE ABSOLUE

                print("   🔍 Vérification priorité administrative...")

                commentaire_recp = safe_get_column(
                    envoi_row, idx, "commentaire_recep", ""
                )

                print(
                    f"      commentaire_recep (clé: 'commentaire_recep'): '{commentaire_recp}'"
                )

                print(
                    f"      Index commentaire_recep: {idx.get('commentaire_recep', 'NOT FOUND')}"
                )

                if "commentaire_recep" in idx:

                    actual_value = (
                        envoi_row[idx["commentaire_recep"]]
                        if idx["commentaire_recep"] < len(envoi_row)
                        else "INDEX_OUT_OF_BOUNDS"
                    )

                    print(f"      Valeur directe à l'index: '{actual_value}'")

                if (
                    commentaire_recp
                    and commentaire_recp.strip()
                    and commentaire_recp != "None"
                ):

                    print("   ✅ PRIORITÉ ADMIN ACTIVÉE: Retour 'Conforme'")

                    return "Conforme"

                else:

                    print("   ❌ PRIORITÉ ADMIN NON ACTIVÉE")

                    print(f"      commentaire_recp exists: {bool(commentaire_recp)}")

                    print(
                        f"      après strip(): '{commentaire_recp.strip() if commentaire_recp else 'None'}'"
                    )

                    print(
                        f"      != 'None': {commentaire_recp != 'None' if commentaire_recp else False}"
                    )

                # Suite de la logique (simplifié pour le test)

                qte_prevue = to_float(safe_get_column(envoi_row, idx, "qprev", 0), 0)

                if qte_prevue <= 0:

                    print(f"   ❌ Quantité prévue invalide: {qte_prevue}")

                    return "Action requise"

                # Écarts de quantité

                if ecart != 0 and qte_recue > 0:

                    print(f"   ❌ Écart détecté: {ecart} (qte_recue: {qte_recue})")

                    return "Action requise"

                # État de réception non conforme

                if etat_reception and etat_reception.lower() in [
                    "endommagé",
                    "incomplet",
                    "non-conforme",
                    "refusé",
                ]:

                    print(f"   ❌ État réception non conforme: '{etat_reception}'")

                    return "Action requise"

                print("   ✅ Calcul automatique: 'Conforme'")

                return "Conforme"

            except Exception as e:

                print(f"   ❌ ERREUR dans _calculate_official_status: {e}")

                import traceback

                traceback.print_exc()

                return "Erreur"

        # Test avec données réalistes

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
            "Commentaire réception",
            "État réception",
            "Coût transport",
            "Transporteur",
            "Mode",
        ]

        # Cas 1: Envoi avec écart MAIS avec commentaire de résolution

        test_row_avec_commentaire = [
            1,
            "REF001",
            "Standard",
            "Test",
            "Exp",
            "Dest",
            "Addr",
            "2024-01-01",
            "Action requise",
            10,
            8,
            -2,
            5.0,
            "2024-01-02",
            "Admin",
            "Résolution: conforme malgré écart",
            "Reçu",
            100.0,
            "Transport",
            "Standard",
        ]

        idx = _idx(test_headers)

        print("\n🧪 TEST AVEC COMMENTAIRE DE RÉSOLUTION")

        print("=" * 60)

        result = _calculate_official_status_debug(test_row_avec_commentaire, idx)

        print(f"🎯 RÉSULTAT FINAL: '{result}'")

        expected = "Conforme"

        if result == expected:

            print("✅ TEST RÉUSSI: Priorité administrative fonctionne!")

        else:

            print(f"❌ TEST ÉCHOUÉ: Attendu '{expected}', reçu '{result}'")

    except Exception as e:

        print(f"❌ Erreur générale: {e}")

        import traceback

        traceback.print_exc()


if __name__ == "__main__":

    test_calculate_official_status_diagnostic()
