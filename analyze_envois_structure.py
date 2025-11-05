#!/usr/bin/env python3
"""
Analyse complète de la structure de la table envois
"""
import sqlite3


def analyze_envois_table():
    print("📋 ANALYSE COMPLÈTE DE LA TABLE ENVOIS")
    print("=" * 50)

    conn = sqlite3.connect("datastore.sqlite")

    # Structure détaillée
    print("\n1. Structure de la table:")
    cursor = conn.execute("PRAGMA table_info(envois)")
    columns = cursor.fetchall()

    for row in columns:
        col_id, col_name, col_type, not_null, default_val, pk = row
        marker = "🔑" if pk else ("⚠️" if not_null else "📝")
        print(
            f"   {marker} {col_id:2}: {col_name:<20} {col_type:<10} {'NOT NULL' if not_null else ''}"
        )

    # Schema SQL de création
    print(f"\n2. Nombre total de colonnes: {len(columns)}")

    # Vérification spécifique commentaire_recp
    commentaire_cols = [col for col in columns if "commentaire" in col[1].lower()]
    print(f"\n3. Colonnes 'commentaire' trouvées: {len(commentaire_cols)}")
    for col in commentaire_cols:
        print(f"   📝 {col[1]} ({col[2]})")

    # Test de contenu
    print("\n4. Test de lecture des données existantes:")
    try:
        cursor = conn.execute("SELECT COUNT(*) FROM envois")
        count = cursor.fetchone()[0]
        print(f"   Nombre d'enregistrements: {count}")

        if count > 0:
            cursor = conn.execute("SELECT id, commentaire_recp FROM envois LIMIT 3")
            rows = cursor.fetchall()
            print("   Échantillon de données:")
            for row in rows:
                print(f"     ID: {row[0]}, commentaire_recp: '{row[1]}'")
    except Exception as e:
        print(f"   ❌ Erreur lecture: {e}")

    conn.close()


if __name__ == "__main__":
    analyze_envois_table()
