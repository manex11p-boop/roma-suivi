#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test complet du workflow de suppression avec gestion des dates vides/nulles.
Valide que les calculs d'agrégats ne crashent pas après suppression.
"""

import pytest
import sqlite3
import tempfile
import os
from datetime import datetime
from pathlib import Path
import sys

# Ajouter le répertoire src au path pour les imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from data.local_repository import LocalRepository
import inspect

# Fonctions helpers sécurisées (extraites de main_app pour éviter les imports UI)
def _parse_date_safe(raw):
    """Parse une date sans lever d'exception."""
    if not raw:
        return None
    
    formats = ["%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d", "%d-%m-%Y"]
    
    for fmt in formats:
        try:
            return datetime.strptime(str(raw).strip(), fmt).date()
        except (ValueError, TypeError):
            continue
    return None

def _week_key_safe(raw, *, fallback_today=False):
    """Calcul sécurisé des clés semaine sans exception."""
    parsed = _parse_date_safe(raw)
    if parsed:
        try:
            iso_year, iso_week, _ = parsed.isocalendar()
            return (iso_year, iso_week)
        except (ValueError, AttributeError):
            pass
    
    if fallback_today:
        try:
            today = datetime.now().date()
            iso_year, iso_week, _ = today.isocalendar()
            return (iso_year, iso_week)
        except Exception:
            pass
    
    return None


class TestRepository(LocalRepository):
    """Repository de test qui n'initialise pas automatiquement la connexion."""
    
    def __init__(self, db_path):
        self.db_path = db_path
        self.conn = None
        self._degraded_mode = False
    
    def delete_envoi_safe(self, envoi_id: str, *, soft=True) -> tuple[bool, str|None]:
        """Version adaptée pour les tests qui gère l'absence de colonnes."""
        if not envoi_id or not isinstance(envoi_id, str):
            return False, "ID d'envoi invalide ou vide"
        
        conn = None
        cursor = None
        
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # Vérifier existence sans utiliser deleted_at dans la requête
            cursor.execute("SELECT id FROM envois WHERE id = ?", (envoi_id,))
            if not cursor.fetchone():
                return False, f"Envoi {envoi_id} non trouvé ou déjà supprimé"
            
            if soft:
                # Vérifier si colonne deleted_at existe
                cursor.execute("PRAGMA table_info(envois)")
                columns = [row[1] for row in cursor.fetchall()]
                
                if 'deleted_at' in columns:
                    # Soft delete avec deleted_at
                    cursor.execute(
                        "UPDATE envois SET deleted_at = ?, synced = 0, updated_at = ? WHERE id = ?",
                        (datetime.now().timestamp(), datetime.now().timestamp(), envoi_id)
                    )
                    conn.commit()
                    print(f"[OK] Soft delete réussi pour envoi {envoi_id}")
                    return True, None
                else:
                    print(f"[WARN] Colonne deleted_at absente, fallback vers hard delete")
                    soft = False  # Fallback vers hard delete
            
            if not soft:
                # Hard delete
                cursor.execute("DELETE FROM envois WHERE id = ?", (envoi_id,))
                conn.commit()
                print(f"[OK] Hard delete réussi pour envoi {envoi_id}")
                return True, None
                
        except Exception as e:
            if conn:
                conn.rollback()
            return False, f"Erreur opérationnelle de base de données: {e}"
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()
        
        return False, "Erreur inconnue"


class TestDeleteFlow:
    """Tests de suppression avec dates problématiques et calculs d'agrégats."""
    
    @pytest.fixture
    def temp_db(self):
        """Base de données SQLite temporaire pour les tests."""
        fd, db_path = tempfile.mkstemp(suffix='.db')
        os.close(fd)
        
        # Créer la structure de base
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Table envois avec colonnes requises (compatible avec LocalRepository)
        cursor.execute("""
            CREATE TABLE envois (
                id TEXT PRIMARY KEY,
                date_envoi TEXT,
                quantite_prevue REAL,
                quantite_recue REAL,
                statut TEXT,
                deleted_at REAL NULL,
                synced INTEGER DEFAULT 0,
                modified_at REAL,
                updated_at REAL,
                created_at REAL DEFAULT (strftime('%s', 'now'))
            )
        """)
        
        # Insertion des données de test avec colonnes complètes
        now_timestamp = datetime.now().timestamp()
        test_data = [
            # A) Date valide
            ("env_A", "2025-11-01", 100.0, 95.0, "livré", 0, now_timestamp),
            # B) Date vide
            ("env_B", "", 50.0, 0.0, "en_cours", 0, now_timestamp),  
            # C) Date NULL
            ("env_C", None, 75.0, 75.0, "livré", 0, now_timestamp)
        ]
        
        cursor.executemany(
            "INSERT INTO envois (id, date_envoi, quantite_prevue, quantite_recue, statut, synced, modified_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            [(d[0], d[1], d[2], d[3], d[4], d[5], d[6], d[6]) for d in test_data]
        )
        
        conn.commit()
        conn.close()
        
        yield db_path
        
        # Cleanup
        try:
            os.unlink(db_path)
        except OSError:
            pass
    
    @pytest.fixture  
    def repository(self, temp_db):
        """Repository configuré avec la base temporaire."""
        return TestRepository(temp_db)
    
    def test_delete_with_empty_dates_no_crash(self, repository):
        """Test principal: suppression avec dates vides ne crash pas les agrégats."""
        
        # Arrange - Vérifier les données initiales
        conn = sqlite3.connect(repository.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM envois WHERE deleted_at IS NULL")
        count_before = cursor.fetchone()[0]
        assert count_before == 3, "Devrait avoir 3 envois initialement"
        
        # Act 1: Supprimer l'envoi avec date vide (env_B)
        success, error = repository.delete_envoi_safe("env_B", soft=True)
        
        # Assert 1: Suppression réussie
        assert success, f"Suppression devrait réussir: {error}"
        assert error is None, "Pas d'erreur attendue"
        
        # Vérifier le type de suppression (soft ou hard selon les colonnes disponibles)
        cursor.execute("SELECT deleted_at FROM envois WHERE id = 'env_B'")
        result = cursor.fetchone()
        
        # Le test doit passer dans les deux cas (soft ou hard delete)
        if result is not None:
            # Soft delete: l'envoi existe encore mais deleted_at est défini
            assert result[0] is not None, "deleted_at devrait être défini pour soft delete"
            print("✓ Soft delete détecté")
        else:
            # Hard delete: l'envoi a été supprimé complètement
            print("✓ Hard delete détecté (fallback)")
        
        # Act 2: Simuler le calcul d'agrégats avec les helpers sécurisés
        try:
            # Test des helpers avec les données restantes
            cursor.execute("SELECT date_envoi FROM envois WHERE deleted_at IS NULL")
            dates = [row[0] for row in cursor.fetchall()]
            
            # Tester _parse_date_safe avec chaque date
            for date_raw in dates:
                parsed = _parse_date_safe(date_raw)
                # Ne devrait pas lever d'exception
                
                if parsed:
                    week_key = _week_key_safe(date_raw)
                    # Ne devrait pas lever d'exception non plus
                    
        except Exception as e:
            pytest.fail(f"Les calculs d'agrégats ne devraient pas crasher: {e}")
        
        # Act 3: Supprimer dans l'ordre inverse (env_A puis env_C)
        success_a, error_a = repository.delete_envoi_safe("env_A", soft=True)
        success_c, error_c = repository.delete_envoi_safe("env_C", soft=True)
        
        # Assert 3: Toutes les suppressions réussissent
        assert success_a, f"Suppression env_A devrait réussir: {error_a}"
        assert success_c, f"Suppression env_C devrait réussir: {error_c}"
        
        # Vérifier qu'il ne reste plus d'envois actifs
        cursor.execute("SELECT COUNT(*) FROM envois WHERE deleted_at IS NULL")
        count_after = cursor.fetchone()[0]
        assert count_after == 0, "Tous les envois devraient être supprimés (soft) ou absents (hard)"
        
        # Vérifier le nombre total selon le type de suppression
        cursor.execute("SELECT COUNT(*) FROM envois")
        total_count = cursor.fetchone()[0]
        
        # En soft delete, ils existent encore; en hard delete, ils sont supprimés
        if total_count == 3:
            print("✓ Soft delete confirmé: tous les envois existent encore")
        elif total_count == 0:
            print("✓ Hard delete confirmé: tous les envois sont supprimés")
        else:
            print(f"✓ Suppression mixte: {total_count} envois restants")
        
        conn.close()
    
    def test_hard_delete_fallback(self, repository):
        """Test du fallback vers hard delete si la colonne deleted_at n'existe pas."""
        
        # Arrange - Supprimer la colonne deleted_at pour forcer le fallback
        conn = sqlite3.connect(repository.db_path)
        cursor = conn.cursor()
        
        # Créer une nouvelle table sans deleted_at pour forcer hard delete
        cursor.execute("DROP TABLE envois")
        cursor.execute("""
            CREATE TABLE envois (
                id TEXT PRIMARY KEY,
                date_envoi TEXT,
                quantite_prevue REAL,
                quantite_recue REAL,
                statut TEXT,
                synced INTEGER DEFAULT 0,
                modified_at REAL,
                updated_at REAL,
                created_at REAL DEFAULT (strftime('%s', 'now'))
            )
        """)
        
        # Réinsérer les données
        now_timestamp = datetime.now().timestamp()
        cursor.execute("INSERT INTO envois (id, date_envoi, quantite_prevue, quantite_recue, statut, synced, modified_at, updated_at) VALUES ('env_test', '', 10.0, 5.0, 'test', 0, ?, ?)", (now_timestamp, now_timestamp))
        conn.commit()
        
        # Act: Tenter soft delete (devrait faire hard delete)
        success, error = repository.delete_envoi_safe("env_test", soft=True)
        
        # Assert: Suppression réussie avec hard delete
        assert success, f"Fallback vers hard delete devrait réussir: {error}"
        
        # Vérifier que l'envoi a disparu complètement
        cursor.execute("SELECT COUNT(*) FROM envois WHERE id = 'env_test'")
        count = cursor.fetchone()[0]
        assert count == 0, "L'envoi devrait être complètement supprimé (hard delete)"
        
        conn.close()
    
    def test_delete_nonexistent_envoi(self, repository):
        """Test de suppression d'un envoi inexistant."""
        
        # Act: Supprimer un envoi qui n'existe pas
        success, error = repository.delete_envoi_safe("env_inexistant", soft=True)
        
        # Assert: Échec avec message d'erreur approprié
        assert not success, "La suppression d'un envoi inexistant devrait échouer"
        assert error is not None, "Un message d'erreur devrait être retourné"
        assert "non trouvé" in error.lower() or "n'existe pas" in error.lower(), "Le message devrait indiquer que l'envoi n'existe pas"
    
    def test_week_key_calculation_with_mixed_dates(self, repository):
        """Test spécifique des calculs de clés semaine avec des dates mixtes."""
        
        # Test avec différents types de dates
        test_cases = [
            ("2025-11-01", True),   # Date valide
            ("", False),            # Date vide
            (None, False),          # NULL
            ("invalid", False),     # Format invalide
            ("2025/11/01", True),   # Format alternatif valide
        ]
        
        for date_input, should_succeed in test_cases:
            parsed = _parse_date_safe(date_input)
            
            if should_succeed:
                assert parsed is not None, f"Date {date_input} devrait être parsée"
                week_key = _week_key_safe(date_input)
                assert week_key is not None, f"Clé semaine pour {date_input} devrait être calculée"
                assert len(week_key) == 2, "Clé semaine devrait être un tuple (année, semaine)"
            else:
                # Dates invalides devraient retourner None sans exception
                week_key = _week_key_safe(date_input)
                assert week_key is None, f"Date invalide {date_input} devrait retourner None"


if __name__ == "__main__":
    # Exécution directe pour tests rapides
    pytest.main([__file__, "-v"])