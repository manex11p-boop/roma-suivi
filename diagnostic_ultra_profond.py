#!/usr/bin/env python3
"""
Diagnostic ultra-profond pour tracer exactement d'où vient l'erreur commentaire_recep
"""
import sqlite3
import traceback
import sys


def trace_complete_error():
    print("🔍 DIAGNOSTIC ULTRA-PROFOND - TRACING COMPLET DE L'ERREUR")
    print("=" * 80)

    # 1. Vérifier TOUTES les bases de données possibles
    print("\n1. AUDIT DE TOUTES LES BASES DE DONNÉES:")
    databases = [
        "datastore.sqlite",
        "roma.db",
        "data.db",
        "suivi.db",
        "test_migration.db",
    ]

    for db_name in databases:
        try:
            conn = sqlite3.connect(db_name)
            cursor = conn.execute("PRAGMA table_info(envois)")
            columns = [row[1] for row in cursor.fetchall()]
            commentaire_cols = [col for col in columns if "commentaire" in col.lower()]

            print(f"\n   📁 {db_name}:")
            if commentaire_cols:
                for col in commentaire_cols:
                    print(f"      ✓ {col}")
            else:
                print("      ❌ Aucune colonne commentaire")

            conn.close()
        except Exception as e:
            print(f"      ❌ Erreur: {e}")

    # 2. Tester tous les patterns d'erreur possibles
    print("\n2. TEST DE TOUS LES PATTERNS D'ERREUR:")
    test_columns = [
        "commentaire_recep",  # avec e
        "commentaire_recp",  # sans e
        "commentaire_reception",  # long
        "comment_receipt",  # anglais
    ]

    for col_name in test_columns:
        try:
            conn = sqlite3.connect("datastore.sqlite")
            query = f"UPDATE envois SET {col_name} = ? WHERE id = ?"
            cursor = conn.execute(query, ["TEST_VALUE", "999"])
            print(f"   ✅ {col_name}: SUCCÈS")
            conn.close()
        except Exception as e:
            error_msg = str(e)
            print(f"   ❌ {col_name}: {error_msg}")
            if "no such column" in error_msg:
                print("       🎯 CETTE COLONNE CAUSE L'ERREUR EXACTE!")

    # 3. Simuler exactement le workflow de l'application
    print("\n3. SIMULATION DU WORKFLOW APPLICATION:")

    try:
        # Importer les modules de l'application
        sys.path.insert(0, ".")

        print("   📥 Import des modules...")
        try:

            print("      ✅ MainWindow importé")
        except Exception as e:
            print(f"      ❌ Erreur import MainWindow: {e}")

        try:
            from src.data.local_repository import LocalRepository

            print("      ✅ LocalRepository importé")
        except Exception as e:
            print(f"      ❌ Erreur import LocalRepository: {e}")

        # Test direct du LocalRepository
        print("   🔄 Test du LocalRepository...")
        try:
            repo = LocalRepository()

            # Simuler exactement ce que fait l'application
            test_payload = {
                "statut": "Conforme",
                "commentaire_recp": "Test de diagnostic",
            }

            print(f"      🎯 Test avec payload: {test_payload}")

            # Cette ligne devrait reproduire l'erreur exacte
            result = repo.update_envoi("1", test_payload)  # ID 1 de notre envoi test
            print(f"      ✅ LocalRepository.update_envoi: SUCCÈS - {result}")

        except Exception as e:
            print(f"      ❌ LocalRepository.update_envoi: ERREUR - {e}")
            print("      🔍 STACK TRACE COMPLÈTE:")
            traceback.print_exc()

            # Analyser l'erreur en détail
            if "no such column" in str(e):
                print("      🎯 ERREUR 'no such column' CONFIRMÉE!")
                # Extraire le nom de la colonne de l'erreur
                error_parts = str(e).split(":")
                if len(error_parts) > 1:
                    column_name = error_parts[-1].strip()
                    print(f"      📍 Colonne problématique: '{column_name}'")

    except Exception as e:
        print(f"   ❌ Erreur générale simulation: {e}")
        traceback.print_exc()

    # 4. Vérifier le code source en temps réel
    print("\n4. VÉRIFICATION DU CODE SOURCE:")
    try:
        with open("main_app.py", "r", encoding="utf-8") as f:
            content = f.read()

        lines = content.split("\n")

        # Chercher toutes les occurrences de commentaire
        commentaire_lines = []
        for i, line in enumerate(lines, 1):
            if "commentaire" in line.lower() and (
                "recep" in line or "reception" in line
            ):
                commentaire_lines.append((i, line.strip()))

        print("   📄 Toutes les lignes avec 'commentaire' dans main_app.py:")
        for line_num, line_content in commentaire_lines[
            :20
        ]:  # Limiter à 20 pour la lisibilité
            print(f"      {line_num:4d}: {line_content}")

    except Exception as e:
        print(f"   ❌ Erreur lecture main_app.py: {e}")

    print(f"\n{'='*80}")
    print("DIAGNOSTIC TERMINÉ - Analysez les résultats ci-dessus")


if __name__ == "__main__":
    trace_complete_error()
