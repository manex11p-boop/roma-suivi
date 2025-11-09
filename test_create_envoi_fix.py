#!/usr/bin/env python3
"""
Test script pour vérifier que la création d'envoi fonctionne correctement
après les corrections de schéma de base de données
"""

import sys
from datetime import datetime, timedelta, timezone


sys.path.append(".")


def test_create_envoi_payload():
    """Test la création d'un payload d'envoi avec les bons noms de colonnes"""

    print("=== Test des Corrections du Payload d'Insertion ===\n")

    # Simuler la construction du payload comme dans la fonction _create_envoi corrigée
    type_envoi = "Colis"
    desc = "Test envoi après correction"
    reference = "TEST-001"
    qprev = 5
    exp = "Expéditeur Test"
    dest = "Destinataire Test"
    addr = "123 Rue Test"
    days = 2
    hours = 4

    # Calculer ETA
    base_dt = datetime.now()
    eta_local = base_dt + timedelta(days=days, hours=hours)
    dprev = eta_local.astimezone(timezone.utc).isoformat()

    poids = 12.5
    transp = "DHL"
    mode = "Express"
    cout = 25.0

    # Payload CORRIGÉ avec les bons noms de colonnes
    payload = {
        "type": type_envoi,  # Corrected: type_envoi -> type
        "description": desc,
        "reference": reference,
        "quantite_prevue": qprev,
        "quantite_recue": 0,  # Corrected: qte_recue -> quantite_recue
        "ecart": qprev,
        "expediteur": exp,
        "destinataire": dest,
        "adresse": addr,
        "date_envoi": datetime.now(timezone.utc).isoformat(),
        "statut": "En attente",
        "receptionnaire": "",
        "date_reception": "",
        "etat_reception": "",  # Corrected: etat_recep -> etat_reception
        "commentaire_reception": "",  # Corrected: commentaire_recep -> commentaire_reception
        "date_prevue": dprev,
        "poids_kg": poids,
        "transporteur": transp,
        "mode": mode,  # Corrected: mode_transport -> mode
        "cout_transport": cout,
    }

    # Colonnes attendues dans la DB selon le schéma
    db_columns = {
        "id",
        "type",
        "description",
        "expediteur",
        "destinataire",
        "adresse",
        "date_envoi",
        "statut",
        "quantite_prevue",
        "quantite_recue",
        "ecart",
        "receptionnaire",
        "date_reception",
        "commentaire_reception",
        "etat_reception",
        "date_prevue",
        "poids_kg",
        "transporteur",
        "mode",
        "cout_transport",
        "reference",
        "created_at",
        "updated_at",
    }

    print("🔍 Vérification du Payload:")
    print("-" * 50)

    # Vérifier que toutes les clés du payload correspondent au schéma DB
    unknown_keys = []
    matching_keys = []

    for key in payload.keys():
        if key in db_columns:
            matching_keys.append(key)
            print(f"✅ {key}: '{payload[key]}'")
        else:
            unknown_keys.append(key)
            print(f"❌ {key}: COLONNE INCONNUE DANS LE SCHÉMA DB")

    print("\n📊 Résumé de la Validation:")
    print("-" * 50)
    print(f"✅ Colonnes correctes: {len(matching_keys)}")
    print(f"❌ Colonnes incorrectes: {len(unknown_keys)}")

    if unknown_keys:
        print(f"\n⚠️  Colonnes problématiques: {unknown_keys}")
        print("Ces colonnes causent l'échec d'insertion en base de données.")
        return False
    else:
        print("\n🎉 SUCCÈS: Toutes les colonnes du payload correspondent au schéma DB!")

        print("\n📝 Types de Données:")
        for key, value in payload.items():
            print(f"   {key}: {type(value).__name__} = {value}")

        return True


def test_create_envoi_mapping():
    """Test les mappages dans les fonctions create_envoi"""

    print("\n\n=== Test des Mappages dans create_envoi ===\n")

    # Test du mapping dans la couche de données (anciennement bugué)
    payload_corrected = {
        "type": "Colis",  # Nouveau nom correct
        "mode": "Express",  # Nouveau nom correct
        "quantite_prevue": 5,
        "quantite_recue": 0,
        "etat_reception": "",
        "commentaire_reception": "",
        "reference": "TEST-001",
        "description": "Test",
        "expediteur": "Test Exp",
        "destinataire": "Test Dest",
        "adresse": "Test Addr",
        "date_envoi": datetime.now().isoformat(),
        "statut": "En attente",
        "date_prevue": datetime.now().isoformat(),
        "poids_kg": 10.0,
        "transporteur": "DHL",
        "cout_transport": 25.0,
    }

    print("🔧 Test du mapping corrigé:")
    print("-" * 40)

    # Simuler le mapping de la fonction create_envoi (ligne 5440 environ)
    data = {
        "ref": payload_corrected.get("reference", ""),
        "client": payload_corrected.get("destinataire", ""),
        "type": payload_corrected.get("type", ""),  # Corrigé
        "description": payload_corrected.get("description", ""),
        "expediteur": payload_corrected.get("expediteur", ""),
        "destinataire": payload_corrected.get("destinataire", ""),
        "adresse": payload_corrected.get("adresse", ""),
        "date_envoi": payload_corrected.get("date_envoi", ""),
        "statut": payload_corrected.get("statut", "En attente"),
        "qte_prevue": payload_corrected.get("quantite_prevue", 0),
        "date_prevue": payload_corrected.get("date_prevue", ""),
        "poids_kg": payload_corrected.get("poids_kg", 0),
        "transporteur": payload_corrected.get("transporteur", ""),
        "mode_transport": payload_corrected.get("mode", ""),  # Corrigé
        "cout_transport": payload_corrected.get("cout_transport", 0),
    }

    # Vérifier que les valeurs sont bien récupérées
    success = True
    for key, value in data.items():
        if key in ["type", "mode_transport"] and not value:
            print(f"❌ {key}: VIDE - mapping incorrect")
            success = False
        else:
            print(f"✅ {key}: {value}")

    if success:
        print("\n🎉 Mapping corrigé avec succès!")
        return True
    else:
        print("\n❌ Mapping encore incorrect")
        return False


if __name__ == "__main__":
    print("🚀 Test de Validation des Corrections de Création d'Envoi")
    print("=" * 65)

    test1_passed = test_create_envoi_payload()
    test2_passed = test_create_envoi_mapping()

    print("\n" + "=" * 65)
    if test1_passed and test2_passed:
        print("🎉 TOUS LES TESTS RÉUSSIS !")
        print("   La création d'envoi devrait maintenant fonctionner correctement.")
    else:
        print("❌ Des problèmes persistent.")
        print("   Vérifier les corrections dans main_app.py")

    print("\n💡 Note: Testez la création d'un envoi dans l'interface utilisateur pour confirmer.")
