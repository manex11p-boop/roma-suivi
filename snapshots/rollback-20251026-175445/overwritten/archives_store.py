




import sqlite3
from typing import Dict, List, Optional, Tuple

from src.config import SQLITE_PATH


def _connect() -> sqlite3.Connection:





    conn = sqlite3.connect(SQLITE_PATH)





    conn.row_factory = sqlite3.Row





    return conn








def list_archives(


    q: str = "",


    status: Optional[int] = None,  # 1=synced, 0=non synchro, None=tous


    date_from: Optional[str] = None,  # "YYYY-MM-DD" ou None


    date_to: Optional[str] = None,  # "YYYY-MM-DD" ou None


    limit: int = 1000,


    offset: int = 0,


) -> Tuple[List[Dict], int]:





    filters = ["1=1"]





    params = []





    if q:





        like = f"%{q}%"





        filters.append(


            "(reference LIKE ? OR expediteur LIKE ? OR destinataire LIKE ? OR transporteur LIKE ?)"


        )





        params += [like, like, like, like]





    if status in (0, 1):





        filters.append("IFNULL(synced,0) = ?")





        params.append(int(status))





    if date_from:





        filters.append("date_archivage >= ?")





        params.append(date_from)





    if date_to:





        filters.append("date_archivage <= ?")





        params.append(date_to)





    where_clause = " AND ".join(filters)





    sql = f"""





        SELECT





          id, reference, expediteur, destinataire, statut, etat_reception,





          date_envoi, date_reception, date_archivage,





          poids, transporteur, mode, cout_transport,





          IFNULL(synced,0) AS synced





        FROM archives





        WHERE {where_clause}





        ORDER BY date_archivage DESC, id DESC





        LIMIT ? OFFSET ?





    """





    count_sql = f"SELECT COUNT(*) FROM archives WHERE {where_clause}"





    with _connect() as c:





        total = c.execute(count_sql, params).fetchone()[0]





        rows = c.execute(sql, [*params, limit, offset]).fetchall()





        return [dict(r) for r in rows], int(total)








def count_archives() -> int:





    import sqlite3

    from src.config import SQLITE_PATH





    with sqlite3.connect(SQLITE_PATH) as c:





        cur = c.cursor()





        try:





            cur.execute("SELECT COUNT(*) FROM archives")





            return int(cur.fetchone()[0] or 0)





        except sqlite3.OperationalError:





            # table manquante





            return 0


