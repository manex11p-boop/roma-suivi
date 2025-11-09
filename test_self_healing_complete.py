#!/usr/bin/env python3
"""
Test de vérification complet du système d'auto-réparation
"""

import os
import sqlite3

from src.data.local_repository import LocalRepository


def test_self_healing_system():
    """Test complet du système d'auto-réparation"""

    print("🔧 TEST SYSTÈME D'AUTO-RÉPARATION")
    print("=" * 50)

    # Test 1: Vérifier la détection des colonnes
    print("\n📊 Test 1: Détection des colonnes")
    repo = LocalRepository()

    print(f"   📁 Base de données: {repo.db_path}")
    print(f"   📄 Fichier existe: {os.path.exists(repo.db_path)}")

    # Vérifier les colonnes dans la vraie base
    conn = sqlite3.connect(repo.db_path)
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(envois)")
    existing_cols = [row[1].lower() for row in cursor.fetchall()]
    conn.close()

    required = ["quantite_recue", "etat_reception", "commentaire_reception"]
    missing = [col for col in required if col.lower() not in existing_cols]

    print(f"   📋 Colonnes requises: {required}")
    print(f"   ❌ Colonnes manquantes: {missing}")
    print(f"   ✅ Colonnes présentes: {len(required) - len(missing)}/{len(required)}")

    # Test 2: État du mode dégradé
    print("\n⚙️ Test 2: État du mode dégradé")
    is_degraded, reason = repo.is_degraded_mode()

    print(f"   🔴 Mode dégradé: {is_degraded}")
    if is_degraded:
        print(f"   📝 Raison: {reason}")
    else:
        print("   ✅ Mode normal - Système opérationnel")

    # Test 3: Simulation UI
    print("\n🖥️ Test 3: Impact sur l'interface utilisateur")
    if is_degraded:
        print("   🔴 Bouton 'Marquer reçu': DÉSACTIVÉ")
        print("   💬 Tooltip: ⚠️ Mode dégradé - Colonnes de réception manquantes")
        print("   📊 Status bar: ⚠️ Mode dégradé - Fonctionnalités limitées")
    else:
        print("   ✅ Bouton 'Marquer reçu': ACTIVÉ")
        print("   💬 Tooltip: Marquer cet envoi comme reçu")
        print("   📊 Status bar: Normal")

    # Test 4: Recommandations
    print("\n💡 Test 4: Recommandations")
    if is_degraded:
        print("   🔧 Action requise: Exécuter migration des colonnes de réception")
        print("   📝 Commande: python scripts/migrate_reception_fields.py")
        print("   🎯 Alternative: Utiliser Dev Bootstrap pour migration automatique")
    else:
        print("   ✅ Aucune action requise - Système opérationnel")

    print("\n" + "=" * 50)
    print(f"🎯 RÉSULTAT: {'SYSTÈME EN MODE DÉGRADÉ' if is_degraded else 'SYSTÈME OPÉRATIONNEL'}")
    print("=" * 50)

    return not is_degraded


if __name__ == "__main__":
    success = test_self_healing_system()

    if success:
        print("\n🎉 Le système d'auto-réparation fonctionne correctement !")
        print("   ✅ Toutes les colonnes sont présentes")
        print("   ✅ Mode normal activé")
        print("   ✅ Fonctionnalités de réception disponibles")
    else:
        print("\n⚠️ Le système d'auto-réparation a détecté des problèmes !")
        print("   🔧 Mode dégradé activé pour protéger l'application")
        print("   📋 Fonctionnalités de réception désactivées")
        print("   💡 Exécutez une migration pour résoudre le problème")
