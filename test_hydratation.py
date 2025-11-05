#!/usr/bin/env python3

"""

Script de diagnostic pour tester la récupération des données d'envoi

"""

import sys

import os


sys.path.insert(0, os.getcwd())


from src.data.datastore_sqlite import DataStore

from src.data.repository_local import LocalRepository

import json


# Configuration de la datastore

print("Test de diagnostic des données d'envoi")


datastore = DataStore("data.db")

repo = LocalRepository(datastore)


# Récupérer la liste des envois

envois, headers = repo.get_all_envois()

print(f"\nNombre d'envois: {len(envois)}")

print(f"Headers: {headers}")


if envois:

    # Prendre le premier envoi

    premier_envoi_liste = envois[0]

    print(f"\nPremier envoi (format liste): {premier_envoi_liste}")

    # Récupérer le même envoi via get_envoi_by_id

    if len(premier_envoi_liste) > 0:

        envoi_id = premier_envoi_liste[0]  # Premier élément = ID

        print(f"\nID de l'envoi: {envoi_id}")

        # Test de get_envoi_by_id

        envoi_data = repo.get_envoi_by_id(envoi_id)

        print("\nDonnées via get_envoi_by_id:")

        if envoi_data:

            print(json.dumps(envoi_data, indent=2, default=str))

        else:

            print("Aucune donnée retournée")
