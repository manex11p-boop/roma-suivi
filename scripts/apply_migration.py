# scripts/apply_migration.py


import sqlite3

import os


# --- Configuration ---

# Détermine le chemin absolu de la racine du projet

# Le script est dans 'scripts/', la racine est un niveau au-dessus.

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DB_PATH = os.path.join(ROOT_DIR, "data", "roma.db")

MIGRATION_SQL_PATH = os.path.join(ROOT_DIR, "migrations", "001_envois.sql")


# --- Schéma Cible ---

# Définition de toutes les colonnes (canoniques et alias) qui doivent exister.

# Le type est une simplification pour la commande ADD COLUMN.

TARGET_COLUMNS = {
    # Colonnes canoniques
    "id": "INTEGER PRIMARY KEY AUTOINCREMENT",
    "shipment_type": "TEXT",
    "status": "TEXT",
    "origin": "TEXT",
    "destination": "TEXT",
    "shipping_date": "TEXT",
    "delivery_date": "TEXT",
    "planned_quantity": "INTEGER",
    "actual_quantity": "INTEGER",
    "transporter": "TEXT",
    "tracking_number": "TEXT",
    "comments": "TEXT",
    "created_at": "TEXT NOT NULL DEFAULT (strftime('%Y-%m-%d %H:%M:%S', 'now', 'localtime'))",
    "updated_at": "TEXT NOT NULL DEFAULT (strftime('%Y-%m-%d %H:%M:%S', 'now', 'localtime'))",
    "is_deleted": "INTEGER DEFAULT 0",
    "last_synced_at": "TEXT",
    # Colonnes d'alias pour la rétrocompatibilité
    "type_envoi": "TEXT",
    "statut": "TEXT",
    "origine": "TEXT",
    "date_expedition": "TEXT",
    "date_livraison": "TEXT",
    "quantite_prevue": "INTEGER",
    "quantite_reelle": "INTEGER",
    "numero_suivi": "TEXT",
    "commentaires": "TEXT",
    # La colonne 'transporteur' est déjà définie dans les canoniques et partagée.
}


def apply_migration():
    """

    Applique la migration de manière idempotente.

    1. Exécute le script SQL pour créer la table et les triggers si nécessaire.

    2. Ajoute les colonnes manquantes une par une.

    3. Affiche le schéma final de la table.

    """

    print(f"--- Début de la migration de la base de données: {DB_PATH} ---")

    try:

        with sqlite3.connect(DB_PATH) as conn:

            cursor = conn.cursor()

            # --- Étape 1: Exécuter le script SQL de base ---

            print(f"1. Exécution du script de base depuis '{MIGRATION_SQL_PATH}'...")

            with open(MIGRATION_SQL_PATH, "r", encoding="utf-8") as f:

                sql_script = f.read()

                cursor.executescript(sql_script)

            print("   ... Script de base exécuté avec succès.")

            # --- Étape 2: Vérifier et ajouter les colonnes manquantes ---

            print("2. Vérification et ajout des colonnes manquantes (idempotence)...")

            # Récupérer les colonnes existantes

            cursor.execute("PRAGMA table_info(envois);")

            existing_columns = {row[1] for row in cursor.fetchall()}

            print(f"   Colonnes existantes: {sorted(list(existing_columns))}")

            # Ajouter les colonnes qui ne sont pas déjà présentes

            columns_added = 0

            for col_name, col_type in TARGET_COLUMNS.items():

                if col_name not in existing_columns:

                    try:

                        # On ne peut pas spécifier de contraintes complexes comme NOT NULL DEFAULT dans un ADD COLUMN simple

                        # On se contente du nom et du type. Les contraintes sont dans le CREATE TABLE.

                        simple_col_type = col_type.split(" ")[0]

                        alter_sql = f"ALTER TABLE envois ADD COLUMN {col_name} {simple_col_type};"

                        print(f"   -> Ajout de la colonne '{col_name}'...")

                        cursor.execute(alter_sql)

                        columns_added += 1

                    except sqlite3.OperationalError as e:

                        # Cette erreur peut se produire dans des cas complexes, mais le check initial devrait la prévenir.

                        print(f"   /!\\ Erreur lors de l'ajout de '{col_name}': {e}")

            if columns_added == 0:

                print("   ... Aucune colonne à ajouter, le schéma est à jour.")

            else:

                print(f"   ... {columns_added} colonne(s) ajoutée(s).")

            conn.commit()

            # --- Étape 3: Afficher le schéma final ---

            print("\n3. Schéma final de la table 'envois':")

            cursor.execute("PRAGMA table_info(envois);")

            final_schema = cursor.fetchall()

            print("-" * 70)

            print(
                f"{'CID':<5} {'Nom':<25} {'Type':<15} {'Not Null':<10} {'Dflt_Value':<10} {'PK':<5}"
            )

            print("-" * 70)

            for col in final_schema:

                print(
                    f"{col[0]:<5} {col[1]:<25} {col[2]:<15} {col[3]:<10} {str(col[4]):<10} {col[5]:<5}"
                )

            print("-" * 70)

    except sqlite3.Error as e:

        print(f"\n/!\\ Une erreur SQLite est survenue: {e}")

        return

    except FileNotFoundError:

        print(
            f"\n/!\\ Erreur: Le fichier de migration '{MIGRATION_SQL_PATH}' est introuvable."
        )

        return

    print("\n--- Migration terminée avec succès. ---")


if __name__ == "__main__":

    # Crée le répertoire 'data' s'il n'existe pas, pour éviter une erreur à la connexion.

    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

    apply_migration()
