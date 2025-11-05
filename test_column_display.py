#!/usr/bin/env python3

# -*- coding: utf-8 -*-

"""

Test rapide pour vérifier l'affichage correct des colonnes

"""


import sys

import os


sys.path.append(os.path.dirname(os.path.abspath(__file__)))


from repository_local import LocalRepository


def test_column_display():
    """Test que toutes les colonnes s'affichent correctement"""

    print("=== TEST AFFICHAGE COLONNES ===")

    # Initialisation du repository local direct

    repo = LocalRepository()

    # Récupération des envois directement

    envois_bruts = repo.get_all()

    print(f"✅ Nombre d'envois récupérés: {len(envois_bruts)}")

    if not envois_bruts:

        print("❌ Aucun envoi trouvé - impossible de tester")

        return

    # Test du premier envoi

    premier_envoi = envois_bruts[0]

    print(f"\n=== PREMIER ENVOI (ID: {premier_envoi.get('ID', 'N/A')}) ===")

    # Colonnes importantes à vérifier

    colonnes_test = [
        "ID",
        "Type",
        "Description",
        "Expéditeur",
        "Destinataire",
        "Qté prévue",
        "Qté reçue",
        "Écart",
        "Poids (kg)",
        "Coût transport",
        "Statut",
        "Date d'envoi",
    ]

    for col in colonnes_test:

        valeur = premier_envoi.get(col, "MANQUANT")

        if valeur == "MANQUANT":

            print(f"❌ {col}: MANQUANT")

        elif valeur == "" or valeur is None:

            print(f"⚠️  {col}: VIDE")

        elif str(valeur) == "0" or str(valeur) == "0.0":

            print(f"⚠️  {col}: {valeur} (possiblement incorrect)")

        else:

            print(f"✅ {col}: {valeur}")

    print("\n=== TOUTES LES CLÉS DISPONIBLES ===")

    for i, key in enumerate(sorted(premier_envoi.keys()), 1):

        valeur = premier_envoi[key]

        print(f"{i:2d}. {key}: {valeur}")


if __name__ == "__main__":

    test_column_display()
