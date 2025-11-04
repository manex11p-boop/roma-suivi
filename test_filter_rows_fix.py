#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Test simple pour reproduire l'erreur AttributeError: '_filter_rows'
"""

import sys
import os

# Ajouter le chemin vers le module principal
sys.path.insert(0, os.path.dirname(__file__))

def test_filter_rows_error():
    """Test pour reproduire l'erreur _filter_rows"""
    try:
        # Import du module principal
        import main_app
        
        # Créer une instance test (sans UI complète)
        from PyQt5.QtWidgets import QApplication
        
        app = QApplication(sys.argv)
        
        # Simuler la création d'une MainWindow basique
        class MockFirebaseManager:
            def get_users(self):
                return []
            def create_user(self, name, pwd, level):
                return True, None
        
        fb = MockFirebaseManager()
        
        # Tenter de créer la MainWindow
        main_window = main_app.MainWindow(fb, 1, "test")
        
        # Tester si _filter_rows existe
        if hasattr(main_window, '_filter_rows'):
            print("✅ Méthode _filter_rows trouvée")
            # Test simple d'appel
            rows = [["test", "data"]]
            headers = ["col1", "col2"]
            result = main_window._filter_rows(rows, headers)
            print(f"✅ Test _filter_rows réussi: {len(result)} lignes filtrées")
        else:
            print("❌ Méthode _filter_rows manquante")
            
        # Vérifier _refresh_stats
        if hasattr(main_window, '_refresh_stats'):
            print("✅ Méthode _refresh_stats trouvée")
        else:
            print("❌ Méthode _refresh_stats manquante")
            
        # Vérifier _refresh_table
        if hasattr(main_window, '_refresh_table'):
            print("✅ Méthode _refresh_table trouvée")  
        else:
            print("❌ Méthode _refresh_table manquante")
        
        print("✅ Test terminé sans erreur")
        
    except AttributeError as e:
        print(f"❌ AttributeError détectée: {e}")
        return False
    except Exception as e:
        print(f"❌ Autre erreur: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("=== Test de détection d'erreur _filter_rows ===")
    success = test_filter_rows_error()
    if success:
        print("✅ Test réussi")
    else:
        print("❌ Test échoué")