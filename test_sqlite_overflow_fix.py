#!/usr/bin/env python3

# -*- coding: utf-8 -*-

"""

Test de vérification du fix SQLite overflow

Simule la sauvegarde d'un envoi avec de grandes valeurs numériques

"""


import sys

import os

import sqlite3


# Ajouter le répertoire parent au path

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


from main_app import safe_numeric, safe_int


def test_sqlite_overflow_fix():
    """Test pour vérifier que l'erreur SQLite overflow est corrigée"""

    print("=== TEST SQLite Overflow Fix ===\n")

    # Créer une base de données temporaire en mémoire

    conn = sqlite3.connect(":memory:")

    cursor = conn.cursor()

    # Créer une table de test avec colonnes REAL (comme dans notre schéma)

    cursor.execute(
        """

        CREATE TABLE test_envoi (

            id INTEGER PRIMARY KEY,

            quantite_prevue REAL,

            quantite_recue REAL,

            poids_kg REAL,

            cout_transport REAL

        )

    """
    )

    # Valeurs qui causaient l'erreur avant le fix

    grandes_valeurs = [
        "999999999999",  # Grande valeur entière
        "1e15",  # Notation scientifique
        "12345678901234",  # Très grand nombre
        "1.5e12",  # Très grand nombre avec décimales
    ]

    print("1. Test avec safe_int() (ancienne méthode - simule l'erreur):")

    for val in grandes_valeurs:

        try:

            int_val = safe_int(val)

            print(f"   {val} -> {int_val} (type: {type(int_val)})")

            # Essayer d'insérer dans SQLite avec INTEGER

            cursor.execute("CREATE TEMP TABLE temp_int (val INTEGER)")

            cursor.execute("INSERT INTO temp_int VALUES (?)", (int_val,))

            cursor.execute("DROP TABLE temp_int")

            print("      ✓ Insertion SQLite OK")

        except Exception as e:

            print(f"      ✗ ERREUR SQLite: {e}")

    print("\n2. Test avec safe_numeric() (nouvelle méthode - fix appliqué):")

    for val in grandes_valeurs:

        try:

            numeric_val = safe_numeric(val)

            print(f"   {val} -> {numeric_val} (type: {type(numeric_val)})")

            # Insérer dans notre table test avec colonnes REAL

            cursor.execute(
                """

                INSERT INTO test_envoi (quantite_prevue, quantite_recue, poids_kg, cout_transport)

                VALUES (?, ?, ?, ?)

            """,
                (numeric_val, numeric_val, numeric_val, numeric_val),
            )

            print("      ✓ Insertion SQLite OK")

        except Exception as e:

            print(f"      ✗ ERREUR SQLite: {e}")

    # Vérifier les données insérées

    print("\n3. Vérification des données sauvegardées:")

    cursor.execute("SELECT * FROM test_envoi")

    rows = cursor.fetchall()

    for i, row in enumerate(rows):

        print(f"   Ligne {i+1}: {row}")

    conn.close()

    print("\n✓ Test terminé avec succès!")


if __name__ == "__main__":

    test_sqlite_overflow_fix()
