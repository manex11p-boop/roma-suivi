#!/usr/bin/env python3
"""Test REF-PROBE tracing system."""

import os
import sys


sys.path.insert(0, os.path.abspath("."))

import logging
import tempfile

from src.data.local_repository import LocalRepository


# Configure le logging DEBUG avec sortie console ET fichier
log_handlers = [
    logging.StreamHandler(sys.stdout),  # Console
    logging.FileHandler("ref_probe_test.log", "w"),  # Fichier
]

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=log_handlers,
)

# Log immédiat pour vérifier
logger = logging.getLogger(__name__)
logger.debug("🔍 Test REF-PROBE démarré - logging DEBUG actif")


def test_ref_probe():
    """Test le système de tracing REF-PROBE."""
    print("🔍 Test REF-PROBE - Création et récupération d'envoi avec référence")

    # Créer une DB temporaire
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp:
        db_path = tmp.name

    try:
        repo = LocalRepository(db_path)

        # Test data avec référence spécifique
        envoi_data = {
            "type_envoi": "Colis",
            "reference": "PROBE-TEST-001",  # Référence à tracer
            "description": "Test REF-PROBE tracing",
            "expediteur": "Test Sender",
            "destinataire": "Test Receiver",
            "date_envoi": "2024-01-15",
            "statut": "En cours",
        }

        print(f"📝 Création envoi avec référence: {envoi_data['reference']}")

        # Créer l'envoi (devrait déclencher REF-PROBE create)
        result = repo.create_envoi(envoi_data)
        print(f"✅ Envoi créé avec ID: {result}")

        # Récupérer tous les envois (devrait déclencher REF-PROBE fetch et grid)
        print("📋 Récupération de tous les envois...")
        envois = repo.get_all_envois()
        print(f"✅ Récupéré {len(envois)} envois")

        # Vérifier la référence
        found = False
        for envoi in envois:
            if envoi.get("reference") == "PROBE-TEST-001":
                print(f"🎯 Référence trouvée: {envoi.get('reference')}")
                found = True
                break

        if not found:
            print("❌ Référence NON trouvée dans la liste!")

    finally:
        # Nettoyer
        if os.path.exists(db_path):
            os.unlink(db_path)

    print("\n🔍 Vérifiez les logs ci-dessus pour les traces REF-PROBE")
    print("Recherchez les lignes contenant 'REF-PROBE'")


if __name__ == "__main__":
    test_ref_probe()
