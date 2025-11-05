#!/usr/bin/env python3
"""
Debug détaillé de update_envoi
"""
import sqlite3
import sys
from datetime import datetime


def debug_update_envoi():
    print("🔍 DEBUG DÉTAILLÉ UPDATE_ENVOI")
    print("=" * 50)

    # 1. Créer un envoi test proprement
    conn = sqlite3.connect("datastore.sqlite")

    # Nettoyer
    conn.execute("DELETE FROM envois WHERE id = 'DEBUG_TEST'")

    # Créer avec colonnes minimales
    conn.execute(
        """
        INSERT INTO envois (id, reference, statut, updated_at)
        VALUES ('DEBUG_TEST', 'DEBUG_REF', 'En cours', datetime('now'))
    """
    )
    conn.commit()

    # Vérifier qu'il existe
    cursor = conn.execute("SELECT id, statut FROM envois WHERE id = 'DEBUG_TEST'")
    row = cursor.fetchone()
    print(f"✅ Envoi créé: ID={row[0]}, Statut={row[1]}")
    conn.close()

    # 2. Tester update_envoi manuellement (comme le fait LocalRepository)
    print("\n🔧 TEST MANUEL DE LA MISE À JOUR:")

    try:
        conn = sqlite3.connect("datastore.sqlite")
        cursor = conn.cursor()

        # Préparer les données de mise à jour exactement comme LocalRepository
        updates = {"statut": "Conforme", "commentaire_recp": "Debug test"}

        # Ajouter timestamp comme LocalRepository
        updates["updated_at"] = datetime.now().timestamp()

        # Vérifier si la colonne synced existe
        cursor.execute("PRAGMA table_info(envois)")
        columns = [row[1] for row in cursor.fetchall()]

        if "synced" in columns:
            updates["synced"] = 0
            print("   📌 Colonne 'synced' détectée et mise à 0")
        else:
            print("   ⚠️ Colonne 'synced' non trouvée")

        # Construire la requête exactement comme LocalRepository
        set_clauses = [f"{key} = :{key}" for key in updates.keys()]
        query = f"UPDATE envois SET {', '.join(set_clauses)} WHERE id = :id"

        print(f"   📋 Requête SQL: {query}")
        print(f"   📦 Paramètres updates: {updates}")

        # Ajouter l'ID aux paramètres
        params = dict(updates)
        params["id"] = "DEBUG_TEST"

        print(f"   📦 Paramètres finaux: {params}")

        # Exécuter
        cursor.execute(query, params)

        print(f"   📊 Lignes affectées: {cursor.rowcount}")

        if cursor.rowcount > 0:
            conn.commit()
            print("   ✅ SUCCÈS - Mise à jour réussie")

            # Vérifier le résultat
            cursor.execute(
                "SELECT statut, commentaire_recp FROM envois WHERE id = 'DEBUG_TEST'"
            )
            row = cursor.fetchone()
            if row:
                print(f"   📄 Résultat: Statut={row[0]}, Commentaire={row[1]}")

        else:
            print("   ❌ ÉCHEC - Aucune ligne mise à jour")

    except Exception as e:
        print(f"   ❌ ERREUR: {e}")
        import traceback

        traceback.print_exc()
    finally:
        conn.close()

    # 3. Tester avec LocalRepository
    print("\n🏭 TEST AVEC LOCAL REPOSITORY:")

    try:
        sys.path.insert(0, ".")
        from src.data.local_repository import LocalRepository

        repo = LocalRepository()

        test_updates = {"statut": "Livré", "commentaire_recp": "Test LocalRepository"}

        result = repo.update_envoi("DEBUG_TEST", test_updates)
        print(f"   📊 Résultat LocalRepository: {result}")

    except Exception as e:
        print(f"   ❌ ERREUR LocalRepository: {e}")


if __name__ == "__main__":
    debug_update_envoi()
