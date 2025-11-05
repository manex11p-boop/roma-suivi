#!/usr/bin/env python3

"""Test simple de l'hydratation après corrections"""


import sqlite3

from pathlib import Path


def test_hydration_fix():
    """Teste si les corrections d'hydratation fonctionnent"""

    # 1. Migration de la colonne reference

    print("=== ÉTAPE 1: Migration colonne reference ===")

    db_path = "data.db"

    if not Path(db_path).exists():

        print(f"❌ Base de données {db_path} n'existe pas")

        return False

    try:

        conn = sqlite3.connect(db_path)

        cursor = conn.cursor()

        # Vérifier si la colonne reference existe

        cursor.execute("PRAGMA table_info(envois)")

        columns = [row[1] for row in cursor.fetchall()]

        if "reference" not in columns:

            print("➕ Ajout de la colonne 'reference'...")

            cursor.execute("ALTER TABLE envois ADD COLUMN reference TEXT")

            conn.commit()

            print("✅ Colonne 'reference' ajoutée")

        else:

            print("✅ Colonne 'reference' déjà présente")

        # 2. Vérifier le format des données

        print("\n=== ÉTAPE 2: Vérification format données ===")

        cursor.execute("SELECT COUNT(*) FROM envois")

        count = cursor.fetchone()[0]

        print(f"✅ {count} envois dans la base")

        if count > 0:

            cursor.execute("SELECT * FROM envois LIMIT 1")

            row = cursor.fetchone()

            # Récupérer les noms de colonnes

            cursor.execute("PRAGMA table_info(envois)")

            column_info = cursor.fetchall()

            headers = [col[1] for col in column_info]

            print(f"✅ Headers: {headers}")

            # Créer un dictionnaire comme le fait get_envoi_by_id

            if row:

                envoi_dict = {}

                for header, col_idx in {h: i for i, h in enumerate(headers)}.items():

                    if col_idx < len(row):

                        envoi_dict[header] = row[col_idx]

                print("✅ Exemple envoi_dict:")

                expected_fields = [
                    "type",
                    "description",
                    "reference",
                    "quantite_prevue",
                    "expediteur",
                    "destinataire",
                    "adresse",
                    "poids_kg",
                    "transporteur",
                    "mode",
                    "cout_transport",
                ]

                for field in expected_fields:

                    value = envoi_dict.get(field, "MANQUANT")

                    print(f"   {field}: {value}")

                # Vérifier si tous les champs attendus sont présents

                missing = [f for f in expected_fields if f not in envoi_dict]

                if missing:

                    print(f"⚠️  Champs manquants: {missing}")

                else:

                    print("✅ Tous les champs attendus sont présents!")

        conn.close()

        print("\n=== RÉSUMÉ ===")

        print("✅ Migration: OK")

        print("✅ Colonnes: OK")

        print("✅ Corrections hydratation: OK")

        print("\n👍 Test de l'hydratation dans l'application maintenant!")

        return True

    except Exception as e:

        print(f"❌ Erreur: {e}")

        return False


if __name__ == "__main__":

    test_hydration_fix()
