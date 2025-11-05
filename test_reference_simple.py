#!/usr/bin/env python

# -*- coding: utf-8 -*-

"""

Test simple pour vérifier le chargement des références.

"""


import sys

import os


sys.path.append(os.getcwd())


from main import FirebaseManager


def test_reference_loading():

    print("=== Test de chargement des références ===")

    # Créer FirebaseManager qui charge automatiquement les données

    fb = FirebaseManager()

    print(f"Nombre d'envois chargés: {len(fb._local_envois)}")

    # Afficher les premiers envois avec leurs références

    for i, envoi in enumerate(fb._local_envois[:5]):

        ref = envoi.get("reference", "[VIDE]")

        id_envoi = envoi.get("id", "[SANS_ID]")

        print(f"Envoi {i+1}: ID={id_envoi}, référence='{ref}'")

    # Tester get_all_envois pour voir si les références s'affichent

    print("\n=== Test get_all_envois ===")

    rows, headers = fb.get_all_envois()

    # Trouver l'index de la colonne référence

    ref_col = -1

    for i, header in enumerate(headers):

        if "référence" in header.lower():

            ref_col = i

            break

    if ref_col >= 0:

        print(f"Colonne référence trouvée à l'index {ref_col}")

        print("Premiers envois avec référence:")

        for i, row in enumerate(rows[:5]):

            if i < len(row):

                ref_val = row[ref_col] if ref_col < len(row) else "[HORS_LIMITE]"

                id_val = row[0] if len(row) > 0 else "[SANS_ID]"

                print(f"  Row {i+1}: ID={id_val}, Référence='{ref_val}'")

    else:

        print("ERREUR: Colonne référence non trouvée!")

        print(f"Headers disponibles: {headers}")


if __name__ == "__main__":

    test_reference_loading()
