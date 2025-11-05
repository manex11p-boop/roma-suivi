# -*- coding: utf-8 -*-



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











def mark_received(



    conn,



    eid,



    qte_recue: int,



    receptionnaire: str | None = None,



    commentaire: str | None = None,



    etat_reception: str | None = None,



) -> dict:



    """Marks an envoi as received with robust status calculation."""



    cur = conn.cursor()







    # Récupérer qte_prevue pour calcul de l'écart



    cur.execute("SELECT qte_prevue FROM envois WHERE rowid=? OR id=?", (eid, eid))



    row = cur.fetchone()



    qprev = (row[0] if row else 0) or 0







    # CORRECTION CRITIQUE: Ne plus écrire le statut en base



    # Le statut sera calculé dynamiquement via _calculate_official_status()



    # qui prend en compte date_reception + qte_recue pour déterminer "Conforme"







    # Construction de la requête UPDATE (SANS statut - laissé à la logique UI)



    sets = ["quantite_recue=?", "updated_at=CURRENT_TIMESTAMP"]  # Corrected: qte_recue -> quantite_recue



    vals = [qte_recue]







    if receptionnaire is not None:



        sets.append("receptionnaire=?")



        vals.append(receptionnaire)







    # Calcul de l'écart (quantité prévue - quantité reçue)



    sets.append("ecart=?")



    vals.append(qprev - qte_recue)







    # Date de réception effective - CRITIQUE pour le statut "Conforme"



    sets.append("date_reception=?")



    vals.append(datetime.now().strftime("%Y-%m-%d"))







    # État de réception (Conforme, Incomplet, Endommagé, etc.)



    if etat_reception is not None:



        sets.append("etat_reception=?")



        vals.append(etat_reception)







    # Commentaire de réception



    if commentaire is not None:



        sets.append("commentaire_reception=?")  # Corrected: commentaire_recep -> commentaire_reception



        vals.append(commentaire)







    sql = f"UPDATE envois SET {', '.join(sets)} WHERE rowid=? OR id=?"



    vals.extend([eid, eid])



    cur.execute(sql, vals)







    # IMPÉRATIF : commit après l'UPDATE



    conn.commit()







    # Retourner l'enregistrement mis à jour



    cur.execute("SELECT rowid as id, * FROM envois WHERE rowid=? OR id=?", (eid, eid))



    row = cur.fetchone()



    if row:



        cols = [d[0] for d in cur.description]



        return {c: row[i] for i, c in enumerate(cols)}



    return {}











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



        SET quantite_recue = ?,  # Corrected: qte_recue -> quantite_recue



            ecart = ?,



            statut = 'réceptionné',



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



