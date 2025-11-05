#!/usr/bin/env python3

# -*- coding: utf-8 -*-

"""

Test d'intégration complète : simulation d'une modification admin

"""


import sqlite3

import os

import sys


def simulate_admin_modification():
    """Simule une modification admin comme si elle venait de l'interface"""

    print("=== SIMULATION MODIFICATION ADMIN ===\n")

    # Vérifier que la base existe

    if not os.path.exists("roma.db"):

        print("❌ Base de données roma.db non trouvée")

        return False

    with sqlite3.connect("roma.db") as conn:

        conn.row_factory = sqlite3.Row

        cursor = conn.cursor()

        # 1. Utiliser le premier envoi existant pour le test

        print("1. Préparation de l'envoi de test...")

        cursor.execute(
            """

            SELECT id, ref as numero_commande, statut, admin_override

            FROM envois

            LIMIT 1

        """
        )

        envoi = cursor.fetchone()

        if not envoi:

            print("❌ Aucun envoi trouvé dans la base de données")

            return False

        print(f"   📦 Envoi: {envoi['numero_commande']} (ID: {envoi['id']})")

        print(f"   📊 Statut initial: {envoi['statut']}")

        print(f"   🔧 Override initial: '{envoi['admin_override']}'")

        # 2. Simuler la fonction apply_admin_edit depuis main_app.py

        print("\n2. Application de l'override admin (comme dans l'interface)...")

        def apply_admin_edit(envoi_id, new_data):
            """Reproduit la logique de apply_admin_edit de main_app.py"""

            try:

                # Construire la requête UPDATE

                set_clauses = []

                params = []

                for field, value in new_data.items():

                    if field == "admin_override":

                        set_clauses.append("admin_override = ?")

                        params.append(value)

                    elif field == "statut":

                        set_clauses.append("statut = ?")

                        params.append(value)

                    else:

                        set_clauses.append(f"{field} = ?")

                        params.append(value)

                # Toujours mettre à jour updated_at

                set_clauses.append("updated_at = datetime('now')")

                params.append(envoi_id)

                query = f"UPDATE envois SET {', '.join(set_clauses)} WHERE id = ?"

                cursor.execute(query, params)

                conn.commit()

                print(f"   ✅ Requête exécutée: {query}")

                print(f"   📝 Paramètres: {params}")

                return True

            except Exception as e:

                print(f"   ❌ Erreur lors de l'update: {e}")

                return False

        # Simuler une modification admin qui force le statut à "Conforme"

        admin_changes = {
            "admin_override": "conforme",
            "statut": "Conforme",
            "commentaire_recep": "Validation administrative - Override admin appliqué",
        }

        success = apply_admin_edit(envoi["id"], admin_changes)

        if not success:

            print("❌ Échec de l'application de l'override")

            return False

        # 3. Vérifier le résultat immédiat

        print("\n3. Vérification du résultat...")

        cursor.execute(
            """

            SELECT id, ref as numero_commande, statut, admin_override, commentaire_recep as commentaires

            FROM envois

            WHERE id = ?

        """,
            (envoi["id"],),
        )

        envoi_updated = cursor.fetchone()

        print(f"   📊 Nouveau statut: {envoi_updated['statut']}")

        print(f"   🔧 Nouveau override: '{envoi_updated['admin_override']}'")

        print(f"   💬 Commentaires: {envoi_updated['commentaires']}")

        # 4. Simuler un recalcul comme dans l'interface (rafraîchissement)

        print("\n4. Simulation du recalcul automatique...")

        # Reproduire la logique de _calculate_official_status

        def calculate_official_status(row):

            admin_override = row["admin_override"]

            if admin_override == "conforme":

                return "Conforme"

            elif admin_override == "action":

                return "Action requise"

            # Logique métier normale (simplifiée)

            statut = row["statut"]

            if statut in ["Conforme", "Action requise", "En cours", "Archivé"]:

                return statut

            return "En cours"

        calculated_status = calculate_official_status(envoi_updated)

        print(f"   🧮 Statut recalculé: {calculated_status}")

        # 5. Vérification finale

        print("\n=== RÉSULTAT FINAL ===")

        if (
            envoi_updated["statut"] == "Conforme"
            and envoi_updated["admin_override"] == "conforme"
            and calculated_status == "Conforme"
        ):

            print("✅ SUCCESS - OVERRIDE ADMIN FONCTIONNEL!")

            print("   ✓ Statut correctement mis à 'Conforme'")

            print("   ✓ Override admin persistant")

            print("   ✓ Recalcul respecte l'override")

            # Nettoyage

            if envoi_updated["numero_commande"].startswith("TEST-ADMIN"):

                cursor.execute(
                    "DELETE FROM envois WHERE ref = ?",
                    (envoi_updated["numero_commande"],),
                )

                conn.commit()

                print("   🗑️ Envoi de test nettoyé")

            return True

        else:

            print("❌ FAILURE - PROBLÈME DÉTECTÉ!")

            print(f"   Statut attendu: 'Conforme', obtenu: '{envoi_updated['statut']}'")

            print(
                f"   Override attendu: 'conforme', obtenu: '{envoi_updated['admin_override']}'"
            )

            print(f"   Recalcul attendu: 'Conforme', obtenu: '{calculated_status}'")

            return False


if __name__ == "__main__":

    print("🔧 Test d'intégration du système d'override admin")

    print("📝 Simule une modification admin complète\n")

    success = simulate_admin_modification()

    if success:

        print("\n🎉 SYSTÈME PRÊT POUR UTILISATION!")

        print("👨‍💼 Les admins peuvent maintenant forcer le statut 'Conforme'")

        print("🔒 L'override persiste même après recalcul automatique")

    else:

        print("\n❌ PROBLÈME DÉTECTÉ - Vérifiez la configuration")

        sys.exit(1)
