#!/usr/bin/env python3

# -*- coding: utf-8 -*-

"""

Test des corrections LocalRepository + commentaire_recp

"""


import os

import sys


# Ajouter src au path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))


from src.data.local_repository import LocalRepository


def test_repository_corrections():
    """Test les corrections du repository pour commentaire_recp"""

    print("🧪 Test des corrections LocalRepository")

    repo = LocalRepository()

    # 1. Test récupération avec commentaires existants

    print("\n1. Test récupération des envois avec commentaires:")

    envois = repo.get_all_envois()

    envois_avec_commentaires = []

    for envoi in envois:

        commentaire_recp = envoi.get("commentaire_recp", "")

        if commentaire_recp:

            envois_avec_commentaires.append(envoi)

            print(f"   ✅ ID: {envoi.get('id')}, Commentaire: '{commentaire_recp}'")

    print(f"\n   📊 Total envois: {len(envois)}")

    print(f"   📊 Avec commentaire_recp: {len(envois_avec_commentaires)}")

    if len(envois_avec_commentaires) == 0:

        print(
            "   ❌ ERREUR: Aucun commentaire_recp récupéré alors qu'il y en a en base!"
        )

        return False

    # 2. Test simulé de la fonction de statut avec les données récupérées

    print("\n2. Test simulation calcul de statut:")

    for envoi in envois_avec_commentaires[:3]:  # Tester les 3 premiers

        envoi_id = envoi.get("id", "UNKNOWN")

        commentaire_recp = envoi.get("commentaire_recp", "")

        # Simuler la logique de priorité administrative

        if (
            commentaire_recp
            and str(commentaire_recp).strip()
            and str(commentaire_recp).strip().lower() != "none"
        ):

            statut = "Conforme"

            priorite_admin = True

        else:

            statut = "Action requise"

            priorite_admin = False

        print(f"   🎯 Envoi {envoi_id}")

        print(f"      Commentaire: '{commentaire_recp}'")

        print(f"      Priorité admin: {'✅ OUI' if priorite_admin else '❌ NON'}")

        print(f"      Statut calculé: {statut}")

    print("\n✅ Test terminé - Corrections semblent fonctionnelles")

    return True


if __name__ == "__main__":

    test_repository_corrections()
