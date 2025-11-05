#!/usr/bin/env python3
"""
Test de la nouvelle méthode de suppression sécurisée
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_delete_envoi_safe():
    """Test de la méthode delete_envoi_safe"""
    print("=== TEST DELETE_ENVOI_SAFE ===")
    
    try:
        from src.data.local_repository import LocalRepository
        
        # Créer une instance de repository
        repo = LocalRepository()
        
        # Test 1: Tentative de suppression d'un envoi inexistant
        print("Test 1: Suppression d'un ID inexistant")
        success, error = repo.delete_envoi_safe("INEXISTANT-123", soft=True)
        print(f"Résultat: success={success}, error={error}")
        
        # Test 2: ID invalide
        print("\nTest 2: ID invalide")
        success, error = repo.delete_envoi_safe("", soft=True)
        print(f"Résultat: success={success}, error={error}")
        
        # Test 3: Type invalide
        print("\nTest 3: Type invalide")
        success, error = repo.delete_envoi_safe(None, soft=True)
        print(f"Résultat: success={success}, error={error}")
        
        # Test 4: Vérifier la structure de la table pour voir les colonnes disponibles
        print("\nTest 4: Structure de la table envois")
        conn = repo._get_connection()
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(envois)")
        columns = cursor.fetchall()
        print("Colonnes disponibles:")
        for col in columns:
            print(f"  - {col[1]} ({col[2]})")
        
        # Test 5: Si il y a des envois, tenter un soft delete sur le premier
        cursor.execute("SELECT id FROM envois WHERE (deleted_at IS NULL OR deleted_at = 0) LIMIT 1")
        row = cursor.fetchone()
        if row:
            test_envoi_id = row[0]
            print(f"\nTest 5: Soft delete sur envoi existant {test_envoi_id}")
            success, error = repo.delete_envoi_safe(test_envoi_id, soft=True)
            print(f"Résultat: success={success}, error={error}")
            
            # Vérifier le résultat
            cursor.execute("SELECT deleted_at FROM envois WHERE id = ?", (test_envoi_id,))
            result = cursor.fetchone()
            if result:
                deleted_at = result[0]
                print(f"État après suppression: deleted_at={deleted_at}")
        else:
            print("\nAucun envoi disponible pour le test de suppression")
            
        conn.close()
        
        print("\n✅ Tests terminés")
        
    except Exception as e:
        print(f"❌ ERREUR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_delete_envoi_safe()