




import sqlite3
from typing import List, Tuple


try:





    from src.config import SQLITE_PATH





except Exception:





    # Fallback conservateur : même dossier que db.sqlite si param manquant





    SQLITE_PATH = "roma_suivi.sqlite"








COLUMNS = [


    "id",


    "reference",


    "expediteur",


    "destinataire",


    "statut",


    "date_reception",


    "date_envoi",


    "date_archivage",


    "poids",


    "transporteur",


    "mode",


    "cout_transport",


    "synced",


]








def fetch_archives(limit: int = 100, since: str = None) -> List[Tuple]:





    con = sqlite3.connect(SQLITE_PATH)





    cur = con.cursor()





    base = f"SELECT {', '.join(COLUMNS)} FROM archives"





    params = []





    if since:





        base += " WHERE date_archivage >= ?"





        params.append(since)





    base += " ORDER BY date_archivage DESC"





    if limit:





        base += " LIMIT ?"





        params.append(limit)





    cur.execute(base, params)





    rows = cur.fetchall()





    con.close()





    return rows








def format_table(rows: List[Tuple]) -> str:





    if not rows:





        return "Aucune archive."





    widths = [


        max(


            len(str(v))


            for v in [col] + [r[i] if r[i] is not None else "" for r in rows]


        )


        for i, col in enumerate(COLUMNS)


    ]





    sep = "+".join("-" * (w + 2) for w in widths)





    lines = []





    # header





    header = "|".join(


        " " + COLUMNS[i].ljust(widths[i]) + " " for i in range(len(COLUMNS))


    )





    lines.append(sep)





    lines.append(header)





    lines.append(sep)





    # rows





    for r in rows:





        line = "|".join(


            " "


            + ("" if r[i] is None else str(r[i]))[: widths[i]].ljust(widths[i])


            + " "


            for i in range(len(COLUMNS))


        )





        lines.append(line)





    lines.append(sep)





    return "\n".join(lines)








def main(limit: int = 50, since: str = None):





    rows = fetch_archives(limit=limit, since=since)





    print(format_table(rows))








if __name__ == "__main__":





    # Permet exà©cution directe: python -m src.ui.archives_view





    main()


