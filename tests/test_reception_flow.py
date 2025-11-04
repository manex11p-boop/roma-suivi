#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Tests pytest pour le workflow de réception - mark_received/update_envoi
"""

import pytest
import sqlite3
import tempfile
import os
import sys
from decimal import Decimal

# Ajouter le chemin racine pour les imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from data_layer_wrapper import DataLayerWrapper


class TestReceptionFlow:
    """Tests du workflow de réception avec base SQLite temporaire"""
    
    @pytest.fixture
    def temp_db(self):
        """Crée une base SQLite temporaire avec table envois minimale"""
        # Créer fichier temporaire
        fd, db_path = tempfile.mkstemp(suffix='.db')
        os.close(fd)
        
        # Connexion et création de la table
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Table minimale pour les tests
        cursor.execute("""
            CREATE TABLE envois (
                id INTEGER PRIMARY KEY,
                quantite_prevue REAL,
                quantite_recue REAL,
                etat_reception TEXT,
                commentaire_reception TEXT,
                ecart REAL,
                statut TEXT,
                date_envoi TEXT DEFAULT '2025-11-04',
                destinataire TEXT DEFAULT 'Test Dest',
                description TEXT DEFAULT 'Test Item'
            )
        """)
        
        conn.commit()
        conn.close()
        
        yield db_path
        
        # Nettoyage
        if os.path.exists(db_path):
            os.unlink(db_path)
    
    @pytest.fixture
    def data_layer(self, temp_db):
        """Crée une couche de données avec la DB temporaire"""
        
        class MockSQLiteAdapter:
            def __init__(self, db_path):
                self.db_path = db_path
            
            def get_connection(self):
                return sqlite3.connect(self.db_path)
            
            def update_envoi(self, envoi_id, updates):
                """Mise à jour d'un envoi - renvoie (success, error_msg)"""
                try:
                    conn = self.get_connection()
                    cursor = conn.cursor()
                    
                    # Construire la requête UPDATE dynamiquement
                    set_clauses = []
                    values = []
                    
                    for key, value in updates.items():
                        set_clauses.append(f"{key} = ?")
                        values.append(value)
                    
                    if set_clauses:
                        query = f"UPDATE envois SET {', '.join(set_clauses)} WHERE id = ?"
                        values.append(envoi_id)
                        cursor.execute(query, values)
                        conn.commit()
                    
                    conn.close()
                    return True, None  # Success
                except Exception as e:
                    return False, str(e)  # Erreur
            
            def get_envoi(self, envoi_id):
                """Récupérer un envoi par ID"""
                conn = self.get_connection()
                cursor = conn.cursor()
                
                cursor.execute("SELECT * FROM envois WHERE id = ?", (envoi_id,))
                row = cursor.fetchone()
                
                if row:
                    # Obtenir les noms des colonnes
                    columns = [desc[0] for desc in cursor.description]
                    result = dict(zip(columns, row))
                else:
                    result = None
                
                conn.close()
                return result
            
            def insert_envoi(self, envoi_data):
                """Insérer un nouvel envoi"""
                conn = self.get_connection()
                cursor = conn.cursor()
                
                cursor.execute("""
                    INSERT INTO envois (quantite_prevue, statut, date_envoi, destinataire, description)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    envoi_data.get('quantite_prevue', 0),
                    envoi_data.get('statut', 'En attente'),
                    envoi_data.get('date_envoi', '2025-11-04'),
                    envoi_data.get('destinataire', 'Test Dest'),
                    envoi_data.get('description', 'Test Item')
                ))
                
                envoi_id = cursor.lastrowid
                conn.commit()
                conn.close()
                
                return envoi_id
        
        sqlite_adapter = MockSQLiteAdapter(temp_db)
        wrapper = DataLayerWrapper(sqlite_adapter)
        return wrapper, sqlite_adapter
    
    def test_reception_conforme_flow(self, data_layer):
        """Test du workflow réception conforme (pas d'écart)"""
        wrapper, sqlite_adapter = data_layer
        
        # 1. Insérer un envoi test
        envoi_id = sqlite_adapter.insert_envoi({
            'quantite_prevue': 50.0,
            'statut': 'En attente'
        })
        
        assert envoi_id is not None
        
        # 2. Vérifier l'envoi initial
        envoi = sqlite_adapter.get_envoi(envoi_id)
        assert envoi['quantite_prevue'] == 50.0
        assert envoi['quantite_recue'] is None
        assert envoi['statut'] == 'En attente'
        
        # 3. Marquer comme reçu - quantité conforme
        updates = {
            'quantite_recue': 50.0,
            'ecart': 0.0,
            'statut': 'Conforme',
            'etat_reception': 'OK',
            'commentaire_reception': 'Réception conforme'
        }
        
        success, error = wrapper.update_envoi(envoi_id, updates)
        assert success is True
        assert error is None
        
        # 4. Vérifier la persistence
        envoi_updated = sqlite_adapter.get_envoi(envoi_id)
        assert envoi_updated['quantite_recue'] == 50.0
        assert envoi_updated['ecart'] == 0.0
        assert envoi_updated['statut'] == 'Conforme'
        assert envoi_updated['etat_reception'] == 'OK'
        
        print(f"✅ Test conforme réussi - Envoi {envoi_id}: {envoi_updated['quantite_prevue']} → {envoi_updated['quantite_recue']}")
    
    def test_reception_ecart_flow(self, data_layer):
        """Test du workflow réception avec écart (Action requise)"""
        wrapper, sqlite_adapter = data_layer
        
        # 1. Insérer un envoi test
        envoi_id = sqlite_adapter.insert_envoi({
            'quantite_prevue': 50.0,
            'statut': 'En attente'
        })
        
        # 2. Marquer comme reçu - avec écart
        updates = {
            'quantite_recue': 44.0,
            'ecart': 6.0,
            'statut': 'Action requise',
            'etat_reception': 'ECART',
            'commentaire_reception': 'Manquant: 6 unités'
        }
        
        success, error = wrapper.update_envoi(envoi_id, updates)
        assert success is True
        assert error is None
        
        # 3. Vérifier la persistence
        envoi_updated = sqlite_adapter.get_envoi(envoi_id)
        assert envoi_updated['quantite_recue'] == 44.0
        assert envoi_updated['ecart'] == 6.0
        assert envoi_updated['statut'] == 'Action requise'
        assert envoi_updated['etat_reception'] == 'ECART'
        
        print(f"✅ Test écart réussi - Envoi {envoi_id}: écart de {envoi_updated['ecart']} détecté")
    
    def test_precision_arrondis(self, data_layer):
        """Test des arrondis à 2 décimales"""
        wrapper, sqlite_adapter = data_layer
        
        # 1. Insérer un envoi avec valeurs décimales
        envoi_id = sqlite_adapter.insert_envoi({
            'quantite_prevue': 33.33,
            'statut': 'En attente'
        })
        
        # 2. Réception avec calcul d'écart précis
        quantite_recue = 30.67
        ecart_calcule = round(33.33 - 30.67, 2)  # Devrait être 2.66
        
        updates = {
            'quantite_recue': quantite_recue,
            'ecart': ecart_calcule,
            'statut': 'Action requise',
            'etat_reception': 'ECART'
        }
        
        success, error = wrapper.update_envoi(envoi_id, updates)
        assert success is True
        assert error is None
        
        # 3. Vérifier la précision
        envoi_updated = sqlite_adapter.get_envoi(envoi_id)
        assert envoi_updated['quantite_recue'] == 30.67
        assert envoi_updated['ecart'] == 2.66
        
        print(f"✅ Test précision réussi - Écart arrondi: {envoi_updated['ecart']}")
    
    def test_update_envoi_robustness(self, data_layer):
        """Test de robustesse du update_envoi"""
        wrapper, sqlite_adapter = data_layer
        
        # 1. Insérer un envoi
        envoi_id = sqlite_adapter.insert_envoi({
            'quantite_prevue': 25.0,
            'statut': 'En attente'
        })
        
        # 2. Test de mise à jour multiple
        updates_batch1 = {
            'quantite_recue': 20.0,
            'etat_reception': 'PARTIEL'
        }
        
        success1, error1 = wrapper.update_envoi(envoi_id, updates_batch1)
        assert success1 is True
        assert error1 is None
        
        # 3. Deuxième mise à jour (correction)
        updates_batch2 = {
            'quantite_recue': 25.0,
            'ecart': 0.0,
            'statut': 'Conforme',
            'etat_reception': 'OK',
            'commentaire_reception': 'Correction - réception complète'
        }
        
        success2, error2 = wrapper.update_envoi(envoi_id, updates_batch2)
        assert success2 is True
        assert error2 is None
        
        # 4. Vérifier l'état final
        envoi_final = sqlite_adapter.get_envoi(envoi_id)
        assert envoi_final['quantite_recue'] == 25.0
        assert envoi_final['ecart'] == 0.0
        assert envoi_final['statut'] == 'Conforme'
        assert envoi_final['commentaire_reception'] == 'Correction - réception complète'
        
        print(f"✅ Test robustesse réussi - Corrections multiples appliquées")
    
    def test_edge_cases(self, data_layer):
        """Test des cas limites"""
        wrapper, sqlite_adapter = data_layer
        
        # 1. Test avec quantités nulles
        envoi_id = sqlite_adapter.insert_envoi({
            'quantite_prevue': 0.0,
            'statut': 'En attente'
        })
        
        updates = {
            'quantite_recue': 0.0,
            'ecart': 0.0,
            'statut': 'Conforme'
        }
        
        success, error = wrapper.update_envoi(envoi_id, updates)
        assert success is True
        assert error is None
        
        envoi = sqlite_adapter.get_envoi(envoi_id)
        assert envoi['quantite_recue'] == 0.0
        assert envoi['statut'] == 'Conforme'
        
        # 2. Test avec valeurs très petites
        envoi_id2 = sqlite_adapter.insert_envoi({
            'quantite_prevue': 0.01,
            'statut': 'En attente'
        })
        
        updates2 = {
            'quantite_recue': 0.02,
            'ecart': -0.01,
            'statut': 'Action requise'
        }
        
        success2, error2 = wrapper.update_envoi(envoi_id2, updates2)
        assert success2 is True
        assert error2 is None
        
        print(f"✅ Test cas limites réussi - Valeurs nulles et très petites gérées")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
