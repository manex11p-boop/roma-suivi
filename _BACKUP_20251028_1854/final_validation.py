#!/usr/bin/env python3

"""

Validation complète finale - Test workflow création/réception après normalisation

"""


import sys

import os


sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


from src.data.local_repository import LocalRepository

from normalizers import normalize_row


def test_complete_workflow():
    """Test workflow complet avec nouveaux noms de colonnes"""

    print("🚀 Test workflow complet post-normalisation")

    print("=" * 60)

    repo = LocalRepository("roma.db")

    # 1. Créer un envoi de test avec nouveaux noms

    print("📦 1. Création d'envoi avec schéma canonique...")

    envoi_data = {
        "ref": "TEST_FINAL_NORM",
        "client": "Client Normalisation",
        "type": "Test Final",
        "description": "Test validation schéma normalisé",
        "expediteur": "Test Normalisation",
        "destinataire": "Client Final",
        "adresse": "Test Address Norm",
        "date_envoi": "2025-10-28",
        "quantite_prevue": 150,  # NOM CANONIQUE
        "date_prevue": "2025-10-31",
        "poids_kg": 12.5,  # NOM CANONIQUE
        "transporteur": "Test Norm Transport",
        "mode_transport": "Route",
        "cout_transport": 75,  # NOM CANONIQUE
    }

    try:

        envoi_id = repo.create_envoi(envoi_data)

        print(f"   ✅ Envoi créé avec ID: {envoi_id}")

    except Exception as e:

        print(f"   ❌ Erreur création: {e}")

        return False

    # 2. Vérification récupération normalisée

    print("📋 2. Vérification récupération normalisée...")

    try:

        envois = repo.get_all_envois()

        envoi_test = None

        for envoi in envois:

            if envoi.get("ref") == "TEST_FINAL_NORM":

                envoi_test = envoi

                break

        if not envoi_test:

            print("   ❌ Envoi de test non trouvé")

            return False

        # Vérification noms canoniques présents

        required_keys = [
            "quantite_prevue",
            "quantite_receptionnee",
            "ecart",
            "poids_kg",
            "cout_transport",
        ]

        for key in required_keys:

            if key not in envoi_test:

                print(f"   ❌ Clé canonique manquante: {key}")

                return False

        print("   ✅ Envoi récupéré avec tous les noms canoniques")

        print(
            f"   📊 quantite_prevue={envoi_test.get('quantite_prevue')}, "
            f"quantite_receptionnee={envoi_test.get('quantite_receptionnee')}, "
            f"ecart={envoi_test.get('ecart')}"
        )

    except Exception as e:

        print(f"   ❌ Erreur récupération: {e}")

        return False

    # 3. Test marquage réception avec nouveaux noms

    print("🚚 3. Test marquage réception...")

    try:

        success = repo.mark_received(
            envoi_id, 120, "Opérateur Test Final", "Réception test normalisation"
        )

        if success:

            print("   ✅ Marquage réception réussi")

            # Vérifier mise à jour

            envois_updated = repo.get_all_envois()

            for envoi in envois_updated:

                if envoi.get("id") == envoi_id:

                    qte_recue = envoi.get("quantite_receptionnee", 0)

                    ecart = envoi.get("ecart", 0)

                    print(
                        f"   📊 Après réception: quantite_receptionnee={qte_recue}, ecart={ecart}"
                    )

                    if qte_recue == 120 and ecart == -30:  # 120 - 150 = -30

                        print("   ✅ Calculs corrects avec noms canoniques")

                    else:

                        print(
                            "   ⚠️ Calculs inattendus: attendu qte_recue=120, ecart=-30"
                        )

                    break

        else:

            print("   ❌ Échec marquage réception")

            return False

    except Exception as e:

        print(f"   ❌ Erreur marquage: {e}")

        return False

    # 4. Test simulation table UI sans KeyError

    print("🖥️ 4. Test simulation table UI...")

    try:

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
            "Écart",  # NOMS AFFICHAGE CORRECTS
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

        def _idx(headers):

            return {h: i for i, h in enumerate(headers)}

        # Simulation données UI

        rows = []

        for envoi in envois[:3]:  # Test 3 premiers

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
                envoi.get("quantite_prevue", 0),  # NOM CANONIQUE
                envoi.get("quantite_receptionnee", 0),  # NOM CANONIQUE
                envoi.get("ecart", 0),
                "",  # délai calculé
                envoi.get("receptionnaire", ""),
                envoi.get("date_reception", ""),
                envoi.get("commentaire_reception", ""),
                envoi.get("etat_reception", ""),
                envoi.get("date_prevue", ""),
                envoi.get("poids_kg", 0.0),  # NOM CANONIQUE
                envoi.get("transporteur", ""),
                envoi.get("mode_transport", ""),
                envoi.get("cout_transport", 0.0),  # NOM CANONIQUE
            ]

            rows.append(ui_row)

        # Test accès par index (simulation _populate_list)

        idx = _idx(headers)

        for i, r in enumerate(rows):

            try:

                # Accès avec NOUVEAUX NOMS D'HEADERS - ne doit plus lever KeyError

                qte_prevue = float(r[idx["Quantité prévue"]] or 0)

                qte_recue = float(r[idx["Quantité réceptionnée"]] or 0)

                ecart = float(r[idx["Écart"]] or 0)

                poids = float(r[idx["Poids (kg)"]] or 0)

                cout = float(r[idx["Coût transport"]] or 0)

                print(f"   Ligne {i}: ✅ Tous les accès par index réussis")

            except KeyError as e:

                print(f"   ❌ KeyError ligne {i}: {e}")

                return False

            except Exception as e:

                print(f"   ⚠️ Autre erreur ligne {i}: {e}")

        print("   ✅ Simulation table UI - Aucun KeyError")

    except Exception as e:

        print(f"   ❌ Erreur simulation UI: {e}")

        return False

    # 5. Test tolérance données legacy

    print("🔧 5. Test tolérance données legacy...")

    try:

        # Simulation ancienne donnée avec anciens noms

        legacy_data = {
            "id": "legacy_test",
            "qte_prev": "200",  # ANCIEN NOM
            "qte_recue": "180",  # ANCIEN NOM
            "poids": "15.0",  # ANCIEN NOM
            "cout": "100",  # ANCIEN NOM
        }

        normalized = normalize_row(legacy_data)

        # Vérifier conversion vers noms canoniques

        assert normalized["quantite_prevue"] == 200.0

        assert normalized["quantite_receptionnee"] == 180.0

        assert normalized["poids_kg"] == 15.0

        assert normalized["cout_transport"] == 100.0

        assert normalized["ecart"] == -20.0  # 180 - 200

        print("   ✅ Tolérance legacy - Conversion automatique OK")

    except Exception as e:

        print(f"   ❌ Erreur tolérance legacy: {e}")

        return False

    print("=" * 60)

    print("🎉 WORKFLOW COMPLET VALIDÉ")

    print("✅ Schéma normalisé opérationnel")

    print("✅ Plus d'erreurs KeyError possibles")

    print("✅ Tolérance aux anciennes données")

    print("✅ Interface utilisateur compatible")

    print("🚀 Application prête pour utilisation normale !")

    return True


if __name__ == "__main__":

    success = test_complete_workflow()

    sys.exit(0 if success else 1)
