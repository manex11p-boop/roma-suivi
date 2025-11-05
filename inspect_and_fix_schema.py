#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Agent Code Mentor - Vérification et Correction Directe du Schéma de Base de Données
Inspection complète et ajout de la colonne commentaire_recp si manquante
"""
import sqlite3
import os


def inspect_and_fix_database(db_path):
    """Inspecte et corrige une base de données spécifique"""
    print(f"\n{'='*60}")
    print(f"🔍 INSPECTION CRITIQUE: {db_path}")
    print(f"{'='*60}")

    if not os.path.exists(db_path):
        print(f"❌ ERREUR: Fichier {db_path} n'existe pas")
        return False

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # 1. Vérifier l'existence de la table envois
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='envois'"
        )
        table_exists = cursor.fetchone() is not None

        if not table_exists:
            print("⚠️  Table 'envois' n'existe pas dans cette base")
            conn.close()
            return True

        print("✅ Table 'envois' trouvée")

        # 2. INSPECTION COMPLÈTE DU SCHÉMA
        print("\n📋 INSPECTION COMPLÈTE DU SCHÉMA:")
        cursor.execute("PRAGMA table_info(envois)")
        columns = cursor.fetchall()

        print(f"Nombre total de colonnes: {len(columns)}")
        print("\nCOLONNES DÉTAILLÉES:")
        print("-" * 80)
        print(f"{'#':>3} {'Nom':25} {'Type':15} {'NotNull':8} {'Default':15} {'PK':3}")
        print("-" * 80)

        commentaire_recp_found = False
        for i, col in enumerate(columns):
            cid, name, col_type, notnull, default, pk = col
            if name == "commentaire_recp":
                commentaire_recp_found = True
            default_str = str(default) if default is not None else "NULL"
            print(
                f"{i+1:3d} {name:25} {col_type:15} {notnull:8} {default_str:15} {pk:3}"
            )

        print("-" * 80)
        status = "✅ PRÉSENTE" if commentaire_recp_found else "❌ ABSENTE"
        print(f"\n🎯 COLONNE 'commentaire_recp': {status}")

        # 3. CORRECTION SI NÉCESSAIRE
        if not commentaire_recp_found:
            print("\n🛠️  CORRECTION EN COURS...")
            print("Exécution: ALTER TABLE envois ADD COLUMN commentaire_recp TEXT NULL")

            cursor.execute("ALTER TABLE envois ADD COLUMN commentaire_recp TEXT NULL")
            conn.commit()

            print("✅ Commande ALTER TABLE exécutée")
            print("✅ COMMIT effectué")

            # Vérification post-correction
            cursor.execute("PRAGMA table_info(envois)")
            new_columns = cursor.fetchall()
            new_commentaire_recp_found = any(
                col[1] == "commentaire_recp" for col in new_columns
            )

            if new_commentaire_recp_found:
                print("✅ VÉRIFICATION POST-CORRECTION: Colonne ajoutée avec succès")
                print(f"   Nouveau nombre de colonnes: {len(new_columns)}")
            else:
                print("❌ ERREUR: Colonne toujours absente après correction")
                conn.close()
                return False
        else:
            print("ℹ️  Aucune correction nécessaire")

        conn.close()
        return True

    except Exception as e:
        print(f"❌ ERREUR CRITIQUE lors de l'inspection de {db_path}: {e}")
        return False


def main():
    """Fonction principale - vérification et correction de toutes les bases"""
    print("🛠️  AGENT CODE MENTOR - VÉRIFICATION ET CORRECTION DIRECTE")
    print("🎯 Objectif: Garantir la présence de la colonne 'commentaire_recp'")

    # Bases de données à vérifier et corriger
    databases = ["datastore.sqlite", "roma.db", "data.db", "suivi.db"]

    results = {}

    for db_path in databases:
        success = inspect_and_fix_database(db_path)
        results[db_path] = success

    # RAPPORT FINAL
    print(f"\n{'='*60}")
    print("📊 RAPPORT FINAL DE VÉRIFICATION ET CORRECTION")
    print(f"{'='*60}")

    all_success = True
    for db_path, success in results.items():
        status = "✅ SUCCÈS" if success else "❌ ÉCHEC"
        print(f"  {db_path:<20} : {status}")
        if not success:
            all_success = False

    if all_success:
        print("\n🎉 TOUTES LES VÉRIFICATIONS ET CORRECTIONS ONT RÉUSSI !")
        print("🚀 Le schéma de base de données est maintenant correct")
        print(
            "💡 L'application peut maintenant sauvegarder les résolutions administratives"
        )
    else:
        print("\n⚠️  Certaines opérations ont échoué")
        print("🔧 Vérifiez les détails ci-dessus pour diagnostiquer les problèmes")

    return all_success


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
