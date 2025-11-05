#!/usr/bin/env python3
"""
AGENT DE CORRECTION FORCÉE DU SCHÉMA
Ajoute toutes les colonnes manquantes pour corriger définitivement le problème
"""
import sqlite3
import os


def force_schema_fix():
    print("🔧 AGENT DE CORRECTION FORCÉE DU SCHÉMA")
    print("=" * 60)

    databases = ["datastore.sqlite", "roma.db", "data.db", "suivi.db"]

    # Colonnes à ajouter/vérifier
    required_columns = [
        ("type_envoi", "TEXT"),  # Colonne manquante détectée
        ("commentaire_recep", "TEXT"),  # Ancien nom utilisé dans le code
        ("commentaire_recp", "TEXT"),  # Nouveau nom correct
        ("quantite_prevue", "INTEGER"),  # Utilisée dans le code
        ("etat_recep", "TEXT"),  # Utilisée dans le code
        ("receptionnaire", "TEXT"),  # Utilisée dans le code
    ]

    for db_name in databases:
        if not os.path.exists(db_name):
            continue

        print(f"\n🎯 TRAITEMENT: {db_name}")

        try:
            conn = sqlite3.connect(db_name)

            # Vérifier les colonnes existantes
            cursor = conn.execute("PRAGMA table_info(envois)")
            existing_cols = {row[1]: row[2] for row in cursor.fetchall()}
            print(f"   Colonnes actuelles: {len(existing_cols)}")

            # Ajouter les colonnes manquantes
            added_count = 0
            for col_name, col_type in required_columns:
                if col_name not in existing_cols:
                    try:
                        alter_sql = (
                            f"ALTER TABLE envois ADD COLUMN {col_name} {col_type}"
                        )
                        conn.execute(alter_sql)
                        print(f"   ✅ AJOUTÉ: {col_name} {col_type}")
                        added_count += 1
                    except Exception as e:
                        print(f"   ⚠️  ERREUR {col_name}: {e}")
                else:
                    print(f"   ✓ EXISTE: {col_name} ({existing_cols[col_name]})")

            # Si type_envoi a été ajoutée, copier les données depuis 'type'
            if "type_envoi" not in existing_cols and "type" in existing_cols:
                try:
                    conn.execute(
                        "UPDATE envois SET type_envoi = type WHERE type_envoi IS NULL"
                    )
                    print("   🔄 COPIE: type → type_envoi")
                except Exception as e:
                    print(f"   ⚠️  COPIE ERREUR: {e}")

            # Si commentaire_recep a été ajoutée, copier depuis commentaire_recp
            if (
                "commentaire_recep" not in existing_cols
                and "commentaire_recp" in existing_cols
            ):
                try:
                    conn.execute(
                        "UPDATE envois SET commentaire_recep = commentaire_recp WHERE commentaire_recep IS NULL"
                    )
                    print("   🔄 COPIE: commentaire_recp → commentaire_recep")
                except Exception as e:
                    print(f"   ⚠️  COPIE ERREUR: {e}")

            conn.commit()
            conn.close()

            print(f"   ✅ {db_name}: {added_count} colonne(s) ajoutée(s)")

        except Exception as e:
            print(f"   ❌ ERREUR {db_name}: {e}")

    print("\n🎉 CORRECTION FORCÉE TERMINÉE !")


if __name__ == "__main__":
    force_schema_fix()
