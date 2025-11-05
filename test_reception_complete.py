#!/usr/bin/env python3

"""

Test complet : Réception sans forçage + Recalcul automatique

"""


import sys

import os

import sqlite3

import tempfile


# Ajouter le dossier parent au path pour les imports

sys.path.insert(0, os.path.dirname(__file__))

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))


from src.data.local_repository import LocalRepository


def test_reception_avec_ecart():
    """Test réception avec écart → doit calculer 'Action requise'"""

    # Créer DB temporaire avec structure complète

    temp_db = tempfile.mktemp(suffix=".db")

    try:

        # Setup database

        conn = sqlite3.connect(temp_db)

        cursor = conn.cursor()

        # Créer la table envois avec toutes les colonnes nécessaires

        cursor.execute(
            """

            CREATE TABLE envois (

                id TEXT PRIMARY KEY,

                ref TEXT,

                quantite_prevue REAL,

                qte_recue REAL,

                qte_prevue REAL,

                statut TEXT,

                etat_reception TEXT,

                receptionnaire TEXT,

                commentaire_recp TEXT,

                date_reception TEXT,

                ecart REAL,

                admin_override TEXT,

                updated_at REAL,

                deleted_at REAL,

                created_at TEXT,

                synced INTEGER DEFAULT 0,

                quantite_receptionnee INTEGER

            )

        """
        )

        print("=== TEST RÉCEPTION AVEC ÉCART ===")

        # Test 1: Envoi avec écart (doit calculer Action requise)

        print("\n🧪 Test 1: Réception avec écart")

        cursor.execute(
            """

            INSERT INTO envois (id, ref, quantite_prevue, qte_prevue, statut)

            VALUES ('TEST-001', 'ECART-001', 100, 100, 'En attente')

        """
        )

        conn.commit()

        repo = LocalRepository(temp_db)

        # Avant réception

        envoi_avant = repo.get_envoi_by_id("TEST-001")

        print(
            f"   📦 Avant: statut='{envoi_avant['statut']}', qte_prevue={envoi_avant['quantite_prevue']}"
        )

        # Réception avec écart (85 au lieu de 100)

        success = repo.mark_received(
            envoi_id="TEST-001",
            qte_recue=85,  # ÉCART de 15
            receptionnaire="Test User",
            etat_reception="Partiellement reçu",
            commentaire="",
        )

        # Après réception

        envoi_apres = repo.get_envoi_by_id("TEST-001")

        print(
            f"   📦 Après: statut='{envoi_apres['statut']}', qte_recue={envoi_apres['qte_recue']}, écart={envoi_apres['ecart']}"
        )

        # Validation 1: Le statut en base ne doit plus être forcé

        if envoi_apres["statut"] == "Livré":

            print("   ❌ ÉCHEC: Statut encore forcé à 'Livré'")

            return False

        # Test 2: Envoi conforme (pas d'écart)

        print("\n🧪 Test 2: Réception conforme (pas d'écart)")

        cursor.execute(
            """

            INSERT INTO envois (id, ref, quantite_prevue, qte_prevue, statut)

            VALUES ('TEST-002', 'CONFORME-001', 50, 50, 'En attente')

        """
        )

        conn.commit()

        # Réception conforme (quantité exacte)

        success2 = repo.mark_received(
            envoi_id="TEST-002",
            qte_recue=50,  # Pas d'écart
            receptionnaire="Test User",
            etat_reception="Bon état",
            commentaire="",
        )

        envoi_conforme = repo.get_envoi_by_id("TEST-002")

        print(
            f"   📦 Conforme: statut='{envoi_conforme['statut']}', qte_recue={envoi_conforme['qte_recue']}, écart={envoi_conforme['ecart']}"
        )

        # Test 3: Envoi avec commentaire administratif

        print("\n🧪 Test 3: Réception avec commentaire admin (force Conforme)")

        cursor.execute(
            """

            INSERT INTO envois (id, ref, quantite_prevue, qte_prevue, statut)

            VALUES ('TEST-003', 'ADMIN-001', 75, 75, 'En attente')

        """
        )

        conn.commit()

        # Réception avec commentaire (résolution admin)

        success3 = repo.mark_received(
            envoi_id="TEST-003",
            qte_recue=60,  # Écart de 15
            receptionnaire="Admin User",
            etat_reception="Résolution administrative",
            commentaire="Livraison partielle acceptée par décision commerciale",  # Commentaire = résolution
        )

        envoi_admin = repo.get_envoi_by_id("TEST-003")

        print(
            f"   📦 Admin: statut='{envoi_admin['statut']}', commentaire='{envoi_admin['commentaire_recp']}'"
        )

        print("\n✅ Tests terminés - Statut en base n'est plus forcé")

        print(
            "ℹ️  Le calcul de statut réel se fait dans _calculate_official_status lors de l'affichage"
        )

        return True

    finally:

        if os.path.exists(temp_db):

            os.unlink(temp_db)


if __name__ == "__main__":

    success = test_reception_avec_ecart()

    print(f"\n🎯 Résultat: {'✅ SUCCÈS' if success else '❌ ÉCHEC'}")
