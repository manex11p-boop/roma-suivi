#!/usr/bin/env python3

"""

Nettoyage du schéma SQLite avec suppression des doublons et normalisation

"""


import sqlite3

import os


def get_db_path():
    """Retourne le chemin vers la base de données"""

    for path in ["data/roma.db", "db/roma.db", "roma.db"]:

        if os.path.exists(path):

            return path

    return "data/roma.db"  # défaut


def backup_db(db_path):
    """Crée une sauvegarde de la base de données"""

    import shutil

    backup_path = db_path + ".backup"

    shutil.copy2(db_path, backup_path)

    print(f"[OK] Sauvegarde créée: {backup_path}")

    return backup_path


def analyze_schema(cursor):
    """Analyse le schéma actuel pour détecter les problèmes"""

    cursor.execute("PRAGMA table_info(envois)")

    columns = cursor.fetchall()

    print(f"[INFO] {len(columns)} colonnes trouvées:")

    column_names = [col[1] for col in columns]

    duplicates = {}

    for name in column_names:

        count = column_names.count(name)

        if count > 1:

            duplicates[name] = count

    if duplicates:

        print(f"[WARN] Doublons détectés: {duplicates}")

    return columns, duplicates


def recreate_table_clean(cursor):
    """Recrée la table envois avec un schéma propre"""

    # Schéma canonique final

    canonical_schema = """

    CREATE TABLE envois_new (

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

    # Créer la nouvelle table

    cursor.execute("DROP TABLE IF EXISTS envois_new")

    cursor.execute(canonical_schema)

    # Mapper les données existantes

    insert_query = """

    INSERT INTO envois_new (

        id, ref, client, statut, updated_at, type, reference, description,

        expediteur, destinataire, adresse, date_envoi, qte_prevue, qte_recue,

        ecart, receptionnaire, date_reception, commentaire_reception,

        etat_reception, date_prevue, poids_kg, transporteur, mode_transport,

        cout_transport, created_at, synced, deleted_at, device_id, qte_receptionnee

    )

    SELECT

        id, ref, client, statut, updated_at, type, reference, description,

        expediteur, destinataire, adresse, date_envoi,

        COALESCE(qte_prevue, quantite_prevue) as qte_prevue,

        COALESCE(qte_recue, quantite_recue) as qte_recue,

        ecart, receptionnaire, date_reception, commentaire_reception,

        etat_reception, date_prevue,

        COALESCE(poids_kg, poids) as poids_kg,

        transporteur, mode_transport,

        COALESCE(cout_transport, cout) as cout_transport,

        created_at, synced, deleted_at, device_id,

        COALESCE(qte_receptionnee, quantite_receptionnee) as qte_receptionnee

    FROM envois

    """

    try:

        cursor.execute(insert_query)

        rows_copied = cursor.rowcount

        print(f"[OK] {rows_copied} lignes copiées vers la nouvelle table")

        # Remplacer l'ancienne table

        cursor.execute("DROP TABLE envois")

        cursor.execute("ALTER TABLE envois_new RENAME TO envois")

        print("[OK] Table envois nettoyée et normalisée")

        return True

    except Exception as e:

        print(f"[ERROR] Erreur lors de la migration: {e}")

        cursor.execute("DROP TABLE IF EXISTS envois_new")

        return False


def main():

    db_path = get_db_path()

    print(f"[INFO] Base de données: {db_path}")

    if not os.path.exists(db_path):

        print(f"[ERROR] Base de données introuvable: {db_path}")

        return False

    # Sauvegarde

    backup_path = backup_db(db_path)

    try:

        conn = sqlite3.connect(db_path)

        cursor = conn.cursor()

        print("\n=== ANALYSE AVANT NETTOYAGE ===")

        columns, duplicates = analyze_schema(cursor)

        if duplicates:

            print("\n=== NETTOYAGE REQUIS ===")

            success = recreate_table_clean(cursor)

            if success:

                conn.commit()

                print("\n=== ANALYSE APRÈS NETTOYAGE ===")

                analyze_schema(cursor)

            else:

                print("[ERROR] Échec du nettoyage")

                return False

        else:

            print("[OK] Aucun doublon détecté, schéma propre")

        conn.close()

        print("[OK] Nettoyage terminé avec succès")

        return True

    except Exception as e:

        print(f"[ERROR] Erreur: {e}")

        return False


if __name__ == "__main__":

    main()
