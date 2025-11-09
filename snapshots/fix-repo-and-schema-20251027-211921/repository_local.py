




# repository_local.py





import sqlite3
from datetime import datetime


class EnvoiNotFound(Exception):


    """Custom exception raised when an 'envoi' is not found by its reference."""





    def __init__(self, reference):





        self.reference = reference





        super().__init__(f"Envoi with reference '{reference}' not found.")








def get_envoi_by_reference(conn, reference: str) -> dict | None:


    """Fetches a single envoi by its unique reference."""





    conn.row_factory = sqlite3.Row





    cur = conn.cursor()





    cur.execute("SELECT * FROM envois WHERE reference = ?", (reference,))





    row = cur.fetchone()





    return dict(row) if row else None








def create_envoi(conn, payload: dict) -> int:


    """Creates a new envoi record and returns its ID."""





    if not payload.get("reference"):





        raise ValueError("The 'reference' field is required.")





    keys = payload.keys()





    columns = ", ".join(keys)





    placeholders = ", ".join(["?"] * len(keys))





    values = list(payload.values())





    cur = conn.cursor()





    cur.execute(f"INSERT INTO envois ({columns}) VALUES ({placeholders})", values)





    conn.commit()





    return cur.lastrowid








def mark_envois_row(row: dict, qte_recue: int | None) -> tuple:


    """Helper to calculate reception status based on a row."""





    qp = row.get("qte_prevue") or 0





    qr = qte_recue if qte_recue is not None else qp





    ecart = int(qp) - int(qr)





    etat = "complet" if ecart == 0 else "partiel"





    return qr, ecart, etat








def mark_envoi_received(


    conn, reference: str, qte_recue: int | None = None, commentaire: str | None = None


):


    """Marks an envoi as received, updating its status and quantities."""





    conn.row_factory = sqlite3.Row





    cur = conn.cursor()





    cur.execute("SELECT * FROM envois WHERE reference = ?", (reference,))





    row = cur.fetchone()





    if not row:





        raise EnvoiNotFound(reference)





    qr, ecart, etat = mark_envois_row(dict(row), qte_recue)





    update_query = """





        UPDATE envois





        SET qte_recue = ?,





            ecart = ?,





            statut = 'rà©ceptionnà©',





            etat_reception = ?,





            date_reception = ?





        WHERE reference = ?





    """





    params = (qr, ecart, etat, datetime.utcnow().isoformat(), reference)





    cur.execute(update_query, params)





    if cur.rowcount == 0:





        raise RuntimeError(


            f"Update failed for reference='{reference}'. Row may have been deleted during operation."


        )





    conn.commit()


