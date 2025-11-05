# -*- coding: utf-8 -*-
"""
Diagnostic FirebaseManager hydratation
"""

import os
import sys
import uuid

# Ajouter le répertoire principal au path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def debug_firebasemanager():
    """Debug FirebaseManager hydratation"""
    print("=" * 60)
    print("🔧 DEBUG: FirebaseManager hydratation")
    print("=" * 60)

    try:
        from main_app import FirebaseManager
        from src.data.local_repository import LocalRepository

        # 1. Créer envoi directement dans SQLite
        repo = LocalRepository()
        envoi_id = str(uuid.uuid4())

        payload = {
            "id": envoi_id,
            "type": "Test",
            "reference": "DBG-001",
            "qte_prevue": 5.0,  # Vrai nom DB
            "mode_transport": "Test",  # Vrai nom DB
        }

        print(f"🆔 ID de test: {envoi_id}")
        success = repo.create_envoi(payload)

        if success:
            print("✅ Envoi créé dans SQLite")
        else:
            print("❌ Échec création")
            return

        # 2. Tester FirebaseManager.get_all_envois()
        print("\n🔍 Test FirebaseManager.get_all_envois()")
        print("-" * 40)

        fb = FirebaseManager()
        rows, headers = fb.get_all_envois()

        print(f"Nombre d'envois: {len(rows)}")
        print(f"Headers: {headers}")

        if len(rows) > 0:
            print(f"Premier envoi: {rows[0]}")

            # Chercher notre envoi
            found = False
            for i, row in enumerate(rows):
                if len(row) > 0 and str(row[0]) == envoi_id:
                    print(f"✅ Envoi trouvé à la ligne {i}: {row}")
                    found = True
                    break

            if not found:
                print(f"❌ Envoi {envoi_id} non trouvé dans get_all_envois")
                print("🔍 Premiers envois disponibles:")
                for i, row in enumerate(rows[:3]):
                    id_val = row[0] if len(row) > 0 else "VIDE"
                    print(f"  {i}: ID='{id_val}'")
        else:
            print("❌ Aucun envoi retourné par get_all_envois")

        # 3. Tester FirebaseManager.get_envoi_by_id()
        print("\n🔍 Test FirebaseManager.get_envoi_by_id()")
        print("-" * 40)

        result = fb.get_envoi_by_id(envoi_id)

        if result:
            print(f"✅ get_envoi_by_id réussi: {result}")
        else:
            print("❌ get_envoi_by_id échoué")

        # 4. Vérifier self._local_envois
        print("\n🔍 FirebaseManager._local_envois")
        print("-" * 40)

        print(f"Nombre d'envois locaux: {len(fb._local_envois)}")
        if len(fb._local_envois) > 0:
            print(f"Premier envoi local: {fb._local_envois[0]}")
        else:
            print("❌ _local_envois est vide")

        # 5. Vérifier self.db
        print("\n🔍 FirebaseManager.db")
        print("-" * 40)

        print(f"self.db: {fb.db}")
        if fb.db is None:
            print("⚠️  FirebaseManager utilise _local_envois, pas Firebase")
        else:
            print("⚠️  FirebaseManager utilise Firebase")

    except Exception as e:
        print(f"❌ ERREUR: {e}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    debug_firebasemanager()
