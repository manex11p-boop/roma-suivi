#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🛠️ AGENT CODE MENTOR - MIGRATION SQL DIRECTE CRITIQUE
Résolution définitive de l'erreur "no such column commentaire_recp"
"""
import sqlite3
import os


def execute_critical_migration(db_path):
    """Exécute la migration SQL critique directe sur une base de données"""
    print(f"\n{'='*70}")
    print(f"🛠️  MIGRATION SQL DIRECTE CRITIQUE: {db_path}")
    print(f"{'='*70}")

    if not os.path.exists(db_path):
        print(f"❌ ERREUR: Fichier {db_path} n'existe pas")
        return False

    try:
        # Connexion directe à la base
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        print(f"✅ Connexion établie à {db_path}")

        # Vérifier l'existence de la table envois
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='envois'"
        )
        table_exists = cursor.fetchone() is not None

        if not table_exists:
            print("⚠️  Table 'envois' n'existe pas - création de la table complète")
            # Créer la table avec la colonne commentaire_recp
            cursor.execute(
                """
                CREATE TABLE envois (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    reference TEXT,
                    type TEXT,
                    description TEXT,
                    expediteur TEXT,
                    destinataire TEXT,
                    adresse TEXT,
                    date_envoi TEXT,
                    statut TEXT,
                    qte_prevue INTEGER,
                    poids_kg REAL,
                    transporteur TEXT,
                    mode TEXT,
                    cout_transport REAL,
                    date_reception TEXT,
                    etat_reception TEXT,
                    qte_recue INTEGER,
                    ecart INTEGER,
                    commentaire_recp TEXT
                )
            """
            )
            conn.commit()
            print("✅ Table 'envois' créée avec colonne 'commentaire_recp'")
            conn.close()
            return True

        print("✅ Table 'envois' existe")

        # **MIGRATION SQL DIRECTE CRITIQUE**
        print("\n🔧 EXÉCUTION DE LA REQUÊTE SQL CRITIQUE:")
        print("    ALTER TABLE envois ADD COLUMN commentaire_recp TEXT NULL;")

        try:
            cursor.execute("ALTER TABLE envois ADD COLUMN commentaire_recp TEXT NULL")
            conn.commit()
            print("✅ SUCCÈS: Colonne 'commentaire_recp' ajoutée")

        except sqlite3.OperationalError as e:
            error_msg = str(e).lower()
            if "duplicate column name" in error_msg:
                print("ℹ️  IGNORE: Colonne 'commentaire_recp' existe déjà")
            else:
                print(f"⚠️  ERREUR SQL: {e}")
                # Essayer avec une approche alternative
                print("\n🔧 TENTATIVE ALTERNATIVE: Vérification manuelle...")
                cursor.execute("PRAGMA table_info(envois)")
                cols = [row[1] for row in cursor.fetchall()]
                if "commentaire_recp" in cols:
                    print("✅ VÉRIFIÉ: Colonne 'commentaire_recp' est présente")
                else:
                    print("❌ CRITIQUE: Colonne 'commentaire_recp' toujours absente")
                    conn.close()
                    return False

        # **VÉRIFICATION POST-MIGRATION OBLIGATOIRE**
        print("\n🔍 VÉRIFICATION POST-MIGRATION:")
        cursor.execute("PRAGMA table_info(envois)")
        columns = cursor.fetchall()

        col_names = [col[1] for col in columns]
        has_commentaire_recp = "commentaire_recp" in col_names

        print(f"📊 Colonnes totales: {len(columns)}")
        print(
            f"🎯 Colonne 'commentaire_recp': {'✅ PRÉSENTE' if has_commentaire_recp else '❌ ABSENTE'}"
        )

        if not has_commentaire_recp:
            print("❌ ÉCHEC CRITIQUE: La colonne n'a pas été ajoutée")
            conn.close()
            return False

        # Afficher les 5 dernières colonnes pour debug
        print("\n📋 Dernières colonnes du schéma:")
        for i, col in enumerate(columns[-5:], len(columns) - 4):
            print(f"  {i:2d}. {col[1]:20s} {col[2]}")

        conn.close()
        print("✅ MIGRATION SQL DIRECTE RÉUSSIE")
        return True

    except Exception as e:
        print(f"❌ ERREUR CRITIQUE: {e}")
        return False


def main():
    """Migration SQL directe de toutes les bases de données"""
    print("🛠️  AGENT CODE MENTOR - MIGRATION SQL DIRECTE CRITIQUE")
    print("🎯 Objectif: Résoudre définitivement 'no such column commentaire_recp'")
    print("=" * 70)

    # Toutes les bases de données potentielles
    databases = [
        "datastore.sqlite",
        "roma.db",
        "data.db",
        "suivi.db",
        "test_migration.db",  # Au cas où
    ]

    results = {}

    for db_path in databases:
        success = execute_critical_migration(db_path)
        results[db_path] = success

    # RAPPORT FINAL CRITIQUE
    print(f"\n{'='*70}")
    print("📊 RAPPORT FINAL DE MIGRATION SQL DIRECTE")
    print(f"{'='*70}")

    all_success = True
    for db_path, success in results.items():
        if os.path.exists(db_path):
            status = "✅ SUCCÈS" if success else "❌ ÉCHEC"
            print(f"  {db_path:<25} : {status}")
            if not success:
                all_success = False
        else:
            print(f"  {db_path:<25} : ⏹️  N'EXISTE PAS")

    print(f"\n{'='*70}")
    if all_success:
        print("🎉 TOUTES LES MIGRATIONS SQL DIRECTES ONT RÉUSSI !")
        print("✅ L'erreur 'no such column commentaire_recp' est résolue")
        print("🚀 L'application peut maintenant sauvegarder les résolutions")
    else:
        print("⚠️  CERTAINES MIGRATIONS ONT ÉCHOUÉ")
        print("🔧 Vérifiez les détails ci-dessus")

    return all_success


if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎯 PROCHAINE ÉTAPE: Relancer l'application et retester la résolution")
    exit(0 if success else 1)
