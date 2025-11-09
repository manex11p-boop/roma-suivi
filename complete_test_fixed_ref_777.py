#!/usr/bin/env python3
"""Test complet pour créer FIXED-REF-777 et capturer TOUS les logs REF-PROBE."""

import os
import sys


sys.path.insert(0, os.path.abspath("."))

import logging

from src.data.local_repository import LocalRepository


# Configure le logging DEBUG pour capturer tous les REF-PROBE
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler("complete_ref_probe_logs.log", "w", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)

logger = logging.getLogger(__name__)


def create_and_test_fixed_ref_777():
    """Créer envoi FIXED-REF-777 et capturer TOUS les logs REF-PROBE."""

    print("=" * 60)
    print("🎯 TEST COMPLET : Création envoi FIXED-REF-777")
    print("=" * 60)

    try:
        # Connexion à la vraie DB
        repo = LocalRepository("datastore.sqlite")

        # Données de l'envoi avec la référence demandée
        envoi_data = {
            "type_envoi": "Colis",
            "reference": "FIXED-REF-777",
            "description": "Test manuel interface graphique",
            "expediteur": "Expéditeur Test",
            "destinataire": "Destinataire Test",
            "date_envoi": "2025-11-05",
            "statut": "En préparation",
        }

        print("\n1️⃣ CRÉATION D'ENVOI")
        print(f"   Référence: {envoi_data['reference']}")

        logger.info("=== DÉBUT CRÉATION ENVOI FIXED-REF-777 ===")

        # ÉTAPE 1: Créer l'envoi (capture payload + insert + db verification)
        result = repo.create_envoi(envoi_data)
        print(f"   ✅ Envoi créé avec ID: {result}")

        print("\n2️⃣ RÉCUPÉRATION LISTE (simulation du refresh)")

        # ÉTAPE 2: Récupérer tous les envois (capture list + grid logs)
        envois = repo.get_all_envois()
        print(f"   ✅ {len(envois)} envois récupérés")

        print("\n3️⃣ VÉRIFICATION PRÉSENCE DANS LA LISTE")

        # ÉTAPE 3: Chercher notre envoi dans la liste
        found_envois = []
        for i, envoi in enumerate(envois):
            ref = envoi.get("reference", "")
            if ref == "FIXED-REF-777":
                found_envois.append((i, envoi))
                print(f"   🎯 Trouvé à l'index {i}: ID={envoi.get('id')}, Référence='{ref}'")

        if found_envois:
            print(f"   ✅ {len(found_envois)} envoi(s) FIXED-REF-777 trouvé(s) dans la liste")
        else:
            print("   ❌ Envoi FIXED-REF-777 NON trouvé dans la liste!")

        logger.info("=== FIN TEST FIXED-REF-777 ===")

        print("\n4️⃣ LOGS REF-PROBE CAPTURÉS")
        print("   📄 Fichier: complete_ref_probe_logs.log")
        print("   📋 Consultez le fichier pour voir tous les [REF-PROBE]")

    except Exception as e:
        print(f"❌ Erreur: {e}")
        logger.exception("Échec du test FIXED-REF-777")

    print("\n" + "=" * 60)


if __name__ == "__main__":
    create_and_test_fixed_ref_777()
