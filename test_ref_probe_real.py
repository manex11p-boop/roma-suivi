#!/usr/bin/env python3
"""Test REF-PROBE avec la base de données existante."""

import os
import sys


sys.path.insert(0, os.path.abspath("."))

import logging

from src.data.local_repository import LocalRepository


# Configure le logging DEBUG avec sortie fichier uniquement
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.FileHandler("ref_probe_real_test.log", "w", encoding="utf-8")],
)

logger = logging.getLogger(__name__)


def test_ref_probe_real():
    """Test le système REF-PROBE avec la vraie DB."""
    print("🔍 Test REF-PROBE avec base de données existante")

    try:
        # Utiliser la vraie DB
        repo = LocalRepository("datastore.sqlite")

        # Test data avec référence spécifique
        envoi_data = {
            "type_envoi": "Colis",
            "reference": "REF-PROBE-REAL-001",  # Référence à tracer
            "description": "Test REF-PROBE avec vraie DB",
            "expediteur": "Test Sender",
            "destinataire": "Test Receiver",
            "date_envoi": "2024-01-15",
            "statut": "En cours",
        }

        print(f"📝 Création envoi avec référence: {envoi_data['reference']}")
        logger.debug("Starting REF-PROBE test with real database")

        # Créer l'envoi (devrait déclencher REF-PROBE create)
        result = repo.create_envoi(envoi_data)
        print(f"✅ Envoi créé avec ID: {result}")

        # Récupérer tous les envois (devrait déclencher REF-PROBE fetch)
        print("📋 Récupération de tous les envois...")
        envois = repo.get_all_envois()
        print(f"✅ Récupéré {len(envois)} envois")

        # Vérifier la référence
        found = False
        for envoi in envois:
            if envoi.get("reference") == "REF-PROBE-REAL-001":
                print(f"🎯 Référence trouvée: {envoi.get('reference')}")
                found = True
                break

        if not found:
            print("❌ Référence NON trouvée dans la liste!")

    except Exception as e:
        print(f"❌ Erreur: {e}")
        logger.exception("Test REF-PROBE failed")

    print("\n🔍 Vérifiez ref_probe_real_test.log pour les traces REF-PROBE")


if __name__ == "__main__":
    test_ref_probe_real()
