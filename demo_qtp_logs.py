#!/usr/bin/env python3
"""
Script de démonstration des logs [QTP] pour le flux quantite_prevue.

Ce script:
1. Crée une base SQLite temporaire
2. Crée un envoi avec quantite_prevue=55
3. Liste les envois
4. Affiche les logs [QTP] à chaque étape
"""

import sqlite3
import tempfile
import os
import logging
from src.data.local_repository import LocalRepository

# Configurer les logs pour afficher DEBUG
logging.basicConfig(
    level=logging.DEBUG,
    format="%(levelname)s - %(message)s"
)

def main():
    print("=" * 80)
    print("DÉMONSTRATION DU FLUX quantite_prevue AVEC LOGS [QTP]")
    print("=" * 80)

    # Créer une base temporaire
    with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".db") as f:
        db_path = f.name

    print(f"\n📁 Base temporaire: {db_path}\n")

    try:
        # Créer la table avec qte_prevue
        print("1️⃣  Création de la table envois avec colonne qte_prevue...")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE envois (
                id TEXT PRIMARY KEY,
                type TEXT,
                reference TEXT,
                ref TEXT,
                statut TEXT,
                qte_prevue REAL DEFAULT 0,
                type_envoi TEXT,
                description TEXT,
                expediteur TEXT,
                destinataire TEXT,
                adresse TEXT,
                date_envoi TEXT,
                qte_recue REAL DEFAULT 0,
                ecart REAL DEFAULT 0,
                receptionnaire TEXT,
                date_reception TEXT,
                commentaire_recep TEXT,
                etat_recep TEXT,
                date_prevue TEXT,
                poids_kg REAL DEFAULT 0,
                transporteur TEXT,
                mode_transport TEXT,
                cout_transport REAL DEFAULT 0,
                created_at TEXT,
                updated_at REAL,
                synced INTEGER DEFAULT 0,
                deleted_at REAL,
                device_id TEXT,
                quantite_recue REAL DEFAULT 0,
                etat_reception TEXT,
                commentaire_reception TEXT
            )
        """
        )
        conn.commit()
        conn.close()
        print("   ✅ Table créée\n")

        # Créer le repository
        print("2️⃣  Création du LocalRepository...")
        print("   Cherchez le log: [OK] Colonne quantité prévue trouvée: qte_prevue\n")
        repo = LocalRepository(db_path=db_path)
        print(f"   ✅ Repository créé (colonne détectée: {repo._qte_prevue_col})\n")

        # Créer un envoi avec quantite_prevue=55
        print("3️⃣  Création d'un envoi avec quantite_prevue=55.0...")
        print("   Cherchez les logs:")
        print("   - [QTP] insert col=qte_prevue val=55.0")
        print("   - [QTP] db after insert id=... -> qte_prevue=55.0\n")

        envoi_id = repo.create_envoi(
            {
                "reference": "DEMO-QTP-001",
                "quantite_prevue": 55.0,
                "expediteur": "Test Sender",
                "destinataire": "Test Receiver",
                "statut": "En attente",
            }
        )
        print(f"   ✅ Envoi créé: {envoi_id}\n")

        # Lister les envois
        print("4️⃣  Récupération de la liste des envois...")
        print("   Cherchez le log: [QTP] list first quantite_prevue=55.0\n")

        envois = repo.get_all_envois()
        print(f"   ✅ {len(envois)} envoi(s) récupéré(s)\n")

        # Vérifier le résultat
        print("5️⃣  Vérification du résultat...")
        if envois:
            envoi = envois[0]
            print(f"   📦 Référence: {envoi.get('reference')}")
            print(f"   📊 Quantité prévue: {envoi.get('quantite_prevue')}")

            if envoi.get('quantite_prevue') == 55.0:
                print("\n   ✅✅✅ TEST RÉUSSI: quantite_prevue == 55.0 ✅✅✅")
            else:
                print(f"\n   ❌ ÉCHEC: attendu 55.0, obtenu {envoi.get('quantite_prevue')}")

        print("\n" + "=" * 80)
        print("RÉSUMÉ DES LOGS [QTP] ATTENDUS:")
        print("=" * 80)
        print("1. [OK] Colonne quantité prévue trouvée: qte_prevue")
        print("2. [QTP] insert col=qte_prevue val=55.0")
        print("3. [QTP] db after insert id=env_... -> qte_prevue=55.0")
        print("4. [QTP] list first quantite_prevue=55.0")
        print("=" * 80 + "\n")

    finally:
        # Nettoyer
        if os.path.exists(db_path):
            os.remove(db_path)
            print(f"🧹 Base temporaire supprimée: {db_path}")


if __name__ == "__main__":
    main()
