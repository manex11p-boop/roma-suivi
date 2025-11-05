#!/usr/bin/env python3

# -*- coding: utf-8 -*-


"""

Script pour vérifier les statuts actuels des envois

"""


import sys

import os


sys.path.append(os.path.dirname(__file__))


from main_app import MainWindow

from PyQt5.QtWidgets import QApplication

import time


def main():

    print("🔍 VÉRIFICATION DES STATUTS ACTUELS")

    print("=" * 50)

    # Créer l'application

    app = QApplication(sys.argv)

    try:

        # Créer la fenêtre et charger les données

        window = MainWindow()

        window.charger_donnees()

        # Attendre un peu pour que les données soient chargées

        time.sleep(1)

        # Analyser les données

        table = window.table

        total_rows = table.rowCount()

        print(f"📊 Total envois: {total_rows}")

        # Compter par statut

        statuts = {}

        action_requise_envois = []

        for i in range(total_rows):

            row_data = []

            for j in range(table.columnCount()):

                item = table.item(i, j)

                text = item.text() if item else ""

                row_data.append(text)

            statut = row_data[7] if len(row_data) > 7 else "Inconnu"

            statuts[statut] = statuts.get(statut, 0) + 1

            if statut == "Action requise":

                action_requise_envois.append(
                    {
                        "id": row_data[0],
                        "qte_recue": row_data[9] if len(row_data) > 9 else "",
                        "date_recep": row_data[13] if len(row_data) > 13 else "",
                        "etat_recep": row_data[14] if len(row_data) > 14 else "",
                    }
                )

        print("\n📈 RÉPARTITION DES STATUTS:")

        for statut, count in sorted(statuts.items()):

            print(f"   {statut}: {count}")

        print(f"\n🚨 ENVOIS 'Action requise' ({len(action_requise_envois)}):")

        for envoi in action_requise_envois[:10]:  # Afficher les 10 premiers

            print(f"   ID: {envoi['id']}")

            print(f"      Qté reçue: '{envoi['qte_recue']}'")

            print(f"      Date réception: '{envoi['date_recep']}'")

            print(f"      État réception: '{envoi['etat_recep']}'")

            print()

        if len(action_requise_envois) > 10:

            print(f"   ... et {len(action_requise_envois) - 10} autres")

        app.quit()

    except Exception as e:

        print(f"❌ Erreur: {e}")

        import traceback

        traceback.print_exc()

    return statuts, action_requise_envois


if __name__ == "__main__":

    main()
