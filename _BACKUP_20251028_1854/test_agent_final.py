#!/usr/bin/env python3

# -*- coding: utf-8 -*-


"""

DIAGNOSTIC COMPLET - Agent de Codage Principal

Analyse exhaustive de la logique de statut pour finaliser la correction

"""


import sys

import os

import logging


sys.path.append(os.path.dirname(__file__))


def diagnostic_complet_agent():
    """Diagnostic complet par l'Agent de Codage Principal"""

    print("🤖 AGENT DE CODAGE PRINCIPAL - DIAGNOSTIC COMPLET")

    print("=" * 70)

    # Désactiver les logs pour un output propre

    logging.getLogger().setLevel(logging.ERROR)

    from main_app import MainWindow, FirebaseManager

    from PyQt5.QtWidgets import QApplication

    app = QApplication(sys.argv)

    try:

        # Initialiser l'application

        fb = FirebaseManager()

        window = MainWindow(fb, level=1, username="agent_principal")

        print("✅ Application initialisée avec succès")

        # Créer le mapping d'index standard

        idx = {
            "id": 0,
            "reference": 3,
            "dest": 4,
            "date_envoi": 6,
            "statut": 7,
            "qprev": 8,
            "qrec": 9,
            "ecart": 10,
            "date_recep": 13,
            "date_prev": 16,
        }

        print("🔍 TESTS EXHAUSTIFS DE LA LOGIQUE DE STATUT:")

        print("-" * 70)

        tests_cases = []

        # === SÉRIE 1: NOUVEAUX ENVOIS VALIDES ===

        print("\n📋 SÉRIE 1: NOUVEAUX ENVOIS VALIDES")

        # Test 1.1: Nouvel envoi parfait

        envoi_parfait = [
            "PERFECT_001",
            "Matériel",
            "Description parfaite",
            "REF-PERFECT-001",
            "Client Parfait",
            "Adresse complète",
            "2025-10-28",
            "En attente",
            "100.0",
            "0",
            "100.0",
            "",
            "",
            "",
            "",
            "",
            "2025-10-30",
        ]

        statut_parfait = window._calculate_official_status(envoi_parfait, idx)

        tests_cases.append(("Nouvel envoi parfait", statut_parfait, "En attente", True))

        print(
            f"   1.1 Parfait: '{statut_parfait}' {'✅' if statut_parfait == 'En attente' else '❌'}"
        )

        # Test 1.2: Nouvel envoi avec référence minimale

        envoi_ref_min = [
            "MIN_001",
            "Matériel",
            "Description",
            "A",
            "Client Test",
            "Adresse",
            "2025-10-28",
            "En attente",
            "1.0",
            "0",
            "1.0",
            "",
            "",
            "",
            "",
            "",
            "2025-10-30",
        ]

        statut_ref_min = window._calculate_official_status(envoi_ref_min, idx)

        tests_cases.append(("Référence minimale", statut_ref_min, "En attente", True))

        print(
            f"   1.2 Référence min: '{statut_ref_min}' {'✅' if statut_ref_min == 'En attente' else '❌'}"
        )

        # === SÉRIE 2: NOUVEAUX ENVOIS AVEC PROBLÈMES ===

        print("\n📋 SÉRIE 2: NOUVEAUX ENVOIS AVEC PROBLÈMES")

        # Test 2.1: Quantité zéro (DOIT être Action requise)

        envoi_qte_zero = [
            "QTE_ZERO",
            "Matériel",
            "Description",
            "REF-001",
            "Client Test",
            "Adresse",
            "2025-10-28",
            "En attente",
            "0",
            "0",
            "0",
            "",
            "",
            "",
            "",
            "",
            "2025-10-30",
        ]

        statut_qte_zero = window._calculate_official_status(envoi_qte_zero, idx)

        tests_cases.append(("Quantité zéro", statut_qte_zero, "Action requise", False))

        print(
            f"   2.1 Qté zéro: '{statut_qte_zero}' {'✅' if statut_qte_zero == 'Action requise' else '❌'}"
        )

        # Test 2.2: Référence vide seulement (doit être En attente avec logique hybride)

        envoi_ref_vide = [
            "REF_VIDE",
            "Matériel",
            "Description",
            "",
            "Client Test",
            "Adresse",
            "2025-10-28",
            "En attente",
            "100.0",
            "0",
            "100.0",
            "",
            "",
            "",
            "",
            "",
            "2025-10-30",
        ]

        statut_ref_vide = window._calculate_official_status(envoi_ref_vide, idx)

        tests_cases.append(
            ("Référence vide seule", statut_ref_vide, "En attente", True)
        )

        print(
            f"   2.2 Réf vide: '{statut_ref_vide}' {'✅' if statut_ref_vide == 'En attente' else '❌'}"
        )

        # Test 2.3: Référence ET destinataire vides (DOIT être Action requise)

        envoi_ref_dest_vides = [
            "BOTH_EMPTY",
            "Matériel",
            "Description",
            "",
            "",
            "Adresse",
            "2025-10-28",
            "En attente",
            "100.0",
            "0",
            "100.0",
            "",
            "",
            "",
            "",
            "",
            "2025-10-30",
        ]

        statut_both_empty = window._calculate_official_status(envoi_ref_dest_vides, idx)

        tests_cases.append(
            ("Ref ET dest vides", statut_both_empty, "Action requise", False)
        )

        print(
            f"   2.3 Ref+Dest vides: '{statut_both_empty}' {'✅' if statut_both_empty == 'Action requise' else '❌'}"
        )

        # Test 2.4: Espaces seulement dans référence

        envoi_ref_espaces = [
            "REF_SPACES",
            "Matériel",
            "Description",
            "   ",
            "Client Test",
            "Adresse",
            "2025-10-28",
            "En attente",
            "100.0",
            "0",
            "100.0",
            "",
            "",
            "",
            "",
            "",
            "2025-10-30",
        ]

        statut_ref_espaces = window._calculate_official_status(envoi_ref_espaces, idx)

        tests_cases.append(
            ("Référence espaces", statut_ref_espaces, "En attente", True)
        )

        print(
            f"   2.4 Réf espaces: '{statut_ref_espaces}' {'✅' if statut_ref_espaces == 'En attente' else '❌'}"
        )

        # === SÉRIE 3: ENVOIS AVEC RÉCEPTION ===

        print("\n📋 SÉRIE 3: ENVOIS AVEC RÉCEPTION (LOGIQUE STRICTE)")

        # Test 3.1: Réception avec référence manquante (DOIT être Action requise)

        envoi_recep_no_ref = [
            "RECEP_NO_REF",
            "Matériel",
            "Description",
            "",
            "Client Test",
            "Adresse",
            "2025-10-28",
            "En attente",
            "100.0",
            "100.0",
            "0.0",
            "",
            "",
            "2025-10-29",
            "",
            "",
            "2025-10-30",  # AVEC réception
        ]

        statut_recep_no_ref = window._calculate_official_status(envoi_recep_no_ref, idx)

        tests_cases.append(
            ("Réception sans réf", statut_recep_no_ref, "Action requise", False)
        )

        print(
            f"   3.1 Réception sans réf: '{statut_recep_no_ref}' {'✅' if statut_recep_no_ref == 'Action requise' else '❌'}"
        )

        # Test 3.2: Réception complète et conforme (DOIT être Conforme)

        envoi_conforme = [
            "CONFORME",
            "Matériel",
            "Description",
            "REF-CONF",
            "Client Conforme",
            "Adresse",
            "2025-10-28",
            "En attente",
            "100.0",
            "100.0",
            "0.0",
            "",
            "",
            "2025-10-29",
            "conforme",
            "",
            "2025-10-30",  # AVEC réception conforme
        ]

        statut_conforme = window._calculate_official_status(envoi_conforme, idx)

        tests_cases.append(("Réception conforme", statut_conforme, "Conforme", True))

        print(
            f"   3.2 Conforme: '{statut_conforme}' {'✅' if statut_conforme == 'Conforme' else '❌'}"
        )

        # === ANALYSE FINALE ===

        print(f"\n{'='*70}")

        print("📊 ANALYSE FINALE DES RÉSULTATS:")

        succes = 0

        echecs = 0

        nouveaux_envois_ok = 0

        for desc, actual, expected, is_new_envoi in tests_cases:

            ok = actual == expected

            if ok:

                succes += 1

                if is_new_envoi:

                    nouveaux_envois_ok += 1

            else:

                echecs += 1

            status_icon = "✅" if ok else "❌"

            priority = "🔥" if not ok and is_new_envoi else ""

            print(
                f"   {status_icon} {priority} {desc}: '{actual}' (attendu: '{expected}')"
            )

        total = len(tests_cases)

        nouveaux_total = sum(1 for _, _, _, is_new in tests_cases if is_new)

        print(f"\n🎯 SCORE GLOBAL: {succes}/{total} tests réussis")

        print(f"🆕 NOUVEAUX ENVOIS: {nouveaux_envois_ok}/{nouveaux_total} OK")

        if echecs == 0:

            print("\n🎉 PARFAIT! Logique de statut entièrement correcte")

            print("✅ Prêt pour déploiement en production")

        else:

            print(f"\n⚠️ {echecs} problèmes détectés - corrections requises")

            if nouveaux_envois_ok < nouveaux_total:

                print("🔥 CRITIQUE: Problèmes sur nouveaux envois à résoudre!")

        app.quit()

        return echecs == 0

    except Exception as e:

        print(f"❌ Erreur lors du diagnostic: {e}")

        import traceback

        traceback.print_exc()

        app.quit()

        return False


if __name__ == "__main__":

    success = diagnostic_complet_agent()

    print(f"\n{'='*70}")

    if success:

        print("🏆 MISSION TERMINÉE - CODE PARFAIT")

        print("🤖 Agent de Codage Principal: Objectifs atteints")

    else:

        print("⚙️ CORRECTIONS EN COURS - Agent continue la mission")

        print("🎯 Prochaine étape: Ajustements finaux")
