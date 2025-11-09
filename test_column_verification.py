#!/usr/bin/env python3
"""
Test de vérification des colonnes pour le système d'auto-réparation
"""

import sqlite3


def test_column_verification():
    """Test de vérification des colonnes"""
    print("🧪 Test de vérification des colonnes")

    try:
        conn = sqlite3.connect("roma.db")
        cursor = conn.cursor()

        # Vérifier les colonnes existantes
        cursor.execute("PRAGMA table_info(envois)")
        existing_cols = [row[1].lower() for row in cursor.fetchall()]

        required_columns = ["quantite_recue", "etat_reception", "commentaire_reception"]

        print("\n📋 Colonnes requises:")
        missing = []
        for col in required_columns:
            exists = col.lower() in existing_cols
            status = "✅" if exists else "❌"
            print(f"   {status} {col}")
            if not exists:
                missing.append(col)

        print(f"\n📊 Résultat: {len(missing)} colonnes manquantes")
        if missing:
            print(f"   Manquantes: {missing}")

        # Toutes les colonnes liées aux réceptions
        print("\n🔍 Colonnes de réception trouvées:")
        reception_cols = [
            col
            for col in existing_cols
            if any(keyword in col for keyword in ["quant", "etat", "comment", "recep", "recue"])
        ]
        for col in sorted(reception_cols):
            print(f"   - {col}")

        conn.close()

        return len(missing) == 0

    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False


if __name__ == "__main__":
    success = test_column_verification()
    print(f"\n🎯 Test {'RÉUSSI' if success else 'ÉCHOUÉ'}")
