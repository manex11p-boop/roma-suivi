"""
Test pour vérifier que la valeur "Référence" apparaît dans la liste après création
"""

import os
import sys
import tempfile
from pathlib import Path

import pytest


# Ajouter le répertoire parent au path pour imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.data.local_repository import LocalRepository


class TestReferenceListWire:
    """Test que la référence créée apparaît bien dans la liste"""

    @pytest.fixture
    def temp_db_path(self):
        """Crée une base SQLite temporaire avec la table envois"""
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp:
            db_path = tmp.name

        # Créer la table envois avec le schéma réel utilisé par l'application
        import sqlite3

        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Table avec colonne reference (comme dans la vraie base)
        cursor.execute(
            """
            CREATE TABLE envois (
                id TEXT PRIMARY KEY,
                ref TEXT DEFAULT '',
                client TEXT DEFAULT '',
                statut TEXT DEFAULT '',
                type TEXT DEFAULT '',
                reference TEXT DEFAULT '',  -- Colonne réelle utilisée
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

    def test_reference_appears_in_list_after_create(self, data_layer):
        """
        Test principal : vérifier que la référence créée apparaît dans list_envois

        Arrange: Base SQLite temporaire avec colonne reference
        Act: 1) create_envoi avec reference="UT-REF-001"
             2) get_all_envois() (méthode utilisée par l'onglet)
        Assert: premier item ou item avec ID inséré contient reference="UT-REF-001"
        """
        # Arrange - Payload minimal avec référence
        test_payload = {
            "reference": "UT-REF-001",  # Référence à tester
            "type": "Colis",
            "description": "Test list wire",
            "expediteur": "Exp Test",
            "destinataire": "Dest Test",
            "quantite_prevue": 5,
            "statut": "En préparation",
        }

        # Act 1 - Créer l'envoi
        created_id = data_layer.create_envoi(test_payload)
        assert created_id is not None, "create_envoi doit retourner un ID"

        # Act 2 - Lister les envois (méthode utilisée par l'onglet "Suivi des envois")
        envois_list = data_layer.get_all_envois()

        # Assert - Vérifications
        assert len(envois_list) > 0, "La liste doit contenir au moins 1 envoi"

        # Chercher l'envoi créé (par ID ou premier de la liste tri DESC)
        target_envoi = None

        # Essayer de trouver par ID d'abord
        for envoi in envois_list:
            if envoi.get("id") == created_id:
                target_envoi = envoi
                break

        # Si pas trouvé par ID, prendre le premier (plus récent)
        if target_envoi is None:
            target_envoi = envois_list[0]

        assert target_envoi is not None, "Envoi cible doit être trouvé"

        # Vérification clé : la référence doit être présente avec la bonne valeur
        assert (
            "reference" in target_envoi
        ), "La clé 'reference' doit être présente dans l'item retourné"
        actual_reference = target_envoi["reference"]
        assert (
            actual_reference == "UT-REF-001"
        ), f"Référence attendue: 'UT-REF-001', trouvée: '{actual_reference}'"

    def test_reference_empty_in_list(self, data_layer):
        """Test que les références vides apparaissent correctement dans la liste"""
        # Payload sans référence
        payload_no_ref = {
            "type": "Palette",
            "description": "Sans référence pour test liste",
            "expediteur": "Exp",
            "destinataire": "Dest",
            "quantite_prevue": 3,
            "statut": "En cours",
        }

        created_id = data_layer.create_envoi(payload_no_ref)
        envois_list = data_layer.get_all_envois()

        # Trouver l'envoi créé
        target_envoi = next((e for e in envois_list if e.get("id") == created_id), None)
        assert target_envoi is not None, "Envoi sans référence doit être trouvé"

        # Référence vide doit être gérée proprement
        assert "reference" in target_envoi, "Clé 'reference' doit exister même si vide"
        ref_value = target_envoi["reference"]
        assert ref_value == "", f"Référence vide doit être '', trouvé: '{ref_value}'"

    def test_multiple_references_in_list(self, data_layer):
        """Test que plusieurs références différentes apparaissent correctement"""
        references_to_test = ["REF-A-001", "REF-B-002", "REF-C-003"]
        created_ids = []

        # Créer plusieurs envois avec références différentes
        for i, ref in enumerate(references_to_test):
            payload = {
                "reference": ref,
                "type": "Document",
                "description": f"Multi test {i+1}",
                "expediteur": f"Exp{i+1}",
                "destinataire": f"Dest{i+1}",
                "quantite_prevue": i + 1,
                "statut": "En préparation",
            }
            created_id = data_layer.create_envoi(payload)
            created_ids.append(created_id)

        # Lister tous les envois
        envois_list = data_layer.get_all_envois()
        assert len(envois_list) >= len(
            references_to_test
        ), "Liste doit contenir tous les envois créés"

        # Vérifier que chaque référence créée est trouvable dans la liste
        found_references = set()
        for envoi in envois_list:
            if envoi.get("id") in created_ids:
                ref = envoi.get("reference", "")
                if ref in references_to_test:
                    found_references.add(ref)

        assert found_references == set(
            references_to_test
        ), f"Toutes les références doivent être trouvées. Attendues: {references_to_test}, trouvées: {found_references}"
