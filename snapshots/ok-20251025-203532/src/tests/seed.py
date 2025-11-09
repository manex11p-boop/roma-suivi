




"""





seed.py — Jeu de données local pour ROMA suivi





Exécution: py -m src.tests.seed





"""





from __future__ import annotations

from datetime import date, timedelta

from src.config import DATE_FORMAT
from src.data.datastore_sqlite import DataStore, Envoi


STATUTS = ["Nouveau", "En attente", "Action requise", "Conforme"]








D_TODAY = date.today()








def dfmt(d):





    return d.strftime(DATE_FORMAT)








D_PAST3, D_PAST10 = dfmt(D_TODAY - timedelta(days=3)), dfmt(


    D_TODAY - timedelta(days=10)


)





D_TOD, D_NEXT2, D_NEXT7 = (


    dfmt(D_TODAY),


    dfmt(D_TODAY + timedelta(days=2)),


    dfmt(D_TODAY + timedelta(days=7)),


)








EXAMPLES: list[Envoi] = []





for i in range(1, 6):





    EXAMPLES.append(


        Envoi(


            id=f"SEED-OVERDUE-{i:02d}",


            description=f"Palette ciment {i}",


            expediteur="Dépôt Central",


            destinataire="Chantier A",


            statut="Action requise",


            date_prevue=D_PAST10 if i <= 3 else D_PAST3,


            quantite_prevue=100 + i,


            quantite_recue=50 + i,


        )


    )





for i in range(1, 6):





    EXAMPLES.append(


        Envoi(


            id=f"SEED-TODAY-{i:02d}",


            description=f"Tuyaux PVC {i}",


            expediteur="Magasin B",


            destinataire="Chantier B",


            statut="En attente",


            date_prevue=D_TOD,


            quantite_prevue=20 + i,


            quantite_recue=0,


        )


    )





for i in range(1, 5):





    EXAMPLES.append(


        Envoi(


            id=f"SEED-NEXT-{i:02d}",


            description=f"Carrelage {i}",


            expediteur="Magasin C",


            destinataire="Chantier C",


            statut="Nouveau",


            date_prevue=D_NEXT2 if i <= 2 else D_NEXT7,


            quantite_prevue=10 * i,


            quantite_recue=None,


        )


    )





for i in range(1, 5):





    EXAMPLES.append(


        Envoi(


            id=f"SEED-DONE-{i:02d}",


            description=f"Fûts gasoil {i}",


            expediteur="Dépôt Carburant",


            destinataire="Chantier D",


            statut="Conforme",


            date_prevue=D_PAST3,


            quantite_prevue=30 + i,


            quantite_recue=30 + i,


            date_reception=D_TOD,


            receptionnaire="Chef Parc",


            etat_reception="Conforme",


        )


    )








def run() -> None:





    ds = DataStore()





    # purge anciens SEED-





    for r in ds.get_envois(q="SEED-", limit=None):





        if str(r.get("id", "")).startswith("SEED-"):





            ds.delete_envoi(r["id"])





    # insert





    for e in EXAMPLES:





        ds.insert_envoi(e)





    print("[seed] OK")








if __name__ == "__main__":





    run()


