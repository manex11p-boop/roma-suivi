#!/usr/bin/env python3
"""Test manuel pour créer envoi avec FIXED-REF-777 et capturer les logs REF-PROBE."""

import os
import sys


sys.path.insert(0, os.path.abspath("."))

import logging

from src.data.local_repository import LocalRepository


# Configure le logging DEBUG avec fichier spécifique
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.FileHandler("fixed_ref_777_test.log", "w", encoding="utf-8")],
)

logger = logging.getLogger(__name__)


def test_fixed_ref_777():
    """Créer envoi avec FIXED-REF-777 et capturer tous les logs REF-PROBE."""
    print("🔍 Test création envoi avec FIXED-REF-777")

    try:
        # Utiliser la vraie DB
        repo = LocalRepository("datastore.sqlite")

        # Test data avec la référence demandée
        envoi_data = {
            "type_envoi": "Colis",
            "reference": "FIXED-REF-777",  # Référence à tracer
            "description": "Test manuel FIXED-REF-777",
            "expediteur": "Test Sender",
            "destinataire": "Test Receiver",
            "date_envoi": "2024-01-15",
            "statut": "En cours",
        }

        print(f"📝 Création envoi avec référence: {envoi_data['reference']}")
        logger.debug("=== DÉBUT TEST FIXED-REF-777 ===")

        # Créer l'envoi (devrait déclencher tous les REF-PROBE create)
        result = repo.create_envoi(envoi_data)
        print(f"✅ Envoi créé avec ID: {result}")

        # Récupérer tous les envois (devrait déclencher tous les REF-PROBE fetch et list)
        print("📋 Récupération de tous les envois...")
        envois = repo.get_all_envois()
        print(f"✅ Récupéré {len(envois)} envois")

        # Vérifier la référence
        found = False
        for envoi in envois:
            if envoi.get("reference") == "FIXED-REF-777":
                print(f"🎯 Référence trouvée: {envoi.get('reference')}")
                found = True
                break

        if not found:
            print("❌ Référence NON trouvée dans la liste!")

        logger.debug("=== FIN TEST FIXED-REF-777 ===")

    except Exception as e:
        print(f"❌ Erreur: {e}")
        logger.exception("Test FIXED-REF-777 failed")

    print("\n🔍 Vérifiez fixed_ref_777_test.log pour tous les logs [REF-PROBE]")


if __name__ == "__main__":
    test_fixed_ref_777()
