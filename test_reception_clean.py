#!/usr/bin/env python3

"""

Test de réception sans forçage de statut

Vérifie que mark_received ne force plus "Livré" en dur

"""


import sys

import os

import sqlite3

import tempfile


# Ajouter le dossier parent au path pour les imports

sys.path.insert(0, os.path.dirname(__file__))

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))


from src.data.local_repository import LocalRepository


def test_mark_received_no_hardcoded_status():
    """Test que mark_received ne force plus statut='Livré'"""

    # Créer DB temporaire

    temp_db = tempfile.mktemp(suffix=".db")

    try:

        # Setup database

        conn = sqlite3.connect(temp_db)

        cursor = conn.cursor()

        # Créer la table envois (structure simplifiée mais avec colonnes nécessaires)

        cursor.execute(
            """

            CREATE TABLE envois (

                id TEXT PRIMARY KEY,

                ref TEXT,

                quantite_prevue REAL,

                qte_recue REAL,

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

                qte_prevue REAL,

                quantite_receptionnee INTEGER

            )

        """
        )

        # Insérer un envoi de test

        cursor.execute(
            """

            INSERT INTO envois (id, ref, quantite_prevue, qte_prevue, statut)

            VALUES ('1', 'TEST-001', 100, 100, 'En attente')

        """
        )

        conn.commit()

        conn.close()

        # Test avec LocalRepository

        repo = LocalRepository(temp_db)

        print("🧪 Test: mark_received sans forçage de statut")

        print(f"   Base de test: {temp_db}")

        # Avant réception

        envoi_avant = repo.get_envoi_by_id("1")

        print(f"   📦 Avant réception: statut='{envoi_avant['statut']}'")

        # Marquer comme reçu

        success = repo.mark_received(
            envoi_id="1",  # ID en string comme dans la vraie DB
            qte_recue=100,  # Quantité conforme
            receptionnaire="Test User",
            etat_reception="Bon état",
            commentaire="",
        )

        print(f"   ✅ Réception: {'succès' if success else 'échec'}")

        # Après réception

        envoi_apres = repo.get_envoi_by_id("1")

        print(f"   📦 Après réception: statut='{envoi_apres['statut']}'")

        print(f"   📦 qte_recue='{envoi_apres['qte_recue']}'")

        print(f"   📦 receptionnaire='{envoi_apres['receptionnaire']}'")

        print(f"   📦 etat_reception='{envoi_apres['etat_reception']}'")

        # Validation

        if envoi_apres["statut"] == "Livré":

            print("   ❌ ÉCHEC: Le statut est encore forcé à 'Livré' !")

            return False

        else:

            print("   ✅ SUCCÈS: Le statut n'est plus forcé en dur")

            print(f"   ℹ️  Nouveau statut: '{envoi_apres['statut']}'")

            return True

    finally:

        # Nettoyage

        if os.path.exists(temp_db):

            os.unlink(temp_db)


if __name__ == "__main__":

    print("=== TEST NETTOYAGE STATUT FORCÉ ===")

    success = test_mark_received_no_hardcoded_status()

    print(f"\n🎯 Résultat: {'✅ SUCCÈS' if success else '❌ ÉCHEC'}")
