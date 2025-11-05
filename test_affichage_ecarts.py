#!/usr/bin/env python3

"""

Test de la correction d'affichage des écarts

Vérifie que les écarts résolus par admin ne sont plus rouges

"""


import sqlite3


def test_ecart_display_logic():
    """Simule la logique d'affichage des écarts"""

    # Constantes de statut (comme dans main_app.py)

    STATUT_ACTION = "Action requise"

    STATUT_CONFORME = "Conforme"

    # Cas de test

    test_cases = [
        {
            "nom": "Écart sans résolution",
            "ecart": -15,
            "statut": STATUT_ACTION,
            "admin_override": None,
            "commentaire": None,
            "couleur_attendue": "ROUGE",
        },
        {
            "nom": "Écart résolu par override admin",
            "ecart": -15,
            "statut": STATUT_CONFORME,
            "admin_override": "conforme",
            "commentaire": None,
            "couleur_attendue": "GRIS",
        },
        {
            "nom": "Écart résolu par commentaire",
            "ecart": -10,
            "statut": STATUT_CONFORME,
            "admin_override": None,
            "commentaire": "Livraison partielle acceptée",
            "couleur_attendue": "GRIS",
        },
        {
            "nom": "Pas d'écart",
            "ecart": 0,
            "statut": STATUT_CONFORME,
            "admin_override": None,
            "commentaire": None,
            "couleur_attendue": "NORMAL",
        },
    ]

    print("=== TEST LOGIQUE AFFICHAGE ÉCARTS ===")

    for i, cas in enumerate(test_cases, 1):

        print(f"\n🧪 Test {i}: {cas['nom']}")

        print(f"   📊 Écart: {cas['ecart']}")

        print(f"   📋 Statut: {cas['statut']}")

        print(f"   🔒 Override: {cas['admin_override']}")

        print(f"   💬 Commentaire: {cas['commentaire']}")

        # Appliquer la nouvelle logique d'affichage

        if cas["ecart"] != 0 and cas["statut"] == STATUT_ACTION:

            couleur_result = "ROUGE"

        elif cas["ecart"] != 0:

            couleur_result = "GRIS"

        else:

            couleur_result = "NORMAL"

        print(f"   🎨 Couleur: {couleur_result}")

        if couleur_result == cas["couleur_attendue"]:

            print("   ✅ SUCCÈS")

        else:

            print(f"   ❌ ÉCHEC - Attendu: {cas['couleur_attendue']}")

    print("\n🎯 RÉSUMÉ:")

    print("   • Écart + Statut 'Action requise' → ROUGE (problème actif)")

    print("   • Écart + Statut 'Conforme' → GRIS (résolu par admin)")

    print("   • Pas d'écart → NORMAL")


def check_real_data():
    """Vérifie les données réelles de la base"""

    conn = sqlite3.connect("roma.db")

    cursor = conn.cursor()

    print("\n=== VÉRIFICATION BASE RÉELLE ===")

    cursor.execute(
        """

        SELECT ref, statut, quantite_prevue, qte_recue, ecart, admin_override, commentaire_recp

        FROM envois

        WHERE deleted_at IS NULL

        AND (ecart != 0 OR ecart IS NOT NULL)

        AND statut IN ('Conforme', 'Action requise')

        LIMIT 5

    """
    )

    for row in cursor.fetchall():

        ref, statut, qte_prev, qte_recue, ecart, admin_override, commentaire = row

        print(f"\n📦 Envoi {ref}:")

        print(f"   Statut: {statut}")

        print(f"   Écart: {ecart}")

        print(f"   Override: {admin_override}")

        print(f"   Commentaire: {commentaire}")

        if ecart != 0 and statut == "Action requise":

            print("   🔴 Affichage: ROUGE (problème actif)")

        elif ecart != 0:

            print("   ⚪ Affichage: GRIS (résolu)")

        else:

            print("   ⚫ Affichage: NORMAL")

    conn.close()


if __name__ == "__main__":

    test_ecart_display_logic()

    check_real_data()
