#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
data_layer_wrapper.py

Couche d'abstraction améliorée pour les opérations de base de données.
Fournit une interface normalisée, robuste et avec gestion d'erreurs pour tous les backends.
"""

from typing import Dict, Any, Tuple, Optional, Union
import sqlite3
from logging_config import get_app_logger, log_database_operation, log_exception_with_context


class DataLayerWrapper:
    """
    Wrapper robuste pour les opérations de base de données.
    
    Fonctionnalités:
    - Normalisation des clés/colonnes
    - Gestion d'erreurs contextuelles
    - Support SQLite et PostgreSQL
    - Mapping colonnes legacy
    - Logging intégré
    """
    
    def __init__(self, backend_instance):
        """
        Initialise le wrapper avec une instance de backend.
        
        Args:
            backend_instance: Instance DataStore, FirebaseManager, SupabaseAdapter, etc.
        """
        self._backend = backend_instance
        self._logger = get_app_logger()
        
        # Mapping colonnes standardisées -> colonnes legacy/alternatives
        self._column_mappings = {
            "quantite_recue": ["quantite_receptionnee", "qte_recue", "qty_received"],
            "etat_reception": ["etat_recep", "delivery_state", "reception_state"],
            "commentaire_reception": ["commentaire_recep", "comment_receipt", "reception_comment"],
            "ecart_calcule": ["ecart", "gap", "difference"],
            "date_reception": ["received_at", "reception_date"],
            "receptionnaire": ["note_receipt", "received_by"]
        }
    
    def update_envoi(self, envoi_id: str, updates: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
        """
        Met à jour un envoi avec normalisation des clés et gestion d'erreurs robuste.
        
        Args:
            envoi_id: Identifiant de l'envoi
            updates: Dictionnaire des modifications
            
        Returns:
            Tuple (succès: bool, erreur: Optional[str])
        """
        if not envoi_id:
            return False, "ID envoi requis"
            
        if not updates:
            return True, None  # Rien à faire
        
        try:
            # === 1. NORMALISATION ET NETTOYAGE ===
            normalized_updates = self._normalize_updates(updates)
            
            if not normalized_updates:
                return True, None  # Aucune modification valide
            
            # === 2. TENTATIVE MISE À JOUR ===
            log_database_operation(self._logger, "UPDATE", "envois", envoi_id)
            
            success, error_msg = self._execute_update(envoi_id, normalized_updates)
            
            if success:
                log_database_operation(self._logger, "UPDATE", "envois", envoi_id, True)
                return True, None
            else:
                # === 3. GESTION D'ERREURS ET RETRY AVEC MAPPING ===
                if self._is_column_error(error_msg):
                    self._logger.warning(f"Erreur colonnes détectée, tentative mapping: {error_msg}")
                    
                    # Retry avec colonnes mappées
                    mapped_updates = self._apply_column_mappings(normalized_updates)
                    if mapped_updates != normalized_updates:
                        self._logger.info(f"Retry avec mapping colonnes: {mapped_updates}")
                        success_retry, error_retry = self._execute_update(envoi_id, mapped_updates)
                        
                        if success_retry:
                            log_database_operation(self._logger, "UPDATE", "envois", envoi_id, True)
                            return True, None
                        else:
                            error_msg = error_retry
                
                # Log échec final
                log_database_operation(self._logger, "UPDATE", "envois", envoi_id, False, error_msg)
                return False, self._format_error_message(error_msg)
                
        except Exception as e:
            log_exception_with_context(self._logger, e, "data_layer_update", 
                                     {"envoi_id": envoi_id, "updates": updates})
            return False, f"Erreur technique: {str(e)}"
    
    def _normalize_updates(self, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Normalise et nettoie les clés/valeurs du dictionnaire de mise à jour."""
        normalized = {}
        
        # Colonnes interdites (ne jamais mettre à jour)
        forbidden = {"id", "created_at"}
        
        # Colonnes connues valides
        valid_columns = {
            "quantite_recue", "etat_reception", "commentaire_reception", 
            "ecart_calcule", "ecart", "date_reception", "receptionnaire",
            "statut", "updated_at"
        }
        
        for key, value in updates.items():
            # Ignorer colonnes interdites
            if key in forbidden:
                continue
                
            # Nettoyer la clé
            clean_key = str(key).strip().lower()
            
            # Valeurs None/vides vers chaîne vide pour les champs texte
            if value is None:
                if any(text_field in clean_key for text_field in ["commentaire", "etat", "receptionnaire"]):
                    value = ""
                elif any(num_field in clean_key for num_field in ["quantite", "ecart"]):
                    value = 0.0
            
            # Conversion types appropriés
            if "quantite" in clean_key or "ecart" in clean_key:
                try:
                    value = float(value) if value != "" else 0.0
                except (ValueError, TypeError):
                    value = 0.0
            
            # Accepter toutes les clés (backend filtrera)
            normalized[key] = value
        
        return normalized
    
    def _execute_update(self, envoi_id: str, updates: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
        """Exécute la mise à jour via le backend."""
        try:
            if hasattr(self._backend, 'update_envoi'):
                return self._backend.update_envoi(envoi_id, updates)
            else:
                raise NotImplementedError("Backend ne supporte pas update_envoi")
        except Exception as e:
            return False, str(e)
    
    def _is_column_error(self, error_msg: Optional[str]) -> bool:
        """Détecte si l'erreur est liée à des colonnes inexistantes."""
        if not error_msg:
            return False
            
        error_lower = error_msg.lower()
        column_indicators = [
            "column", "no such column", "unknown column", "does not exist",
            "invalid column", "field", "attribute"
        ]
        
        return any(indicator in error_lower for indicator in column_indicators)
    
    def _apply_column_mappings(self, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Applique les mappings de colonnes legacy."""
        mapped = {}
        
        for key, value in updates.items():
            mapped[key] = value  # Garder la clé originale
            
            # Ajouter mappings si disponibles
            if key in self._column_mappings:
                for alternative in self._column_mappings[key]:
                    mapped[alternative] = value
        
        return mapped
    
    def _format_error_message(self, error_msg: Optional[str]) -> str:
        """Formate le message d'erreur pour l'utilisateur."""
        if not error_msg:
            return "Erreur inconnue"
            
        error_lower = error_msg.lower()
        
        if "column" in error_lower:
            return f"Erreur de base de données : {error_msg}. Consultez les logs."
        elif "constraint" in error_lower:
            return f"Contrainte de base violée : {error_msg}"
        elif "timeout" in error_lower:
            return "Délai d'attente dépassé. Réessayez."
        elif "lock" in error_lower:
            return "Base de données verrouillée. Réessayez dans quelques secondes."
        else:
            return "Erreur technique lors de la réception. Les logs détaillés ont été enregistrés."
    
    def get_all_envois(self):
        """Délègue au backend."""
        return self._backend.get_all_envois()
    
    def create_envoi(self, payload):
        """Délègue au backend."""
        return self._backend.create_envoi(payload)
    
    def delete_envoi(self, envoi_id):
        """Délègue au backend."""
        return self._backend.delete_envoi(envoi_id)
    
    def __getattr__(self, name):
        """Délègue tous les autres attributs au backend."""
        return getattr(self._backend, name)


def create_robust_data_layer(original_data_layer):
    """
    Crée une couche data robuste à partir d'un backend existant.
    
    Args:
        original_data_layer: Instance backend (DataStore, FirebaseManager, etc.)
        
    Returns:
        Instance DataLayerWrapper configurée
    """
    logger = get_app_logger()
    logger.info(f"Création couche data robuste pour: {type(original_data_layer).__name__}")
    
    return DataLayerWrapper(original_data_layer)


if __name__ == "__main__":
    # Tests unitaires
    print("🧪 Tests DataLayerWrapper")
    
    # Mock backend pour tests
    class MockBackend:
        def update_envoi(self, envoi_id, updates):
            print(f"Mock UPDATE: {envoi_id} -> {updates}")
            return True, None
            
        def get_all_envois(self):
            return [["TEST-001", "Test", 10, 8]], ["id", "description", "qprev", "qrec"]
    
    # Test wrapper
    mock = MockBackend()
    wrapper = DataLayerWrapper(mock)
    
    # Test mise à jour normale
    success, error = wrapper.update_envoi("TEST-001", {
        "quantite_recue": 8.5,
        "etat_reception": "Conforme", 
        "commentaire_reception": "RAS",
        "ecart_calcule": 1.5
    })
    
    print(f"Résultat: success={success}, error={error}")
    print("✅ Tests terminés")