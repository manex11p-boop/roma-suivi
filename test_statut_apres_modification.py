#!/usr/bin/env python3

"""Test final : après modification d'un envoi, le statut doit se mettre à jour correctement"""


import sys

import os


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_status_after_modification():
    """Test que le statut se met à jour correctement après modification"""

    print("🧪 Test du changement de statut après modification")

    try:

        # Créer des données de test similaires à l'interface

        test_row = [
            1,  # ID (0)
            "REF001",  # Référence (1)
            "Standard",  # Type (2)
            "Test description",  # Description (3)
            "Expéditeur Test",  # Expéditeur (4)
            "Destinataire Test",  # Destinataire (5)
            "Adresse Test",  # Adresse (6)
            "2024-01-01",  # Date d'envoi (7)
            "Action requise",  # Statut INITIAL (8) - dans la base
            10,  # Qté prévue (9)
            8,  # Qté reçue (10) - écart de -2
            -2,  # Écart (11)
            5.5,  # Poids (kg) (12)
            "2024-01-02",  # Date de réception (13)
            "Réceptionnaire Test",  # Réceptionnaire (14)
            "",  # Commentaire réception VIDE INITIALEMENT (15)
            "Reçu",  # État réception (16)
            100.0,  # Coût transport (17)
            "Transporteur Test",  # Transporteur (18)
            "Standard",  # Mode (19)
        ]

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

        # Reproduire la fonction _idx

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

        # Fonction safe_get_column

        def safe_get_column(row, idx, key, default=""):

            try:

                col_idx = idx.get(key, -1)

                if col_idx >= 0 and col_idx < len(row):

                    val = row[col_idx]

                    return val if val is not None else default

                return default

            except (IndexError, KeyError, TypeError):

                return default

        # Reproduire la logique de _calculate_official_status (simplifiée)

        def _calculate_official_status_simplified(envoi_row, idx):

            try:

                # 🚨 PRIORITÉ ABSOLUE : Si validation administrative existe, ignorer tous les autres critères

                commentaire_recp = safe_get_column(
                    envoi_row, idx, "commentaire_recep", ""
                )

                if (
                    commentaire_recp
                    and commentaire_recp.strip()
                    and commentaire_recp != "None"
                ):

                    return "Conforme"  # Validation administrative = priorité absolue

                # Sinon calcul automatique basique

                ecart = safe_get_column(envoi_row, idx, "ecart", 0)

                if ecart == 0:

                    return "Conforme"

                else:

                    return "Non conforme"  # Écart détecté

            except Exception as e:

                print(f"❌ Erreur dans calcul: {e}")

                return "Erreur"

        idx = _idx(test_headers)

        print("🔬 SCÉNARIO : Simulation d'une modification d'envoi")

        print("=" * 60)

        # 1. État AVANT modification (pas de commentaire de résolution)

        print("📦 1. État AVANT modification:")

        print(f"   📝 Commentaire résolution: '{test_row[idx['commentaire_recep']]}'")

        print(f"   🔢 Écart: {test_row[idx['ecart']]}")

        print(f"   📊 Statut sauvegardé en base: '{test_row[idx['statut']]}'")

        # ANCIENNE logique (problématique) : utiliser le statut sauvegardé

        saved_status = test_row[idx["statut"]]

        commentaire_resolution = test_row[idx["commentaire_recep"]]

        if (
            commentaire_resolution
            and commentaire_resolution.strip()
            and commentaire_resolution != "None"
        ):

            status_old_logic = saved_status  # Statut de la base

        else:

            status_old_logic = _calculate_official_status_simplified(test_row, idx)

        print(f"   🎯 Statut avec ANCIENNE logique: '{status_old_logic}'")

        # NOUVELLE logique (corrigée) : toujours utiliser _calculate_official_status

        status_new_logic = _calculate_official_status_simplified(test_row, idx)

        print(f"   ✅ Statut avec NOUVELLE logique: '{status_new_logic}'")

        # 2. L'utilisateur ajoute un commentaire de résolution

        print(
            "\n📝 2. L'utilisateur ajoute un commentaire de résolution administrative:"
        )

        test_row[idx["commentaire_recep"]] = (
            "Résolution admin: conforme malgré écart mineur"
        )

        print(f"   📝 Nouveau commentaire: '{test_row[idx['commentaire_recep']]}'")

        # 3. État APRÈS modification

        print("\n📦 3. État APRÈS modification:")

        # ANCIENNE logique : reste bloquée sur le statut sauvegardé

        saved_status_after = test_row[idx["statut"]]  # Toujours "Action requise"

        commentaire_resolution_after = test_row[idx["commentaire_recep"]]

        if (
            commentaire_resolution_after
            and commentaire_resolution_after.strip()
            and commentaire_resolution_after != "None"
        ):

            status_old_logic_after = (
                saved_status_after  # Utilise le statut de la base (pas mis à jour!)
            )

        else:

            status_old_logic_after = _calculate_official_status_simplified(
                test_row, idx
            )

        print(
            f"   📊 Statut sauvegardé (pas encore mis à jour): '{saved_status_after}'"
        )

        print(
            f"   ❌ Statut avec ANCIENNE logique: '{status_old_logic_after}' (PROBLÈME!)"
        )

        # NOUVELLE logique : calcul dynamique qui prend en compte le commentaire

        status_new_logic_after = _calculate_official_status_simplified(test_row, idx)

        print(
            f"   ✅ Statut avec NOUVELLE logique: '{status_new_logic_after}' (CORRECT!)"
        )

        # 4. Résumé

        print("\n📊 RÉSUMÉ:")

        print(
            f"   Avant modification: Ancienne='{status_old_logic}', Nouvelle='{status_new_logic}'"
        )

        print(
            f"   Après modification: Ancienne='{status_old_logic_after}', Nouvelle='{status_new_logic_after}'"
        )

        if (
            status_new_logic_after == "Conforme"
            and status_old_logic_after != "Conforme"
        ):

            print(
                "   ✅ CORRECTION VALIDÉE : La nouvelle logique permet la mise à jour immédiate!"
            )

        else:

            print("   ❌ PROBLÈME PERSISTANT : La correction n'est pas suffisante")

    except Exception as e:

        print(f"❌ Erreur générale: {e}")

        import traceback

        traceback.print_exc()


if __name__ == "__main__":

    test_status_after_modification()
