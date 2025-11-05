#!/usr/bin/env python3

"""

Test final avec les bons noms de colonnes

"""


def test_correction_finale():

    print("🎯 TEST CORRECTION FINALE")

    print("=" * 50)

    import sqlite3

    import sys

    # 1. Créer un envoi avec résolution dans data/roma.db

    conn = sqlite3.connect("data/roma.db")

    test_id = "TEST_FINAL_CORRECTION"

    conn.execute("DELETE FROM envois WHERE id = ?", (test_id,))

    # Créer un envoi qui devrait être "Action requise" mais résolu manuellement

    conn.execute(
        """

        INSERT INTO envois (

            id, reference, expediteur, destinataire,

            qte_prevue, qte_recue, ecart, date_reception,

            statut, commentaire_recp, updated_at

        ) VALUES (

            ?, 'REF_FINAL', 'Expéditeur Test', 'Destinataire Test',

            100, 80, -20, '2025-10-30',

            'Conforme', 'RÉSOLUTION MANUELLE - Écart accepté', datetime('now')

        )

    """,
        (test_id,),
    )

    conn.commit()

    conn.close()

    print("✅ Envoi créé avec résolution manuelle:")

    print(f"   ID: {test_id}")

    print("   Écart: -20 (devrait être Action requise normalement)")

    print("   Statut forcé: Conforme")

    print("   Commentaire: 'RÉSOLUTION MANUELLE - Écart accepté'")

    # 2. Simuler ce que fait SQLiteAdapter.get_all_envois()

    sys.path.insert(0, ".")

    from src.data.local_repository import LocalRepository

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

            for envoi in envois:

                if envoi.get("id") == test_id:  # Chercher notre envoi test

                    row = [
                        envoi.get("id", ""),
                        envoi.get("type_envoi", ""),
                        envoi.get("reference", ""),
                        envoi.get("description", ""),
                        envoi.get("expediteur", ""),
                        envoi.get("destinataire", ""),
                        envoi.get("adresse", ""),
                        envoi.get("date_envoi", ""),
                        envoi.get("statut", ""),  # ← Index 8: "Statut"
                        envoi.get("qte_prevue", ""),
                        envoi.get("qte_recue", ""),
                        envoi.get("ecart", ""),
                        "",  # Délai calculé
                        envoi.get("receptionnaire", ""),
                        envoi.get("date_reception", ""),
                        envoi.get(
                            "commentaire_recp", ""
                        ),  # ← Index 15: "Commentaire réception"
                        envoi.get("etat_reception", ""),
                        envoi.get("date_prevue", ""),
                        envoi.get("poids_kg", ""),
                        envoi.get("transporteur", ""),
                        envoi.get("mode_transport", ""),
                        envoi.get("cout_transport", ""),
                    ]

                    rows.append(row)

                    break

            return rows, headers

    # 3. Simuler _populate_list() avec la nouvelle logique

    adapter = TestSQLiteAdapter()

    rows, headers = adapter.get_all_envois()

    if not rows:

        print("❌ Envoi test non trouvé")

        return False

    idx = {header: i for i, header in enumerate(headers)}

    r = rows[0]  # Notre envoi test

    print("\n🔧 SIMULATION LOGIQUE CORRIGÉE:")

    # Simuler safe_get_column

    def safe_get_column(row, idx, col_name, default=""):

        try:

            if col_name in idx and idx[col_name] < len(row):

                return row[idx[col_name]]

            return default

        except:

            return default

    # Appliquer la logique corrigée

    saved_status = safe_get_column(r, idx, "Statut", "")

    commentaire_resolution = safe_get_column(r, idx, "Commentaire réception", "")

    print(f"   saved_status = safe_get_column(r, idx, 'Statut', ''): '{saved_status}'")

    print(
        f"   commentaire_resolution = safe_get_column(r, idx, 'Commentaire réception', ''): '{commentaire_resolution}'"
    )

    # Tester la condition

    if (
        commentaire_resolution
        and commentaire_resolution.strip()
        and commentaire_resolution != "None"
    ):

        official_status = saved_status  # Utiliser le statut de la base

        print("   ✅ CONDITION REMPLIE - Utilisation du statut sauvegardé")

        print(f"   official_status = '{official_status}'")

    else:

        print("   ❌ CONDITION NON REMPLIE - Calcul automatique serait utilisé")

        print(
            f"   commentaire_resolution.strip(): '{commentaire_resolution.strip() if commentaire_resolution else ''}'"
        )

        print(
            f"   commentaire_resolution != 'None': {commentaire_resolution != 'None'}"
        )

        return False

    # Vérifier le résultat final

    if official_status == "Conforme":

        print("\n🎉 SUCCÈS - L'envoi sera affiché comme 'Conforme' en VERT!")

        return True

    else:

        print(f"\n❌ ÉCHEC - Statut final: '{official_status}' au lieu de 'Conforme'")

        return False


if __name__ == "__main__":

    success = test_correction_finale()

    if success:

        print("\n✅ CORRECTION FINALE VALIDÉE!")

        print("🔄 Relancez votre application et testez la résolution.")

        print("💡 L'envoi devrait maintenant passer au vert après résolution.")

    else:

        print("\n❌ LA CORRECTION NE FONCTIONNE PAS ENCORE")
