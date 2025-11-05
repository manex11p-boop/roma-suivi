#!/usr/bin/env python3

# -*- coding: utf-8 -*-


"""

Analyse critique de l'interface utilisateur - Tous les envois sont "Action requise"

"""


import sys

import os

import logging


sys.path.append(os.path.dirname(__file__))


def analyser_interface_reelle():
    """Analyser l'état réel de l'interface utilisateur"""

    print("🚨 ANALYSE CRITIQUE - TOUS LES ENVOIS 'ACTION REQUISE'")

    print("=" * 70)

    # Désactiver les logs pour un output propre

    logging.getLogger().setLevel(logging.ERROR)

    from main_app import MainWindow, FirebaseManager

    from PyQt5.QtWidgets import QApplication

    import time

    app = QApplication(sys.argv)

    try:

        # Créer l'application

        fb = FirebaseManager()

        window = MainWindow(fb, level=1, username="agent_debug")

        # Charger les données comme dans l'interface

        print("📥 Chargement des données de l'application...")

        window.charger_tous_envois()

        time.sleep(1)  # Attendre le chargement

        # Analyser le contenu de la table

        table = window.table

        total_rows = table.rowCount()

        print(f"📊 Total envois dans l'interface: {total_rows}")

        # Analyser les premiers envois pour comprendre le problème

        print("\n🔍 ANALYSE DES PREMIERS ENVOIS:")

        print("-" * 70)

        for i in range(min(5, total_rows)):  # Analyser les 5 premiers

            print(f"\n📋 ENVOI {i+1}:")

            # Récupérer toutes les données de la ligne

            row_data = []

            for j in range(table.columnCount()):

                item = table.item(i, j)

                text = item.text() if item else ""

                row_data.append(text)

            # Afficher les champs critiques

            id_envoi = row_data[0] if len(row_data) > 0 else ""

            reference = row_data[3] if len(row_data) > 3 else ""

            destinataire = row_data[4] if len(row_data) > 4 else ""

            statut = row_data[7] if len(row_data) > 7 else ""

            qte_prevue = row_data[8] if len(row_data) > 8 else ""

            qte_recue = row_data[9] if len(row_data) > 9 else ""

            date_recep = row_data[13] if len(row_data) > 13 else ""

            print(f"   ID: '{id_envoi}'")

            print(
                f"   Référence: '{reference}' (len={len(reference)}, stripped='{reference.strip()}')"
            )

            print(
                f"   Destinataire: '{destinataire}' (len={len(destinataire)}, stripped='{destinataire.strip()}')"
            )

            print(f"   Quantité prévue: '{qte_prevue}'")

            print(f"   Quantité reçue: '{qte_recue}'")

            print(f"   Date réception: '{date_recep}'")

            print(f"   💥 STATUT: '{statut}'")

            # Analyser pourquoi il est en "Action requise"

            ref_ok = bool(reference.strip())

            dest_ok = bool(destinataire.strip())

            try:

                qte_prev_val = float(qte_prevue) if qte_prevue else 0

                qte_ok = qte_prev_val > 0

            except:

                qte_prev_val = 0

                qte_ok = False

            print("   🔍 Analyse:")

            print(f"      Référence OK: {ref_ok}")

            print(f"      Destinataire OK: {dest_ok}")

            print(f"      Quantité OK: {qte_ok} (valeur: {qte_prev_val})")

            if not (ref_ok and dest_ok and qte_ok):

                print("      ❌ PROBLÈME IDENTIFIÉ: Champs critiques manquants")

            else:

                print("      ✅ CHAMPS CRITIQUES OK - Problème ailleurs")

                # Tester le calcul de statut directement

                idx = window._idx

                calculated_status = window._calculate_official_status(row_data, idx)

                print(f"      🧮 Statut recalculé: '{calculated_status}'")

        # Statistiques globales

        print("\n📈 STATISTIQUES GLOBALES:")

        print("-" * 70)

        statuts_count = {}

        problemes_refs = 0

        problemes_dest = 0

        problemes_qte = 0

        for i in range(total_rows):

            row_data = []

            for j in range(table.columnCount()):

                item = table.item(i, j)

                text = item.text() if item else ""

                row_data.append(text)

            statut = row_data[7] if len(row_data) > 7 else ""

            statuts_count[statut] = statuts_count.get(statut, 0) + 1

            # Compter les problèmes

            reference = row_data[3] if len(row_data) > 3 else ""

            destinataire = row_data[4] if len(row_data) > 4 else ""

            qte_prevue = row_data[8] if len(row_data) > 8 else ""

            if not reference.strip():

                problemes_refs += 1

            if not destinataire.strip():

                problemes_dest += 1

            try:

                if not qte_prevue or float(qte_prevue) <= 0:

                    problemes_qte += 1

            except:

                problemes_qte += 1

        print("Répartition des statuts:")

        for statut, count in statuts_count.items():

            print(f"   {statut}: {count}")

        print("\nProblèmes identifiés:")

        print(f"   Références vides/espaces: {problemes_refs}")

        print(f"   Destinataires vides/espaces: {problemes_dest}")

        print(f"   Quantités invalides: {problemes_qte}")

        app.quit()

        return statuts_count

    except Exception as e:

        print(f"❌ Erreur lors de l'analyse: {e}")

        import traceback

        traceback.print_exc()

        app.quit()

        return {}


if __name__ == "__main__":

    result = analyser_interface_reelle()

    print(f"\n{'='*70}")

    print("🎯 DIAGNOSTIC:")

    if result.get("Action requise", 0) == sum(result.values()):

        print("🚨 PROBLÈME CONFIRMÉ: TOUS les envois sont 'Action requise'")

        print("💡 SOLUTION: Correction trop stricte - ajustement requis")

    else:

        print("✅ Problème partiellement résolu - analyse des cas restants")
