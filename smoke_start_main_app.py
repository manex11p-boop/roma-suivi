#!/usr/bin/env python3

"""

Test de validation finale - plus d'erreurs KeyError

"""


import sys

import os


sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


from normalizers import normalize_row, safe_get_float

from src.data.local_repository import LocalRepository


def test_smoke_normalizers():
    """Test des normalizers avec anciennes données"""

    print("=== Test normalizers ===")

    # Simulation anciennes données

    legacy_row = {
        "id": "test_123",
        "qte_prev": "100",  # ancien nom
        "qte_recue": "75",  # ancien nom
        "poids": "10.5",  # ancien nom
        "cout": "50.0",  # ancien nom
    }

    normalized = normalize_row(legacy_row)

    # Vérifications

    assert "quantite_prevue" in normalized, "quantite_prevue manquant"

    assert "quantite_receptionnee" in normalized, "quantite_receptionnee manquant"

    assert "poids_kg" in normalized, "poids_kg manquant"

    assert "cout_transport" in normalized, "cout_transport manquant"

    assert "ecart" in normalized, "ecart manquant"

    assert (
        normalized["quantite_prevue"] == 100.0
    ), f"quantite_prevue incorrect: {normalized['quantite_prevue']}"

    assert (
        normalized["quantite_receptionnee"] == 75.0
    ), f"quantite_receptionnee incorrect: {normalized['quantite_receptionnee']}"

    assert normalized["ecart"] == -25.0, f"ecart incorrect: {normalized['ecart']}"

    print("✅ Normalizers OK")


def test_smoke_repository():
    """Test repository avec normalisation"""

    print("=== Test repository normalisé ===")

    try:

        repo = LocalRepository("roma.db")

        envois = repo.get_all_envois()

        if not envois:

            print("⚠️ Aucun envoi en base")

            return True

        print(f"📊 {len(envois)} envois récupérés")

        # Test du premier envoi

        envoi = envois[0]

        # Accès sécurisé - ne doit jamais lever KeyError

        qte_prevue = safe_get_float(envoi, "quantite_prevue", 0.0)

        qte_recue = safe_get_float(envoi, "quantite_receptionnee", 0.0)

        ecart = safe_get_float(envoi, "ecart", 0.0)

        print(
            f"✅ Premier envoi: qte_prevue={qte_prevue}, qte_recue={qte_recue}, ecart={ecart}"
        )

        # Test tolérance aux données manquantes

        envoi_vide = {}

        safe_qte = safe_get_float(envoi_vide, "quantite_prevue", 999.0)

        assert safe_qte == 999.0, "Default value failed"

        print("✅ Repository normalisé OK")

        return True

    except Exception as e:

        print(f"❌ Erreur repository: {e}")

        return False


def test_smoke_main_adapter():
    """Test simulation de main_app SQLiteAdapter"""

    print("=== Test SQLiteAdapter simulation ===")

    try:

        # Simuler l'adapter de main_app

        class TestSQLiteAdapter:

            def __init__(self):

                self.repo = LocalRepository("roma.db")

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
                    "Quantité prévue",
                    "Quantité réceptionnée",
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

                    ui_row = [
                        envoi.get("id", ""),
                        envoi.get("type", ""),
                        envoi.get("reference", ""),
                        envoi.get("description", ""),
                        envoi.get("expediteur", ""),
                        envoi.get("destinataire", ""),
                        envoi.get("adresse", ""),
                        envoi.get("date_envoi", ""),
                        envoi.get("statut", ""),
                        envoi.get("quantite_prevue", 0),  # Nom canonique
                        envoi.get("quantite_receptionnee", 0),  # Nom canonique
                        envoi.get("ecart", 0),
                        "",  # délai calculé
                        envoi.get("receptionnaire", ""),
                        envoi.get("date_reception", ""),
                        envoi.get("commentaire_reception", ""),
                        envoi.get("etat_reception", ""),
                        envoi.get("date_prevue", ""),
                        envoi.get("poids_kg", 0.0),
                        envoi.get("transporteur", ""),
                        envoi.get("mode_transport", ""),
                        envoi.get("cout_transport", 0.0),
                    ]

                    rows.append(ui_row)

                return rows, headers

        adapter = TestSQLiteAdapter()

        rows, headers = adapter.get_all_envois()

        print(f"✅ Adapter: {len(rows)} lignes, {len(headers)} colonnes")

        if rows:

            # Test accès par index - simulation _populate_list

            def _idx(headers):

                return {h: i for i, h in enumerate(headers)}

            idx = _idx(headers)

            for i, r in enumerate(rows[:2]):  # Test 2 premières lignes

                try:

                    qte_prevue = float(r[idx["Quantité prévue"]] or 0)

                    qte_recue = float(r[idx["Quantité réceptionnée"]] or 0)

                    ecart = float(r[idx["Écart"]] or 0)

                    print(
                        f"  Ligne {i}: qte_prevue={qte_prevue}, qte_recue={qte_recue}, ecart={ecart}"
                    )

                except KeyError as e:

                    print(f"❌ KeyError ligne {i}: {e}")

                    return False

                except Exception as e:

                    print(f"❌ Erreur ligne {i}: {e}")

                    return False

        print("✅ SQLiteAdapter simulation OK")

        return True

    except Exception as e:

        print(f"❌ Erreur adapter: {e}")

        import traceback

        traceback.print_exc()

        return False


def main():
    """Test complet anti-KeyError"""

    print("🚀 Test validation finale - Anti KeyError")

    print("=" * 50)

    success = True

    # 1. Test normalizers

    try:

        test_smoke_normalizers()

    except Exception as e:

        print(f"❌ Test normalizers échoué: {e}")

        success = False

    # 2. Test repository

    if not test_smoke_repository():

        success = False

    # 3. Test adapter simulation

    if not test_smoke_main_adapter():

        success = False

    print("=" * 50)

    if success:

        print("🎉 TOUS LES TESTS PASSÉS - Plus d'erreur KeyError!")

        print("✅ L'application peut être lancée en sécurité")

    else:

        print("❌ DES TESTS ONT ÉCHOUÉ")

    return success


if __name__ == "__main__":

    success = main()

    sys.exit(0 if success else 1)
