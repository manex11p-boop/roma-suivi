#!/usr/bin/env python3

"""

Test final : Vérification que les nouveaux envois obtiennent "En attente"

au lieu de "Action requise" après correction des headers SQLiteAdapter.

"""

import sys


sys.path.append(".")


def test_new_envoi_status():
    """Test que les nouveaux envois obtiennent le statut 'En attente'"""

    # Utilisation directe comme dans l'application

    from main_app import MainWindow

    # Simuler données d'un nouvel envoi (sans réception)

    print("[INFO] Simulation d'un nouvel envoi via SQLiteAdapter")

    # Créer instance MainWindow pour accéder à _data_layer

    app_instance = MainWindow()

    # Récupérer les données existantes pour comprendre la structure

    headers, envois = app_instance._data_layer.get_all_envois()

    print(f"[DEBUG] Headers reçus: {headers}")

    # Vérifier le mapping des index

    idx = app_instance._idx(headers)

    print("[DEBUG] Index mapping après correction:")

    print(f"  - qprev (quantité prévue): {idx['qprev']}")

    print(f"  - qrec (quantité reçue): {idx['qrec']}")

    print(f"  - statut: {idx['statut']}")

    # Simuler un envoi nouveau : quantité prévue > 0, quantité reçue = 0

    envoi_test = [None] * len(headers)

    envoi_test[idx["qprev"]] = 50  # Quantité prévue

    envoi_test[idx["qrec"]] = 0  # Quantité reçue (nouveau)

    envoi_test[idx["statut"]] = ""  # Statut vide

    print("[DEBUG] Envoi test simulé:")

    print(f"  - Position {idx['qprev']} (qprev): {envoi_test[idx['qprev']]}")

    print(f"  - Position {idx['qrec']} (qrec): {envoi_test[idx['qrec']]}")

    # Calculer le statut avec la logique corrigée

    status_calculé = app_instance._calculate_official_status(envoi_test, headers)

    print(f"[RESULT] Statut calculé: '{status_calculé}'")

    # Vérification

    if status_calculé == "En attente":

        print("✅ SUCCESS: Nouvel envoi obtient 'En attente'")

        return True

    else:

        print(f"❌ FAILED: Attendu 'En attente', obtenu '{status_calculé}'")

        return False


if __name__ == "__main__":

    print("🔧 Test final de correction du statut pour nouveaux envois")

    print("=" * 60)

    success = test_new_envoi_status()

    print("=" * 60)

    if success:

        print("🎉 CORRECTION RÉUSSIE ! Les nouveaux envois obtiennent 'En attente'")

    else:

        print("⚠️  PROBLÈME PERSISTANT - Diagnostic supplémentaire requis")
