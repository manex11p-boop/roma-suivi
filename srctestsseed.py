# -*- coding: utf-8 -*-
for i in range(1, 6):
EXAMPLES.append(Envoi(
id=f"SEED-OVERDUE-{i:02d}",
description=f"Palette ciment {i}",
expediteur="Dépôt Central",
destinataire="Chantier A",
statut="Action requise",
date_prevue=D_PAST10 if i <= 3 else D_PAST3,
quantite_prevue=100+i,
quantite_recue=50+i,
))


# 2) Aujourd'hui (doit être visible pour tests UI)
for i in range(1, 6):
EXAMPLES.append(Envoi(
id=f"SEED-TODAY-{i:02d}",
description=f"Tuyaux PVC {i}",
expediteur="Magasin B",
destinataire="Chantier B",
statut="En attente",
date_prevue=D_TOD,
quantite_prevue=20+i,
quantite_recue=0,
))


# 3) À venir
for i in range(1, 5):
EXAMPLES.append(Envoi(
id=f"SEED-NEXT-{i:02d}",
description=f"Carrelage {i}",
expediteur="Magasin C",
destinataire="Chantier C",
statut="Nouveau",
date_prevue=D_NEXT2 if i <= 2 else D_NEXT7,
quantite_prevue=10*i,
quantite_recue=None,
))


# 4) Déjà conformes
for i in range(1, 5):
EXAMPLES.append(Envoi(
id=f"SEED-DONE-{i:02d}",
description=f"Fûts gasoil {i}",
expediteur="Dépôt Carburant",
destinataire="Chantier D",
statut="Conforme",
date_prevue=D_PAST3,
quantite_prevue=30+i,
quantite_recue=30+i,
date_reception=D_TOD,
receptionnaire="Chef Parc",
etat_reception="Conforme",
))




def run() -> None:
ds = DataStore()


# Supprimer pré-existant (id commence par 'SEED-')
rows = ds.get_envois(q="SEED-", limit=None)
for r in rows:
if str(r.get("id",""))[:5] == "SEED-":
ds.delete_envoi(r["id"]) # ignore erreurs silencieusement


# Insérer
for e in EXAMPLES:
ds.insert_envoi(e)


stats = ds.get_stats()
print("[seed] OK — total:", stats.get("total"), "overdue:", stats.get("overdue"))




if __name__ == "__main__":
run()