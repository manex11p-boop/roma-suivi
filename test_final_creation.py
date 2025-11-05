#!/usr/bin/env python3

# -*- coding: utf-8 -*-


"""

Test final avec création réelle d'un envoi dans l'application

"""


import sys

import os

import logging


sys.path.append(os.path.dirname(__file__))


def test_creation_envoi_reel():
    """Test avec création réelle d'envoi via l'application"""

    print("🚀 TEST FINAL - CRÉATION RÉELLE D'ENVOI")

    print("=" * 60)

    # Désactiver les logs pour un output propre

    logging.getLogger().setLevel(logging.ERROR)

    from main_app import MainWindow, FirebaseManager

    from PyQt5.QtWidgets import QApplication

    app = QApplication(sys.argv)

    try:

        # Créer l'application

        fb = FirebaseManager()

        window = MainWindow(fb, level=1, username="test_agent")

        print("✅ Application initialisée avec succès")

        # Simuler la création d'un envoi avec les données minimales requises

        test_envoi = {
            "type_envoi": "Matériel",
            "description": "Test Agent - Nouvel Envoi",
            "reference": "AGENT-TEST-2025-001",
            "destinataire": "Client Agent Test",
            "adresse": "Adresse Test Agent",
            "qte_prevue": 75.0,
            "date_prevue": "2025-10-30",
            "poids_kg": 25.0,
            "transporteur": "Transport Agent",
            "mode": "Route",
            "cout_transport": 120.0,
        }

        print("📋 DONNÉES DE L'ENVOI À CRÉER:")

        for key, value in test_envoi.items():

            print(f"   {key}: {value}")

        # Créer l'envoi directement via la base de données

        print("\n🔄 Création de l'envoi...")

        # Utiliser la méthode create_envoi si elle existe, sinon insertion directe

        if hasattr(window, "create_envoi"):

            result = window.create_envoi(test_envoi)

            print(f"   Résultat create_envoi: {result}")

        else:

            # Insertion directe via le datastore

            from datetime import datetime

            # Construire les données pour insertion

            envoi_data = {
                "type_envoi": test_envoi["type_envoi"],
                "description": test_envoi["description"],
                "reference": test_envoi["reference"],
                "destinataire": test_envoi["destinataire"],
                "adresse": test_envoi["adresse"],
                "date_envoi": datetime.now().isoformat(),
                "qte_prevue": test_envoi["qte_prevue"],
                "date_prevue": test_envoi["date_prevue"],
                "poids_kg": test_envoi["poids_kg"],
                "transporteur": test_envoi["transporteur"],
                "mode": test_envoi["mode"],
                "cout_transport": test_envoi["cout_transport"],
                # Données de réception vides (nouvel envoi)
                "qte_recue": 0,
                "date_reception_effective": None,
                "etat_reception": None,
                "receptionnaire": None,
                "commentaire_reception": None,
            }

            # Insertion via datastore

            try:

                result = window.datastore.create_envoi(envoi_data)

                print(f"   ✅ Envoi créé avec ID: {result}")

                # Recharger les données pour voir le nouvel envoi

                window.charger_tous_envois()

                # Chercher le nouvel envoi dans la table

                table = window.table

                envoi_trouve = None

                for i in range(table.rowCount()):

                    reference_cell = table.item(i, 3)  # Colonne référence

                    if (
                        reference_cell
                        and reference_cell.text() == test_envoi["reference"]
                    ):

                        statut_cell = table.item(i, 7)  # Colonne statut

                        statut = statut_cell.text() if statut_cell else "Inconnu"

                        envoi_trouve = {
                            "row": i,
                            "id": (
                                table.item(i, 0).text() if table.item(i, 0) else "N/A"
                            ),
                            "reference": reference_cell.text(),
                            "destinataire": (
                                table.item(i, 4).text() if table.item(i, 4) else "N/A"
                            ),
                            "qte_prevue": (
                                table.item(i, 8).text() if table.item(i, 8) else "N/A"
                            ),
                            "statut": statut,
                        }

                        break

                if envoi_trouve:

                    print("\n🎯 ENVOI TROUVÉ DANS LA TABLE:")

                    print(f"   ID: {envoi_trouve['id']}")

                    print(f"   Référence: {envoi_trouve['reference']}")

                    print(f"   Destinataire: {envoi_trouve['destinataire']}")

                    print(f"   Quantité prévue: {envoi_trouve['qte_prevue']}")

                    print(f"   📊 STATUT: '{envoi_trouve['statut']}'")

                    if envoi_trouve["statut"] == "En attente":

                        print(
                            "   ✅ SUCCÈS: Le nouvel envoi a le statut correct 'En attente'"
                        )

                        success = True

                    else:

                        print(
                            f"   ❌ ÉCHEC: Le nouvel envoi a le statut '{envoi_trouve['statut']}' au lieu de 'En attente'"
                        )

                        success = False

                else:

                    print("   ❌ ERREUR: Nouvel envoi non trouvé dans la table")

                    success = False

            except Exception as e:

                print(f"   ❌ Erreur lors de la création: {e}")

                success = False

        app.quit()

        return success

    except Exception as e:

        print(f"❌ Erreur générale: {e}")

        import traceback

        traceback.print_exc()

        app.quit()

        return False


if __name__ == "__main__":

    success = test_creation_envoi_reel()

    print(f"\n{'='*60}")

    if success:

        print("🎉 TEST FINAL RÉUSSI - PROBLÈME RÉSOLU DÉFINITIVEMENT")

        print(
            "✅ Les nouveaux envois sont correctement assignés au statut 'En attente'"
        )

    else:

        print("🚨 TEST FINAL ÉCHOUÉ - PROBLÈME PERSISTE")

        print("❌ Investigation supplémentaire requise")
