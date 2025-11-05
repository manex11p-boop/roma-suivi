#!/usr/bin/env python3
"""
Diagnostic complet pour identifier le véritable problème de commentaire_recep
"""
import sqlite3


def diagnostic_complet():
    print("🔍 DIAGNOSTIC COMPLET DU PROBLÈME commentaire_recep")
    print("=" * 70)

    # 1. Vérification des colonnes existantes
    print("\n1. COLONNES DANS LA BASE DE DONNÉES:")
    try:
        conn = sqlite3.connect("datastore.sqlite")
        cursor = conn.execute("PRAGMA table_info(envois)")
        columns = cursor.fetchall()

        commentaire_cols = []
        for col in columns:
            col_id, col_name, col_type, not_null, default_val, pk = col
            if "commentaire" in col_name.lower():
                commentaire_cols.append((col_name, col_type))
                print(f"   ✓ {col_name} ({col_type})")

        conn.close()

        if not commentaire_cols:
            print("   ❌ AUCUNE colonne commentaire trouvée!")
            return False

    except Exception as e:
        print(f"   ❌ Erreur accès DB: {e}")
        return False

    # 2. Test direct de requête UPDATE
    print("\n2. TEST DIRECT DES REQUÊTES UPDATE:")
    for col_name, col_type in commentaire_cols:
        try:
            conn = sqlite3.connect("datastore.sqlite")
            # Test d'une requête UPDATE similaire à celle de l'application
            query = f"UPDATE envois SET {col_name} = ? WHERE id = ?"
            cursor = conn.execute(query, ["TEST", "999"])
            print(f"   ✅ {col_name}: Requête UPDATE fonctionne")
            conn.close()
        except Exception as e:
            print(f"   ❌ {col_name}: ERREUR - {e}")

    # 3. Test du payload exact de l'application
    print("\n3. SIMULATION DU PAYLOAD APPLICATION:")
    payload_tests = [
        {"commentaire_recep": "test1"},
        {"commentaire_recp": "test2"},
        {"commentaire_reception": "test3"},
    ]

    for i, payload in enumerate(payload_tests, 1):
        print(f"   Test {i}: {list(payload.keys())[0]}")
        try:
            conn = sqlite3.connect("datastore.sqlite")

            # Simuler la requête de LocalRepository
            set_clauses = [f"{key} = :{key}" for key in payload.keys()]
            query = f"UPDATE envois SET {', '.join(set_clauses)} WHERE id = :id"

            params = dict(payload)
            params["id"] = "999"  # ID inexistant pour le test

            cursor = conn.execute(query, params)
            print("       ✅ Requête réussie (même avec ID inexistant)")
            conn.close()

        except Exception as e:
            print(f"       ❌ ERREUR: {e}")
            if "no such column" in str(e):
                print("       🎯 CETTE COLONNE CAUSE L'ERREUR DE L'APPLICATION!")

    # 4. Vérification du code actuel de main_app.py
    print("\n4. VERIFICATION DU CODE ACTUEL:")
    try:
        with open("main_app.py", "r", encoding="utf-8") as f:
            content = f.read()

        # Rechercher le payload de résolution
        lines = content.split("\n")
        payload_found = False
        for i, line in enumerate(lines):
            if "resolution_payload" in line and "{" in line:
                payload_found = True
                print(f"   Ligne {i+1}: {line.strip()}")
                # Lire les lignes suivantes du payload
                for j in range(1, 10):
                    if i + j < len(lines):
                        next_line = lines[i + j].strip()
                        print(f"   Ligne {i+j+1}: {next_line}")
                        if "commentaire" in next_line:
                            if "commentaire_recep" in next_line:
                                print(
                                    "       🎯 PAYLOAD UTILISE: commentaire_recep (avec e)"
                                )
                            elif "commentaire_recp" in next_line:
                                print(
                                    "       🎯 PAYLOAD UTILISE: commentaire_recp (sans e)"
                                )
                        if "}" in next_line:
                            break
                break

        if not payload_found:
            print("   ❌ Payload resolution_payload non trouvé dans le code")

    except Exception as e:
        print(f"   ❌ Erreur lecture main_app.py: {e}")

    print(f"\n{'='*70}")
    print(
        "CONCLUSION: Vérifiez les résultats ci-dessus pour identifier le problème exact."
    )


if __name__ == "__main__":
    diagnostic_complet()
