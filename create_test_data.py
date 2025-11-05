#!/usr/bin/env python3
"""
Création d'un jeu de données minimal pour tester l'application
"""
import sqlite3


def create_test_data():
    print("🔧 CRÉATION D'UN JEU DE DONNÉES DE TEST")
    print("=" * 50)

    try:
        # Connexion à la base
        conn = sqlite3.connect("datastore.sqlite")
        cursor = conn.cursor()

        # Vérifier la structure de la table
        cursor.execute("PRAGMA table_info(envois)")
        columns = [row[1] for row in cursor.fetchall()]
        print(f"Colonnes disponibles: {len(columns)}")

        # Compter les envois existants
        cursor.execute("SELECT COUNT(*) FROM envois")
        count = cursor.fetchone()[0]
        print(f"Envois existants: {count}")

        if count == 0:
            print("Création d'un envoi de test...")

            # Insertion d'un envoi minimal de test avec toutes les colonnes obligatoires
            cursor.execute(
                """
                INSERT INTO envois (
                    reference, type_envoi, description, expediteur, destinataire,
                    adresse, date_envoi, statut, updated_at
                ) VALUES (
                    'TEST001', 'Colis', 'Envoi de test pour validation',
                    'Expéditeur Test', 'Destinataire Test',
                    'Adresse Test', '2025-10-30', 'En cours', datetime('now')
                )
            """
            )

            conn.commit()
            print("✅ Envoi de test créé avec succès")
        else:
            print("Des envois existent déjà")

        conn.close()
        print("✅ Opération terminée")

    except Exception as e:
        print(f"❌ Erreur: {e}")


if __name__ == "__main__":
    create_test_data()
