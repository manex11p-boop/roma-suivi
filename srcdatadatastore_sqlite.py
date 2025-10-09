# -*- coding: utf-8 -*-
statut: str | None = None,
q: str | None = None,
date_prevue_from: str | None = None,
date_prevue_to: str | None = None,
overdue_only: bool = False,
limit: int | None = None,
order_by: str = "date_prevue ASC, created_at DESC",
) -> List[dict]:
sql = ["SELECT * FROM envois"]
where: list[str] = []
args: list[Any] = []


if statut:
where.append("statut = ?")
args.append(statut)
if q:
like = f"%{q}%"
where.append("(id LIKE ? OR description LIKE ? OR expediteur LIKE ? OR destinataire LIKE ?)" )
args.extend([like, like, like, like])
if date_prevue_from:
where.append("date_prevue >= ?")
args.append(date_prevue_from)
if date_prevue_to:
where.append("date_prevue <= ?")
args.append(date_prevue_to)
if overdue_only:
where.append("(date_prevue IS NOT NULL AND date_prevue < ? AND (statut != 'Conforme'))")
args.append(_today_str())


if where:
sql.append("WHERE " + " AND ".join(where))
if order_by:
sql.append("ORDER BY " + order_by)
if limit:
sql.append("LIMIT ?")
args.append(int(limit))


query = " ".join(sql)
with _connect(self.db_path) as con:
cur = con.execute(query, args)
rows = [dict(r) for r in cur.fetchall()]
return rows


# -- Stats simples -------------------------------------------------------
def get_stats(self) -> dict:
today = _today_str()
with _connect(self.db_path) as con:
cur = con.execute("SELECT COUNT(*) FROM envois")
total = cur.fetchone()[0]
cur = con.execute("SELECT COUNT(*) FROM envois WHERE statut='Conforme'")
conformes = cur.fetchone()[0]
cur = con.execute("SELECT COUNT(*) FROM envois WHERE statut!='Conforme' AND date_prevue IS NOT NULL AND date_prevue < ?", (today,))
overdue = cur.fetchone()[0]
return {"total": total, "conformes": conformes, "overdue": overdue}




# ---------------------------------------------------------------------------
# Test rapide en exécution directe
# ---------------------------------------------------------------------------
if __name__ == "__main__":
ds = DataStore()


# petit jeu d'essai minimal (id uniques)
now = datetime.utcnow().strftime("%Y%m%d%H%M%S")
eid = f"TEST-{now}"
e = Envoi(
id=eid,
description="Colis démo",
expediteur="Magasin A",
destinataire="Chantier B",
statut="En attente",
date_prevue=date.today().strftime(DATE_FORMAT),
quantite_prevue=10,
quantite_recue=8,
)
ds.insert_envoi(e)


print("[demo] insert ok", eid)
print("[demo] stats:", ds.get_stats())
rows = ds.get_envois(q="démo")
print("[demo] get_envois q=demo ->", len(rows))


ds.update_envoi(eid, {"statut": "Conforme", "quantite_recue": 10})
one = ds.get_envois(q=eid, limit=1)
print("[demo] after update statut=", one[0]["statut"] if one else None)


ds.delete_envoi(eid)
print("[demo] deleted:", eid)