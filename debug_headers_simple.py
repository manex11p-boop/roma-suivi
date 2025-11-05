#!/usr/bin/env python3
"""
Debug simple du mapping des colonnes
"""


def debug_headers_simple():
    print("🔍 DEBUG HEADERS SIMPLE")
    print("=" * 40)

    import sys

    sys.path.insert(0, ".")

    # Importer directement depuis les modules
    from src.data.local_repository import LocalRepository

    try:
        # Test avec LocalRepository directement
        repo = LocalRepository()
        envois = repo.get_all_envois()

        if envois:
            print(f"✅ LocalRepository: {len(envois)} envois trouvés")

            # Regarder les clés du premier envoi
            first_envoi = envois[0]
            print("\n📋 Clés du premier envoi:")
            for key in first_envoi.keys():
                value = str(first_envoi[key])[:30]  # Limiter la longueur
                print(f"   '{key}': '{value}...'")

            # Vérifier les clés critiques
            critical_keys = ["statut", "commentaire_recp", "commentaire_recep"]

            print("\n🔍 Clés critiques:")
            for key in critical_keys:
                if key in first_envoi:
                    value = first_envoi[key]
                    print(f"   ✅ '{key}': '{value}'")
                else:
                    print(f"   ❌ '{key}': NON TROUVÉ")

        # Test avec SQLiteAdapter
        print("\n🔧 TEST AVEC SQLITEADAPTER:")

        # Créer l'adapter manuellement (éviter exec)
        class TestSQLiteAdapter:
            def __init__(self):
                self.repo = LocalRepository()

            def get_all_envois(self):
                headers = [
                    "ID",
                    "Type",
                    "Référence",
                    "Description",
                    "Expéditeur",
                    "Destinataire",
                    "Adresse",
                    "Date d'envoi",
                    "Statut",
                    "Qté prévue",
                    "Qté reçue",
                    "Écart",
                    "Délai (calculé)",
                    "Réceptionnaire",
                    "Date de réception",
                    "Commentaire réception",
                    "État réception",
                    "Date prévue",
                    "Poids (kg)",
                    "Transporteur",
                    "Mode",
                    "Coût transport",
                ]

                rows = []
                envois = self.repo.get_all_envois()

                for envoi in envois[:2]:  # Limiter à 2 envois pour le debug
                    row = [
                        envoi.get("id", ""),
                        envoi.get("type_envoi", ""),
                        envoi.get("reference", ""),
                        envoi.get("description", ""),
                        envoi.get("expediteur", ""),
                        envoi.get("destinataire", ""),
                        envoi.get("adresse", ""),
                        envoi.get("date_envoi", ""),
                        envoi.get("statut", ""),
                        envoi.get("qte_prevue", ""),
                        envoi.get("qte_recue", ""),
                        envoi.get("ecart", ""),
                        "",  # Délai calculé
                        envoi.get("receptionnaire", ""),
                        envoi.get("date_reception", ""),
                        envoi.get("commentaire_recp", ""),  # ✅ Clé critique
                        envoi.get("etat_reception", ""),
                        envoi.get("date_prevue", ""),
                        envoi.get("poids_kg", ""),
                        envoi.get("transporteur", ""),
                        envoi.get("mode_transport", ""),
                        envoi.get("cout_transport", ""),
                    ]
                    rows.append(row)

                return rows, headers

        adapter = TestSQLiteAdapter()
        rows, headers = adapter.get_all_envois()

        print(f"   Headers SQLiteAdapter: {len(headers)} colonnes")

        # Créer l'index comme _populate_list()
        idx = {header: i for i, header in enumerate(headers)}

        print("\n📋 Index mapping:")
        print(f"   'Statut' -> {idx.get('Statut', 'NON TROUVÉ')}")
        print(
            f"   'Commentaire réception' -> {idx.get('Commentaire réception', 'NON TROUVÉ')}"
        )

        # Simuler safe_get_column
        def safe_get_column(row, idx, col_name, default=""):
            try:
                if col_name in idx and idx[col_name] < len(row):
                    return row[idx[col_name]]
                return default
            except:
                return default

        # Tester avec le premier envoi
        if rows:
            r = rows[0]
            print("\n🧪 TEST AVEC PREMIER ENVOI:")

            # Tester les deux variantes possibles
            statut1 = safe_get_column(r, idx, "Statut", "")
            statut2 = safe_get_column(r, idx, "statut", "")
            comment1 = safe_get_column(r, idx, "Commentaire réception", "")
            comment2 = safe_get_column(r, idx, "commentaire_recp", "")

            print(f"   safe_get_column(r, idx, 'Statut'): '{statut1}'")
            print(f"   safe_get_column(r, idx, 'statut'): '{statut2}'")
            print(f"   safe_get_column(r, idx, 'Commentaire réception'): '{comment1}'")
            print(f"   safe_get_column(r, idx, 'commentaire_recp'): '{comment2}'")

            # Identifier le bon nom
            real_status = statut1 or statut2
            real_comment = comment1 or comment2

            print("\n🎯 RÉSULTAT:")
            print(f"   Statut réel: '{real_status}'")
            print(f"   Commentaire réel: '{real_comment}'")

            if real_comment and real_comment.strip():
                print(f"   ✅ RÉSOLUTION DÉTECTÉE - Devrait utiliser '{real_status}'")
            else:
                print("   ⚠️ PAS DE COMMENTAIRE - Utilisera calcul auto")

    except Exception as e:
        print(f"❌ ERREUR: {e}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    debug_headers_simple()
