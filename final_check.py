#!/usr/bin/env python3
"""Test final pour vérifier FIXED-REF-777 dans la liste complète."""

import os
import sys


sys.path.insert(0, os.path.abspath("."))

import logging

from src.data.local_repository import LocalRepository


# Configure le logging DEBUG
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler("final_check.log", "w", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)


def final_check():
    """Vérification finale des envois avec FIXED-REF-777."""
    print("🔍 Vérification finale - Liste complète des envois")

    try:
        repo = LocalRepository("datastore.sqlite")
        envois = repo.get_all_envois()

        print(f"📋 Total envois récupérés: {len(envois)}")

        # Chercher FIXED-REF-777
        fixed_ref_envois = []
        for i, envoi in enumerate(envois):
            ref = envoi.get("reference", "")
            if "FIXED-REF-777" in str(ref):
                fixed_ref_envois.append((i, envoi))
                print(f"🎯 Trouvé à l'index {i}: ID={envoi.get('id')}, Reference='{ref}'")

        if fixed_ref_envois:
            print(f"✅ {len(fixed_ref_envois)} envoi(s) FIXED-REF-777 trouvé(s)")
        else:
            print("❌ Aucun envoi FIXED-REF-777 trouvé")

        # Afficher les 5 derniers pour contexte
        print("\n📋 Les 5 derniers envois:")
        for i, envoi in enumerate(envois[-5:], len(envois) - 5):
            ref = envoi.get("reference", "N/A")
            print(f"  [{i}] ID: {envoi.get('id')} | Ref: '{ref}'")

    except Exception as e:
        print(f"❌ Erreur: {e}")


if __name__ == "__main__":
    final_check()
