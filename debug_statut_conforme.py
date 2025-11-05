#!/usr/bin/env python3
"""
Debug du calcul de statut - Pourquoi des écarts donnent "Conforme" ?
"""

import sys
import os
import sqlite3
import logging

# Ajouter le dossier parent au path pour les imports
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from src.data.local_repository import LocalRepository


def debug_status_calculation():
    """Debug du calcul de statut pour les envois avec écart"""

    DB_PATH = "roma.db"
    if not os.path.exists(DB_PATH):
        print("❌ Base roma.db introuvable")
        return False

    # Activer les logs
    logging.basicConfig(level=logging.INFO)

    try:
        # Récupérer les envois avec écarts mais statut "Conforme"
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT id, ref, statut, quantite_prevue, qte_recue, qte_prevue,
                   ecart, etat_reception, commentaire_recp, admin_override,
                   date_reception, receptionnaire
            FROM envois
            WHERE deleted_at IS NULL
            AND statut = 'Conforme'
            AND ecart != 0
            AND ecart IS NOT NULL
            ORDER BY ABS(ecart) DESC
            LIMIT 5
        """
        )

        envois_problemes = cursor.fetchall()
        conn.close()

        print("=== DEBUG CALCUL STATUT ===")
        print(f"📊 Envois 'Conforme' avec écart: {len(envois_problemes)}")

        if envois_problemes:
            for i, envoi in enumerate(envois_problemes):
                (
                    envoi_id,
                    ref,
                    statut,
                    qte_prev1,
                    qte_recue,
                    qte_prev2,
                    ecart,
                    etat_recep,
                    commentaire,
                    admin_override,
                    date_recep,
                    receptionnaire,
                ) = envoi

                print(f"\n🐛 Problème {i+1}: Envoi {ref}")
                print(f"   📦 Statut en base: '{statut}'")
                print(
                    f"   📊 Quantités: prévue={qte_prev1}/{qte_prev2}, reçue={qte_recue}"
                )
                print(f"   ⚠️  Écart calculé: {ecart}")
                print(f"   🎯 État réception: '{etat_recep}'")
                print(f"   💬 Commentaire: '{commentaire}'")
                print(f"   🔒 Admin override: '{admin_override}'")
                print(f"   📅 Date réception: '{date_recep}'")
                print(f"   👤 Réceptionnaire: '{receptionnaire}'")

                # Analyser pourquoi il est "Conforme"
                if admin_override and str(admin_override).strip() not in [
                    "None",
                    "NULL",
                    "",
                ]:
                    print("   ✅ RAISON: Override admin détecté → Force 'Conforme'")
                elif commentaire and str(commentaire).strip() not in [
                    "None",
                    "NULL",
                    "",
                ]:
                    print("   ✅ RAISON: Commentaire détecté → Force 'Conforme'")
                else:
                    print(
                        f"   ❌ PROBLÈME: Ni override ni commentaire, mais écart={ecart} !"
                    )
                    print("       → Devrait être 'Action requise'")

        print("\n🔍 DIAGNOSTIC:")
        print(
            "   • Si admin_override ou commentaire_recp non vides → 'Conforme' forcé"
        )
        print(
            "   • Si écart sans override/commentaire → BUG dans _calculate_official_status"
        )

        return True

    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False


def test_specific_envoi(envoi_ref):
    """Test le calcul de statut pour un envoi spécifique"""

    DB_PATH = "roma.db"
    repo = LocalRepository(DB_PATH)

    # Récupérer l'envoi
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT * FROM envois WHERE ref = ? AND deleted_at IS NULL
    """,
        (envoi_ref,),
    )

    envoi = cursor.fetchone()
    if not envoi:
        print(f"❌ Envoi {envoi_ref} non trouvé")
        return

    # Récupérer les noms de colonnes
    cursor.execute("PRAGMA table_info(envois)")
    columns = [col[1] for col in cursor.fetchall()]
    conn.close()

    # Convertir en dict
    envoi_dict = dict(zip(columns, envoi))

    print(f"\n=== TEST ENVOI {envoi_ref} ===")
    print("📦 Données brutes:")
    for key in [
        "id",
        "ref",
        "statut",
        "quantite_prevue",
        "qte_recue",
        "ecart",
        "etat_reception",
        "commentaire_recp",
        "admin_override",
    ]:
        value = envoi_dict.get(key, "N/A")
        print(f"   {key}: '{value}'")


if __name__ == "__main__":
    debug_status_calculation()

    # Test avec un envoi spécifique si fourni
    if len(sys.argv) > 1:
        test_specific_envoi(sys.argv[1])
