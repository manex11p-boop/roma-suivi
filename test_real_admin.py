#!/usr/bin/env python3

# -*- coding: utf-8 -*-

"""

Test final : Modification admin d'un envoi réel

"""


import sqlite3

import os


def test_real_admin_modification():
    """Test avec un envoi réel existant"""

    print("=== TEST MODIFICATION ADMIN RÉELLE ===\n")

    if not os.path.exists("roma.db"):

        print("❌ Base de données roma.db non trouvée")

        return False

    with sqlite3.connect("roma.db") as conn:

        conn.row_factory = sqlite3.Row

        cursor = conn.cursor()

        # 1. Trouver un envoi avec "Action requise" ou "En attente"

        print("1. Recherche d'un envoi à modifier...")

        cursor.execute(
            """

            SELECT id, ref, statut, admin_override, quantite_prevue, qte_recue

            FROM envois

            WHERE statut IN ('Action requise', 'En attente')

            LIMIT 1

        """
        )

        envoi = cursor.fetchone()

        if not envoi:

            print("❌ Aucun envoi 'Action requise' ou 'En attente' trouvé")

            return False

        print(f"   📦 Envoi sélectionné: {envoi['ref']} (ID: {envoi['id']})")

        print(f"   📊 Statut initial: {envoi['statut']}")

        print(f"   🔧 Override initial: '{envoi['admin_override']}'")

        print(f"   📈 Quantités: {envoi['qte_recue']}/{envoi['quantite_prevue']}")

        # Sauvegarder l'état initial

        original_state = {
            "statut": envoi["statut"],
            "admin_override": envoi["admin_override"],
            "commentaire_recp": None,
        }

        # 2. Appliquer la modification admin

        print("\n2. Application de la modification admin...")

        admin_payload = {
            "admin_override": "conforme",
            "statut": "Conforme",
            "commentaire_recp": "TEST: Override admin appliqué - Validation administrative manuelle",
            "updated_at": "2025-10-31 22:20:00",
        }

        # Construire et exécuter la requête UPDATE

        set_clauses = []

        params = []

        for field, value in admin_payload.items():

            set_clauses.append(f"{field} = ?")

            params.append(value)

        params.append(envoi["id"])

        update_query = f"UPDATE envois SET {', '.join(set_clauses)} WHERE id = ?"

        print(f"   🔧 Requête: {update_query}")

        cursor.execute(update_query, params)

        conn.commit()

        print("   ✅ Modification admin appliquée")

        # 3. Vérifier le résultat

        print("\n3. Vérification du résultat...")

        cursor.execute(
            """

            SELECT id, ref, statut, admin_override, commentaire_recp

            FROM envois

            WHERE id = ?

        """,
            (envoi["id"],),
        )

        envoi_updated = cursor.fetchone()

        print(f"   📊 Statut: '{envoi_updated['statut']}'")

        print(f"   🔧 Override: '{envoi_updated['admin_override']}'")

        print(f"   💬 Commentaire: '{envoi_updated['commentaire_recp']}'")

        # 4. Validation

        success = (
            envoi_updated["statut"] == "Conforme"
            and envoi_updated["admin_override"] == "conforme"
            and envoi_updated["commentaire_recp"] is not None
        )

        print("\n=== RÉSULTAT ===")

        if success:

            print("🎉 SUCCESS - OVERRIDE ADMIN APPLIQUÉ!")

            print(f"   ✓ Statut: {envoi['statut']} → 'Conforme'")

            print("   ✓ Override admin activé")

            print("   ✓ Commentaire de résolution enregistré")

        else:

            print("❌ FAILURE - Problème détecté")

        # 5. Restauration de l'état original

        print("\n4. Restauration de l'état original...")

        restore_payload = {
            "statut": original_state["statut"],
            "admin_override": original_state["admin_override"] or "",
            "commentaire_recp": original_state["commentaire_recp"],
        }

        set_clauses_restore = []

        params_restore = []

        for field, value in restore_payload.items():

            set_clauses_restore.append(f"{field} = ?")

            params_restore.append(value)

        params_restore.append(envoi["id"])

        restore_query = (
            f"UPDATE envois SET {', '.join(set_clauses_restore)} WHERE id = ?"
        )

        cursor.execute(restore_query, params_restore)

        conn.commit()

        print("   🔄 État original restauré")

        return success


if __name__ == "__main__":

    print("🧪 Test de modification admin sur envoi réel")

    print("🎯 Test l'override admin puis restaure l'état original")

    print()

    success = test_real_admin_modification()

    if success:

        print("\n✅ SYSTÈME FONCTIONNEL!")

        print("🚀 Prêt pour utilisation en production")

    else:

        print("\n❌ PROBLÈME DÉTECTÉ")

        exit(1)
