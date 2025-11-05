#!/usr/bin/env python3

"""

Migration complète vers le schéma canonique d'envois

"""


import sqlite3

import os


def get_db_path():

    for path in ["data/roma.db", "db/roma.db", "roma.db"]:

        if os.path.exists(path):

            return path

    return "data/roma.db"


def create_canonical_schema(cursor):
    """Crée le schéma canonique pour les envois"""

    schema_sql = """

    CREATE TABLE IF NOT EXISTS envois_canonical (

        id TEXT PRIMARY KEY,

        ref TEXT,

        client TEXT,

        statut TEXT,

        updated_at REAL,

        type TEXT,

        reference TEXT,

        description TEXT,

        expediteur TEXT,

        destinataire TEXT,

        adresse TEXT,

        date_envoi TEXT,

        qte_prevue REAL,

        qte_recue REAL,

        ecart REAL,

        receptionnaire TEXT,

        date_reception TEXT,

        commentaire_reception TEXT,

        etat_reception TEXT,

        date_prevue TEXT,

        poids_kg REAL,

        transporteur TEXT,

        mode_transport TEXT,

        cout_transport REAL,

        created_at TEXT,

        synced INTEGER DEFAULT 0,

        deleted_at REAL,

        device_id TEXT,

        qte_receptionnee INTEGER

    )

    """

    cursor.execute("DROP TABLE IF EXISTS envois_canonical")

    cursor.execute(schema_sql)

    print("[OK] Table canonique créée")


def migrate_existing_data(cursor):
    """Migre les données existantes vers le schéma canonique"""

    # Obtenir la structure actuelle

    cursor.execute("PRAGMA table_info(envois)")

    existing_columns = {col[1]: col for col in cursor.fetchall()}

    print(f"[INFO] {len(existing_columns)} colonnes existantes détectées")

    # Mapping intelligent des colonnes

    column_mapping = {
        "id": ["id"],
        "ref": ["ref", "tracking_number", "numero_suivi"],
        "client": ["client", "destination", "destinataire"],
        "statut": ["statut", "status"],
        "type": ["type", "shipment_type", "type_envoi"],
        "description": ["description", "comments", "commentaires"],
        "expediteur": ["expediteur", "origin", "origine"],
        "destinataire": ["destinataire", "destination"],
        "date_envoi": ["date_envoi", "shipping_date", "date_expedition"],
        "qte_prevue": ["qte_prevue", "quantite_prevue", "planned_quantity"],
        "qte_recue": [
            "qte_recue",
            "quantite_recue",
            "quantite_reelle",
            "actual_quantity",
        ],
        "date_reception": ["date_reception", "delivery_date", "date_livraison"],
        "transporteur": ["transporteur", "transporter"],
        "created_at": ["created_at"],
        "updated_at": ["updated_at", "last_synced_at"],
        "synced": ["synced", "is_deleted"],
        "qte_receptionnee": ["qte_receptionnee", "quantite_receptionnee"],
    }

    # Ordre des colonnes dans la table canonique

    canonical_columns = [
        "id",
        "ref",
        "client",
        "statut",
        "updated_at",
        "type",
        "reference",
        "description",
        "expediteur",
        "destinataire",
        "adresse",
        "date_envoi",
        "qte_prevue",
        "qte_recue",
        "ecart",
        "receptionnaire",
        "date_reception",
        "commentaire_reception",
        "etat_reception",
        "date_prevue",
        "poids_kg",
        "transporteur",
        "mode_transport",
        "cout_transport",
        "created_at",
        "synced",
        "deleted_at",
        "device_id",
        "qte_receptionnee",
    ]

    # Construire la requête SELECT avec COALESCE pour les colonnes multiples

    select_parts = []

    for canonical_name in canonical_columns:

        possible_names = column_mapping.get(canonical_name, [])

        available_cols = [name for name in possible_names if name in existing_columns]

        if available_cols:

            if len(available_cols) == 1:

                select_parts.append(f"{available_cols[0]}")

            else:

                coalesce_expr = "COALESCE(" + ", ".join(available_cols) + ")"

                select_parts.append(f"{coalesce_expr}")

        else:

            select_parts.append("NULL")

    # Construire la requête complète

    select_query = "SELECT " + ", ".join(select_parts) + " FROM envois"

    # Gérer le cas spécial de l'ID

    if "id" not in existing_columns:

        select_parts[0] = "'env_' || rowid"

        select_query = "SELECT " + ", ".join(select_parts) + " FROM envois"

    print(f"[INFO] Requête de migration: {select_query[:100]}...")

    try:

        full_query = f"INSERT INTO envois_canonical ({', '.join(canonical_columns)}) {select_query}"

        print(f"[DEBUG] Requête complète: {full_query[:200]}...")

        cursor.execute(full_query)

        rows_migrated = cursor.rowcount

        print(f"[OK] {rows_migrated} lignes migrées")

        return True

    except Exception as e:

        print(f"[ERROR] Erreur migration: {e}")

        print(f"[DEBUG] Colonnes canoniques: {len(canonical_columns)}")

        print(f"[DEBUG] Parties SELECT: {len(select_parts)}")

        return False


def replace_table(cursor):
    """Remplace la table existante par la version canonique"""

    try:

        cursor.execute("DROP TABLE envois")

        cursor.execute("ALTER TABLE envois_canonical RENAME TO envois")

        print("[OK] Table remplacée par la version canonique")

        return True

    except Exception as e:

        print(f"[ERROR] Erreur remplacement: {e}")

        return False


def verify_final_schema(cursor):
    """Vérifie le schéma final"""

    cursor.execute("PRAGMA table_info(envois)")

    columns = cursor.fetchall()

    print(f"\n=== SCHÉMA FINAL ({len(columns)} colonnes) ===")

    for col in columns:

        print(f"{col[0]:2d}: {col[1]:20s} {col[2]}")

    cursor.execute("SELECT COUNT(*) FROM envois")

    count = cursor.fetchone()[0]

    print(f"\n[OK] {count} enregistrements dans la table finale")


def main():

    db_path = get_db_path()

    print(f"[INFO] Base de données: {db_path}")

    try:

        conn = sqlite3.connect(db_path)

        cursor = conn.cursor()

        # 1. Créer le schéma canonique

        create_canonical_schema(cursor)

        # 2. Migrer les données

        if migrate_existing_data(cursor):

            # 3. Remplacer la table

            if replace_table(cursor):

                # 4. Vérifier

                verify_final_schema(cursor)

                conn.commit()

                print("\n[SUCCESS] Migration terminée avec succès!")

            else:

                print("[ERROR] Échec du remplacement")

        else:

            print("[ERROR] Échec de la migration")

        conn.close()

    except Exception as e:

        print(f"[ERROR] Erreur générale: {e}")


if __name__ == "__main__":

    main()
