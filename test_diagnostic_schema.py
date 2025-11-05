# -*- coding: utf-8 -*-

"""

Diagnostic du schéma SQLite pour identifier les vrais noms de colonnes

"""


import os

import sys


# Ajouter le répertoire principal au path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def diagnostic_schema_sqlite():
    """Diagnostiquer le schéma réel de la base SQLite"""

    print("=" * 60)

    print("🔍 DIAGNOSTIC: Schéma SQLite réel")

    print("=" * 60)

    try:

        # 1. Se connecter à la base de données

        from src.data.local_repository import LocalRepository

        repo = LocalRepository()

        conn = repo._get_connection()

        cursor = conn.cursor()

        # 2. Obtenir la structure de la table envois

        print("📋 SCHÉMA DE LA TABLE 'envois':")

        print("-" * 40)

        cursor.execute("PRAGMA table_info(envois)")

        columns_info = cursor.fetchall()

        if columns_info:

            print("🗂️  Colonnes existantes:")

            for col_info in columns_info:

                col_id, col_name, col_type, not_null, default_value, pk = col_info

                nullable = "NOT NULL" if not_null else "NULL"

                pk_info = " (PRIMARY KEY)" if pk else ""

                print(
                    f"   {col_id:2d}. {col_name:20s} | {col_type:10s} | {nullable:8s}{pk_info}"
                )

        else:

            print("❌ Table 'envois' introuvable!")

        # 3. Comparer avec les noms utilisés dans le code

        print("\n🔧 COMPARAISON AVEC LE CODE:")

        print("-" * 40)

        code_columns = [
            "id",
            "type",
            "description",
            "reference",
            "quantite_prevue",
            "quantite_receptionnee",
            "ecart",
            "expediteur",
            "destinataire",
            "adresse",
            "date_envoi",
            "statut",
            "receptionnaire",
            "date_reception",
            "etat_recep",
            "commentaire_recep",
            "date_prevue",
            "poids_kg",
            "transporteur",
            "mode",
            "cout_transport",
        ]

        existing_columns = [col[1] for col in columns_info]

        print("✅ Colonnes qui existent:")

        for col in code_columns:

            if col in existing_columns:

                print(f"   ✅ {col}")

        print("\n❌ Colonnes manquantes dans la DB:")

        for col in code_columns:

            if col not in existing_columns:

                print(f"   ❌ {col}")

        print("\n🔍 Colonnes en DB mais pas dans le code:")

        for col in existing_columns:

            if col not in code_columns:

                print(f"   🔍 {col}")

        # 4. Essayer quelques variantes possibles

        print("\n🔄 RECHERCHE DE VARIANTES:")

        print("-" * 40)

        possible_variants = {
            "quantite_prevue": [
                "qte_prevue",
                "quantite_prev",
                "qty_expected",
                "qprev",
                "quantité_prévue",
            ],
            "quantite_receptionnee": [
                "qte_recue",
                "quantite_recue",
                "qty_received",
                "qrec",
            ],
            "cout_transport": ["cout", "cost", "prix", "price", "transport_cost"],
            "poids_kg": ["poids", "weight", "weight_kg"],
        }

        for target_col, variants in possible_variants.items():

            found_variant = None

            for variant in variants:

                if variant in existing_columns:

                    found_variant = variant

                    break

            if found_variant:

                print(f"   🔄 {target_col} → {found_variant}")

            else:

                print(f"   ❌ {target_col} → aucune variante trouvée")

        conn.close()

    except Exception as e:

        print(f"❌ ERREUR: {e}")

        import traceback

        traceback.print_exc()


if __name__ == "__main__":

    diagnostic_schema_sqlite()
