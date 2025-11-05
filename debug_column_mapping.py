#!/usr/bin/env python3
"""
Debug approfondi du mapping des colonnes dans _populate_list()
"""


def debug_column_mapping():
    print("🔍 DEBUG MAPPING COLONNES")
    print("=" * 50)

    import sys

    sys.path.insert(0, ".")

    # Importer la classe SQLiteAdapter
    from main_app import safe_get_column

    # Simuler exactement ce que fait _populate_list()
    try:
        # Créer l'adapter comme dans l'application
        exec(open("main_app.py").read())

        locals_dict = locals()
        if "SQLiteAdapter" in locals_dict:
            sqlite_adapter = locals_dict["SQLiteAdapter"]()

            # Récupérer les données exactement comme _populate_list()
            rows, headers = sqlite_adapter.get_all_envois()

            print("📋 Headers reçus de get_all_envois():")
            for i, h in enumerate(headers):
                print(f"   {i}: '{h}'")

            # Créer l'index exactement comme _populate_list()
            def _idx(headers):
                return {header: i for i, header in enumerate(headers)}

            idx = _idx(headers)

            print("\n📋 Index mapping créé:")
            for key, value in idx.items():
                print(f"   '{key}' -> colonne {value}")

            # Vérifier les clés recherchées par notre correction
            keys_needed = ["statut", "commentaire_recp"]

            print("\n🔍 Vérification des clés nécessaires:")
            for key in keys_needed:
                if key in idx:
                    print(f"   ✅ '{key}' trouvé à l'index {idx[key]}")
                else:
                    print(f"   ❌ '{key}' NON TROUVÉ!")
                    # Chercher des variantes
                    similar_keys = [
                        k
                        for k in idx.keys()
                        if key.lower() in k.lower() or k.lower() in key.lower()
                    ]
                    if similar_keys:
                        print(f"      Variantes possibles: {similar_keys}")

            # Tester avec un envoi réel
            if rows:
                print("\n🧪 TEST AVEC LE PREMIER ENVOI:")
                r = rows[0]

                print(f"   Données de la ligne: {r[:5]}...")  # Premières colonnes

                # Tester safe_get_column comme dans notre correction
                saved_status = safe_get_column(r, idx, "statut", "")
                commentaire_resolution = safe_get_column(r, idx, "commentaire_recp", "")

                print(f"   safe_get_column(r, idx, 'statut', ''): '{saved_status}'")
                print(
                    f"   safe_get_column(r, idx, 'commentaire_recp', ''): '{commentaire_resolution}'"
                )

                # Vérifier si notre logique de détection fonctionne
                if commentaire_resolution and commentaire_resolution.strip():
                    print(
                        "   ✅ RÉSOLUTION DÉTECTÉE - Devrait utiliser statut sauvegardé"
                    )
                else:
                    print("   ⚠️ PAS DE RÉSOLUTION - Utilisera calcul automatique")

    except Exception as e:
        print(f"❌ ERREUR: {e}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    debug_column_mapping()
