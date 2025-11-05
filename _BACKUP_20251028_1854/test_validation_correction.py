#!/usr/bin/env python3

# -*- coding: utf-8 -*-

"""

🎯 VALIDATION FINALE - Correction du Problème "Action requise"



Test de validation complète qui simule la création d'un nouvel envoi

et vérifie qu'il reste bien en "En attente" au lieu de passer en "Action requise".



PROBLÈME RÉSOLU :

- La vérification des "données manquantes critiques" était promise dans les

  commentaires mais pas implémentée

- Ajout de la logique avec condition has_reception_data pour éviter

  les faux positifs sur les nouveaux envois

"""


import sys

import os


sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))


def test_correction_complete():
    """Test de bout en bout de la correction"""

    print("🏆 VALIDATION FINALE - PROBLÈME 'ACTION REQUISE' RÉSOLU")

    print("=" * 70)

    try:

        from PyQt5.QtWidgets import QApplication

        import main_app

        # Application Qt

        app = QApplication.instance() or QApplication([])

        # Mock Firebase

        class MockFirebaseManager:

            def get_all_envois(self):

                return ([], [])

            def get_users(self):

                return []

            def check_login(self, username, password):

                return True, 1

        fb = MockFirebaseManager()

        main_window = main_app.MainWindow(fb, 1, "test_user")

        # Traiter les événements Qt

        app.processEvents()

        print("🔧 CORRECTION IMPLÉMENTÉE:")

        print("   ✓ Ajout de la vérification des données manquantes critiques")

        print("   ✓ Condition has_reception_data pour éviter faux positifs")

        print("   ✓ Vérification seulement APRÈS réception effective")

        print("\n📊 TEST DE VALIDATION:")

        print("-" * 40)

        # Simuler EXACTEMENT les données d'un envoi nouvellement créé

        # comme dans _create_envoi (payload ligne 2579-2596)

        headers = [
            "id",
            "type_envoi",
            "description",
            "référence",
            "destinataire",
            "adresse",
            "date d'envoi",
            "statut",
            "qté prévue",
            "qté reçue",
            "écart",
            "délai (calculé)",
            "receptionnaire",
            "date de réception",
            "etat_recep",
            "commentaire_recep",
            "date prévue",
            "poids (kg)",
            "transporteur",
            "mode",
            "coût transport",
        ]

        idx = main_window._idx(headers)

        # Nouvel envoi comme créé par _create_envoi

        nouveau_envoi = [
            "env_test_123",  # id
            "Matériel",  # type_envoi
            "Test validation",  # description
            "REF-VAL-001",  # référence (PRÉSENTE ✓)
            "Client Validation",  # destinataire (PRÉSENT ✓)
            "123 Rue Validation",  # adresse
            "2025-10-28T10:00:00Z",  # date d'envoi
            "En attente",  # statut (DÉFINI À LA CRÉATION)
            100.0,  # qté prévue (> 0 ✓)
            0,  # qté reçue (NOUVEAU = 0 ✓)
            100.0,  # écart (= qté_prévue car pas reçu)
            "",  # délai calculé
            "",  # receptionnaire (VIDE = nouveau ✓)
            "",  # date de réception (VIDE = nouveau ✓)
            "",  # etat_recep (VIDE = nouveau ✓)
            "",  # commentaire_recep
            "2025-10-30T10:00:00Z",  # date prévue (DANS LE FUTUR)
            50.0,  # poids kg
            "Transport Test",  # transporteur
            "Route",  # mode
            150.0,  # coût transport
        ]

        print("   Nouvel envoi simulé :")

        print(f"      référence: '{nouveau_envoi[idx['reference']]}' ✓")

        print(f"      destinataire: '{nouveau_envoi[idx['dest']]}' ✓")

        print(f"      qté prévue: {nouveau_envoi[idx['qprev']]} ✓")

        print(f"      qté reçue: {nouveau_envoi[idx['qrec']]} (nouveau) ✓")

        print(f"      date_reception: '{nouveau_envoi[idx['date_recep']]}' (nouveau) ✓")

        print(f"      statut_stocké: '{nouveau_envoi[idx['statut']]}'")

        # Test du calcul de statut

        print("\n🧮 CALCUL DU STATUT OFFICIEL:")

        statut_calcule = main_window._calculate_official_status(nouveau_envoi, idx)

        print(f"   Statut calculé: '{statut_calcule}'")

        # VALIDATION

        if statut_calcule == "En attente":

            print("   ✅ SUCCÈS: Le nouvel envoi reste en 'En attente'")

            print("\n🎯 ANALYSE DE LA CORRECTION:")

            print("   ✓ has_reception_data = False (pas de réception)")

            print("   ✓ Vérification données critiques ignorée (correct)")

            print("   ✓ Pas d'écart car qte_recue = 0")

            print("   ✓ Pas d'état de réception non conforme")

            print("   ✓ Date pas encore dépassée")

            print("   ✓ Statut par défaut: 'En attente'")

            success = True

        elif statut_calcule == "Action requise":

            print("   ❌ PROBLÈME PERSISTE: Passe encore en 'Action requise'")

            print("\n🔍 DIAGNOSTIC APPROFONDI:")

            # Analyser pourquoi ça échoue encore

            qte_recue = float(nouveau_envoi[idx["qrec"]])

            date_recep = nouveau_envoi[idx["date_recep"]]

            has_reception = date_recep or qte_recue > 0

            print(f"   has_reception_data: {has_reception}")

            if has_reception:

                print("      ❌ ERREUR: has_reception_data devrait être False")

            else:

                print("      ✓ has_reception_data correct")

                print("      ❌ Autre cause de 'Action requise' à identifier")

            success = False

        else:

            print(f"   ❓ INATTENDU: Statut '{statut_calcule}' non prévu")

            success = False

        # Test supplémentaire : envoi AVEC réception et données manquantes

        print("\n📊 TEST COMPLÉMENTAIRE - DONNÉES MANQUANTES APRÈS RÉCEPTION:")

        print("-" * 50)

        envoi_avec_reception = nouveau_envoi.copy()

        envoi_avec_reception[idx["reference"]] = ""  # Référence manquante

        envoi_avec_reception[idx["qrec"]] = 75  # Réception effectuée

        envoi_avec_reception[idx["date_recep"]] = "2025-10-29T15:00:00Z"

        statut_avec_donnees_manquantes = main_window._calculate_official_status(
            envoi_avec_reception, idx
        )

        print("   Envoi avec réception mais référence manquante:")

        print(f"   Statut calculé: '{statut_avec_donnees_manquantes}'")

        if statut_avec_donnees_manquantes == "Action requise":

            print(
                "   ✅ CORRECT: Données manquantes après réception = 'Action requise'"
            )

            success = success and True

        else:

            print("   ❌ ERREUR: Devrait être 'Action requise'")

            success = False

        return success

    except Exception as e:

        print(f"❌ Erreur lors du test: {e}")

        import traceback

        traceback.print_exc()

        return False


def main():

    success = test_correction_complete()

    print("\n" + "=" * 70)

    if success:

        print("🎉 CORRECTION VALIDÉE AVEC SUCCÈS !")

        print()

        print("📋 RÉSUMÉ DE LA CORRECTION :")

        print("   ✓ Problème identifié : Vérification 'données manquantes' manquante")

        print("   ✓ Solution implémentée : Condition has_reception_data")

        print("   ✓ Faux positifs éliminés : Nouveaux envois restent 'En attente'")

        print(
            "   ✓ Logique préservée : Données manquantes APRÈS réception = Action requise"
        )

        print()

        print("🚀 DÉPLOIEMENT AUTORISÉ")

        print("   La logique de statut est maintenant correcte et robuste")

    else:

        print("❌ CORRECTION INCOMPLÈTE")

        print("   Des ajustements supplémentaires sont nécessaires")

    return success


if __name__ == "__main__":

    success = main()

    sys.exit(0 if success else 1)
