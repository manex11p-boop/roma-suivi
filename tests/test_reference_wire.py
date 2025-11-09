"""
Test minimal pour vérifier le flux référence : Form → DataLayer → Table Display
"""

import os
import sys
import tempfile
from pathlib import Path

import pytest


# Ajouter le répertoire parent au path pour imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.data.local_repository import LocalRepository


class TestReferenceWire:
    """Test du flux complet de référence dans l'application"""

    @pytest.fixture
    def temp_db_path(self):
        """Crée une base SQLite temporaire avec la table envois pour les tests"""
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp:
            db_path = tmp.name

        # Créer la table envois avec le schéma utilisé par l'application
        import sqlite3

        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Table avec toutes les colonnes utilisées par LocalRepository
        cursor.execute(
            """
            CREATE TABLE envois (
                id TEXT PRIMARY KEY,
                ref TEXT DEFAULT '',
                client TEXT DEFAULT '',
                statut TEXT DEFAULT '',
                type TEXT DEFAULT '',
                reference TEXT DEFAULT '',
                description TEXT DEFAULT '',
                expediteur TEXT DEFAULT '',
                destinataire TEXT DEFAULT '',
                adresse TEXT DEFAULT '',
                date_envoi TEXT DEFAULT '',
                qte_prevue REAL DEFAULT 0,
                quantite_recue REAL DEFAULT 0,
                ecart REAL DEFAULT 0,
                receptionnaire TEXT DEFAULT '',
                date_reception TEXT DEFAULT '',
                commentaire_reception TEXT DEFAULT '',
                etat_reception TEXT DEFAULT '',
                date_prevue TEXT DEFAULT '',
                poids_kg REAL DEFAULT 0,
                transporteur TEXT DEFAULT '',
                mode_transport TEXT DEFAULT '',
                cout_transport REAL DEFAULT 0,
                created_at REAL,
                updated_at REAL,
                synced INTEGER DEFAULT 0,
                deleted_at REAL DEFAULT NULL,
                device_id TEXT DEFAULT 'local'
            )
        """
        )

        conn.commit()
        conn.close()

        yield db_path
        # Nettoyage après test
        if os.path.exists(db_path):
            os.unlink(db_path)

    @pytest.fixture
    def data_layer(self, temp_db_path):
        """Crée une instance LocalRepository avec base temporaire"""
        return LocalRepository(db_path=temp_db_path)

    def test_reference_create_and_list_flow(self, data_layer):
        """
        Test principal : vérifier que la référence créée apparaît dans la liste

        Arrange: Base SQLite temporaire avec table envois
        Act: 1) create_envoi avec reference="UT-REF-001"
             2) appel méthode listing (get_all_envois)
        Assert: ligne retournée contient reference="UT-REF-001"
        """
        # Arrange - Payload similaire au formulaire réel
        test_payload = {
            "type": "Colis",  # Comme dans le formulaire (pas type_envoi)
            "reference": "UT-REF-001",  # Référence à tester
            "description": "Test unitaire référence",
            "expediteur": "Exp Test",
            "destinataire": "Dest Test",
            "quantite_prevue": 10,
            "statut": "En préparation",
        }

        # Act 1 - Créer l'envoi via DataLayer
        envoi_id = data_layer.create_envoi(test_payload)
        assert envoi_id is not None, "create_envoi doit retourner un ID"
        assert envoi_id.startswith("env_"), "ID doit avoir le format env_*"

        # Act 2 - Récupérer via méthode listing utilisée par l'onglet "Suivi des envois"
        envois_list = data_layer.get_all_envois()

        # Assert - Vérifications
        assert len(envois_list) > 0, "La liste doit contenir au moins 1 envoi"

        # Trouver l'envoi créé (le plus récent)
        created_envoi = next((e for e in envois_list if e.get("id") == envoi_id), None)
        assert created_envoi is not None, f"Envoi {envoi_id} doit être trouvé dans la liste"

        # Vérification clé : la référence doit être présente avec la bonne valeur
        assert "reference" in created_envoi, "La clé 'reference' doit être présente"
        assert (
            created_envoi["reference"] == "UT-REF-001"
        ), f"Référence attendue: 'UT-REF-001', trouvée: '{created_envoi.get('reference')}'"

        # Vérifications bonus pour s'assurer que le mapping type fonctionne aussi
        assert (
            "type_envoi" in created_envoi
        ), "Mapping type→type_envoi doit fonctionner (normalizers.py)"
        assert created_envoi["type_envoi"] == "Colis", "Type doit être mappé correctement"

    def test_reference_empty_handling(self, data_layer):
        """Test que les références vides sont gérées correctement"""
        # Payload sans référence
        payload_no_ref = {
            "type": "Palette",
            "description": "Sans référence",
            "expediteur": "Exp",
            "destinataire": "Dest",
            "quantite_prevue": 5,
            "statut": "En cours",
        }

        envoi_id = data_layer.create_envoi(payload_no_ref)
        envois = data_layer.get_all_envois()

        created_envoi = next((e for e in envois if e.get("id") == envoi_id), None)
        assert created_envoi is not None

        # Référence vide doit être gérée proprement (chaîne vide, pas None)
        ref_value = created_envoi.get("reference", "MISSING")
        assert ref_value == "", f"Référence vide doit être '', trouvé: '{ref_value}'"

    def test_reference_with_special_chars(self, data_layer):
        """Test références avec caractères spéciaux"""
        special_ref = "REF-2025/11-TEST_ÉÀÇ"

        payload = {
            "type": "Document",
            "reference": special_ref,
            "description": "Test caractères spéciaux",
            "expediteur": "Exp",
            "destinataire": "Dest",
            "quantite_prevue": 1,
            "statut": "Expédié",
        }

        envoi_id = data_layer.create_envoi(payload)
        envois = data_layer.get_all_envois()

        created_envoi = next((e for e in envois if e.get("id") == envoi_id), None)
        assert created_envoi is not None
        assert (
            created_envoi["reference"] == special_ref
        ), "Références avec caractères spéciaux doivent être préservées"
