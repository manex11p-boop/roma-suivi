#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Migration manuelle définitive - Ajout colonne commentaire_recp
à toutes les bases de données SQLite du projet
"""
import sqlite3
import os


def migrate_database(db_path):
    """Migre une base de données spécifique"""
    print(f"\n=== MIGRATION {db_path} ===")

    if not os.path.exists(db_path):
        print(f"❌ Fichier {db_path} n'existe pas")
        return False

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Vérifier les tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        print(f"📋 Tables trouvées: {tables}")

        if "envois" not in tables:
            print("⚠️  Table 'envois' non trouvée - migration ignorée")
            conn.close()
            return True

        # Vérifier les colonnes de la table envois
        cursor.execute("PRAGMA table_info(envois)")
        columns = cursor.fetchall()
        col_names = [row[1] for row in columns]
        print(f"📊 Colonnes actuelles: {len(col_names)}")

        has_commentaire_recp = "commentaire_recp" in col_names
        print(
            f"🔍 Colonne commentaire_recp: {'✅ PRESENTE' if has_commentaire_recp else '❌ MANQUANTE'}"
        )

        if not has_commentaire_recp:
            # Ajouter la colonne
            cursor.execute("ALTER TABLE envois ADD COLUMN commentaire_recp TEXT NULL")
            conn.commit()
            print("✅ Colonne commentaire_recp ajoutée avec succès !")

            # Vérification finale
            cursor.execute("PRAGMA table_info(envois)")
            new_columns = [row[1] for row in cursor.fetchall()]
            if "commentaire_recp" in new_columns:
                print("✅ Vérification: colonne présente après migration")
            else:
                print("❌ Erreur: colonne toujours absente après migration")

        else:
            print("ℹ️  Migration ignorée - colonne déjà présente")

        conn.close()
        return True

    except Exception as e:
        print(f"❌ ERREUR lors de la migration de {db_path}: {e}")
        return False


def main():
    """Migration de toutes les bases de données"""
    print("🛠️  MIGRATION MANUELLE DÉFINITIVE")
    print("=" * 50)

    # Liste des bases de données à migrer
    databases = ["datastore.sqlite", "data.db", "roma.db", "suivi.db"]

    results = {}

    for db_path in databases:
        success = migrate_database(db_path)
        results[db_path] = success

    # Rapport final
    print("\n" + "=" * 50)
    print("📊 RAPPORT FINAL DE MIGRATION")
    print("=" * 50)

    for db_path, success in results.items():
        status = "✅ SUCCÈS" if success else "❌ ÉCHEC"
        print(f"  {db_path:<20} : {status}")

    all_success = all(results.values())
    if all_success:
        print("\n🎉 TOUTES LES MIGRATIONS ONT RÉUSSI !")
        print(
            "🚀 L'application SUIVI peut maintenant sauvegarder les résolutions administratives"
        )
    else:
        print("\n⚠️  Certaines migrations ont échoué - vérifiez les détails ci-dessus")


if __name__ == "__main__":
    main()
