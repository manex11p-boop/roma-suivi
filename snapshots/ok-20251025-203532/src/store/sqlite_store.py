




import json
import logging
import time
import uuid

from src.config import SUPABASE_TABLE_ENVOIS
from src.db.sqlite_db import get_conn
from src.permissions import requires_admin_for_record
from src.utils.normalize import safe_float, safe_int


def now():





    return time.time()








def _queue(table_name, op, row_id, payload=None):





    payload_json = json.dumps(payload or {}, ensure_ascii=False)





    epoch_now = int(time.time())





    conn = get_conn()





    c = conn.cursor()





    # Adapter l'insertion selon le schà©ma rà©el de la table outbox





    cols_info = c.execute("PRAGMA table_info(outbox)").fetchall()





    existing_cols = {row[1] for row in cols_info}





    colnames = ["op"]





    values = [op]





    if "payload_json" in existing_cols:





        colnames.append("payload_json")





        values.append(payload_json)





    if "payload" in existing_cols:





        colnames.append("payload")





        values.append(payload_json if payload else None)





    if "table_name" in existing_cols:





        colnames.append("table_name")





        values.append(table_name)





    if "row_id" in existing_cols:





        colnames.append("row_id")





        values.append(row_id)





    if "last_error" in existing_cols:





        colnames.append("last_error")





        values.append(None)





    if "next_attempt_at" in existing_cols:





        colnames.append("next_attempt_at")





        values.append(epoch_now)





    if "status" in existing_cols:





        colnames.append("status")





        values.append("queued")





    if "created_at" in existing_cols:





        colnames.append("created_at")





        values.append(epoch_now)





    if "updated_at" in existing_cols:





        colnames.append("updated_at")





        values.append(epoch_now)





    if "retries" in existing_cols:





        colnames.append("retries")





        values.append(0)





    placeholders = ",".join("?" for _ in colnames)





    c.execute(


        f"INSERT INTO outbox ({','.join(colnames)}) VALUES ({placeholders})",


        values,


    )





    conn.commit()





    conn.close()








def _pick(d: dict, *keys):





    for k in keys:





        if k in d:





            return d[k]





    return None








def create_envoi(item: dict):





    item = dict(item)





    item.setdefault("id", str(uuid.uuid4()))





    ts = now()





    item.setdefault("updated_at", ts)





    item.setdefault("created_at", ts)





    # Normalize keys from various callers (UI uses french keys)





    normalized = {


        "id": item.get("id"),


        "type": _pick(item, "type_envoi", "type"),


        "reference": _pick(item, "reference", "ref"),


        "description": item.get("description"),


        "expediteur": _pick(item, "expediteur", "client"),


        "destinataire": item.get("destinataire"),


        "adresse": item.get("adresse"),


        "date_envoi": item.get("date_envoi"),


        "statut": _pick(item, "statut", "status") or "Nouveau",


        "quantite_prevue": item.get("quantite_prevue"),


        "quantite_recue": _pick(item, "quantite_receptionnee", "quantite_recue"),


        "ecart": item.get("ecart"),


        "receptionnaire": item.get("receptionnaire"),


        "date_reception": item.get("date_reception"),


        "commentaire_reception": _pick(


            item, "commentaire_recep", "commentaire_reception"


        ),


        "etat_reception": _pick(item, "etat_recep", "etat_reception"),


        "date_prevue": item.get("date_prevue"),


        "poids_kg": _pick(item, "poids_kg", "poids"),


        "transporteur": item.get("transporteur"),


        "mode": _pick(item, "mode", "mode_transport"),


        "cout_transport": _pick(item, "cout_transport", "cout"),


        "created_at": item.get("created_at") or ts,


        "updated_at": item.get("updated_at") or ts,


    }





    q_prev = safe_int(normalized.get("quantite_prevue"))





    q_recu = safe_int(normalized.get("quantite_recue"))





    normalized["quantite_prevue"] = q_prev





    normalized["quantite_recue"] = q_recu





    poids_val = safe_float(normalized.get("poids_kg"))





    normalized["poids_kg"] = poids_val





    normalized["poids"] = poids_val





    cout_val = safe_float(normalized.get("cout_transport"))





    normalized["cout_transport"] = cout_val





    normalized["cout"] = cout_val





    if q_recu is not None and q_prev is not None:





        normalized["ecart"] = q_recu - q_prev





    else:





        normalized["ecart"] = safe_int(normalized.get("ecart"))





    conn = get_conn()





    c = conn.cursor()





    existing_cols = {


        row[1] for row in c.execute("PRAGMA table_info(envois)").fetchall()


    }





    cols_all = [


        "id",


        "type",


        "reference",


        "description",


        "expediteur",


        "destinataire",


        "adresse",


        "date_envoi",


        "statut",


        "quantite_prevue",


        "quantite_recue",


        "ecart",


        "receptionnaire",


        "date_reception",


        "commentaire_reception",


        "etat_reception",


        "date_prevue",


        "poids_kg",


        "poids",


        "transporteur",


        "mode",


        "cout_transport",


        "cout",


        "created_at",


        "updated_at",


    ]





    cols = [name for name in cols_all if name in existing_cols]





    values = [normalized.get(k) for k in cols]





    c.execute(


        f"""INSERT OR REPLACE INTO envois ({','.join(cols)})





             VALUES ({','.join(['?']*len(cols))})""",


        values,


    )





    conn.commit()





    conn.close()





    _queue(SUPABASE_TABLE_ENVOIS, "create", normalized["id"], normalized)





    return normalized["id"]








def is_admin(user) -> bool:





    if not user:





        return False





    try:





        name = (


            getattr(user, "name", None)


            or getattr(user, "username", None)


            or str(user)


            or ""


        ).lower()





        role = (


            getattr(user, "role", None) or getattr(user, "niveau", None) or ""


        ).lower()





        return name == "admin" or role == "admin" or str(user).lower() == "admin"





    except Exception:





        try:





            return str(user).lower() == "admin"





        except Exception:





            return False








def is_operateur(user) -> bool:


    """Best-effort operator detection.











    UI passes a username string; consider any non-admin/non-empty user as operator.





    If an object is passed, look at common attributes (role/niveau/username/name).





    """





    try:





        if is_admin(user):





            return False





        name = (


            (


                getattr(user, "name", None)


                or getattr(user, "username", None)


                or str(user)


                or ""


            )


            .strip()


            .lower()


        )





        role = getattr(user, "role", None) or getattr(user, "niveau", None) or ""





        role_l = str(role).strip().lower()





        if name in ("operateur", "opà©rateur", "operator"):





            return True





        if role_l in ("operateur", "opà©rateur", "operator"):





            return True





        # Fallback: treat any identified non-admin user string as operator





        return bool(name)





    except Exception:





        try:





            s = str(user or "").strip().lower()





            return bool(s) and s != "admin"





        except Exception:





            return False








def update_envoi(item_id: str, updates: dict, user: object | None = None):





    updates = dict(updates)





    ts = now()





    # Map possible french keys to db columns





    keymap = {


        "quantite_receptionnee": "quantite_recue",


        "commentaire_recep": "commentaire_reception",


        "etat_recep": "etat_reception",


        "poids": "poids_kg",


        "mode_transport": "mode",


        "cout": "cout_transport",


        "ref": "reference",


        "client": "expediteur",


    }





    canonical = {}





    for k, v in updates.items():





        canonical[keymap.get(k, k)] = v





    # Always bump updated_at





    canonical["updated_at"] = ts





    if "quantite_prevue" in canonical:





        canonical["quantite_prevue"] = safe_int(canonical["quantite_prevue"])





    if "quantite_recue" in canonical:





        canonical["quantite_recue"] = safe_int(canonical["quantite_recue"])





    if "poids_kg" in canonical:





        poids_val = safe_float(canonical["poids_kg"])





        canonical["poids_kg"] = poids_val





        canonical["poids"] = poids_val





    if "cout_transport" in canonical:





        cout_val = safe_float(canonical["cout_transport"])





        canonical["cout_transport"] = cout_val





        canonical["cout"] = cout_val





    if "ecart" in canonical:





        canonical["ecart"] = safe_int(canonical["ecart"])





    conn = get_conn()





    c = conn.cursor()





    # Fetch current row (to access quantite_prevue if needed)





    try:





        logging.getLogger(__name__).info(


            "Update request: id=%s, updates_keys=%s, user=%s",


            item_id,


            sorted(list(updates.keys())),


            getattr(user, "username", None) or getattr(user, "name", None) or str(user),


        )





    except Exception:





        pass





    cur = c.execute("SELECT * FROM envois WHERE id=:id", {"id": item_id}).fetchone()





    if not cur:





        conn.close()





        logging.getLogger(__name__).warning("Update skipped: not-found id=%s", item_id)





        return False, "not-found"





    # Extract current values from row for business rules





    try:





        current_ecart = float(


            cur.get("ecart", 0) if isinstance(cur, dict) else cur["ecart"]


        )





    except Exception:





        current_ecart = 0.0





    try:





        current_statut = (


            cur.get("statut") if isinstance(cur, dict) else cur["statut"]


        ) or ""





    except Exception:





        current_statut = ""





    try:





        current_qrec = (


            cur.get("quantite_recue")


            if isinstance(cur, dict)


            else cur["quantite_recue"]


        )





    except Exception:





        current_qrec = None





    try:





        current_drec = (


            cur.get("date_reception")


            if isinstance(cur, dict)


            else cur["date_reception"]


        )





    except Exception:





        current_drec = None





    # new_statut was previously used for local needs_admin; no longer required with central helper





    # Identify if this update is the initial reception (no previous reception recorded)





    try:





        had_no_reception = (


            current_drec is None or str(current_drec or "").strip() == ""


        ) and (current_qrec is None or float(current_qrec or 0) == 0.0)





    except Exception:





        had_no_reception = False





    # Determine if this update touches reception-related fields





    reception_fields = {


        "quantite_recue",


        "date_reception",


        "ecart",


        "receptionnaire",


        "etat_reception",


        "commentaire_reception",


        "statut",


    }





    touches_reception = any(k in reception_fields for k in (canonical.keys()))





    # Business rules via centralized helper





    # Determine action type for this update





    action = None





    if touches_reception and had_no_reception:





        action = "receive"





    elif touches_reception and not had_no_reception:





        action = "edit_after_reception"





    # else keep action None -> no admin requirement via helper





    if (user is not None) and (not is_admin(user)) and action:





        record_snapshot = {


            "statut": current_statut,


            "date_reception": current_drec,


            "ecart": current_ecart,


        }





        if requires_admin_for_record(record_snapshot, action):





            logging.getLogger(__name__).warning(


                "Update refused (%s) for non-admin: id=%s, user=%s",


                action,


                item_id,


                getattr(user, "username", None)


                or getattr(user, "name", None)


                or str(user),


            )





            conn.close()





            return False, "admin-required"





    # If receipt quantity is updated, recompute ecart using current or updated qprev





    try:





        qr_val = canonical.get("quantite_recue")





        qp_val = canonical.get("quantite_prevue")





        if qr_val is None and cur is not None:





            qr_val = cur["quantite_recue"]





        if qp_val is None and cur is not None:





            qp_val = cur["quantite_prevue"]





        qr_val = safe_int(qr_val)





        qp_val = safe_int(qp_val)





        if qr_val is not None and qp_val is not None:





            canonical["quantite_recue"] = qr_val





            if "quantite_prevue" not in canonical:





                canonical["quantite_prevue"] = qp_val





            canonical["ecart"] = qr_val - qp_val





    except Exception:





        pass





    # Build dynamic named-parameter UPDATE





    existing_cols = {


        row[1] for row in c.execute("PRAGMA table_info(envois)").fetchall()


    }





    filtered = {k: v for k, v in canonical.items() if k in existing_cols}





    if not filtered:





        conn.close()





        logging.getLogger(__name__).info(


            "Update skipped: no matching columns for id=%s", item_id


        )





        return False, "no-columns"





    missing = [k for k in canonical.keys() if k not in existing_cols]





    if missing:





        logging.getLogger(__name__).debug(


            "Ignored columns for update id=%s: %s", item_id, sorted(missing)


        )





    set_clauses = []





    params = {"id": item_id}





    for col, val in filtered.items():





        set_clauses.append(f"{col} = :{col}")





        params[col] = val





    if not set_clauses:





        conn.close()





        logging.getLogger(__name__).info(


            "Update skipped: no fields to update for id=%s", item_id


        )





        return False, "no-fields"





    sql = f"UPDATE envois SET {', '.join(set_clauses)} WHERE id = :id"





    c.execute(sql, params)





    affected = c.rowcount





    conn.commit()





    conn.close()





    try:





        logging.getLogger(__name__).info(


            "Update done: id=%s, fields=%s, affected=%s, user=%s",


            item_id,


            sorted(list(filtered.keys())),


            affected,


            getattr(user, "username", None) or getattr(user, "name", None) or str(user),


        )





    except Exception:





        pass





    _queue(SUPABASE_TABLE_ENVOIS, "update", item_id, canonical)





    # Note: SQLite may report affected=0 when values did not change; still a success.





    return True, None








def delete_envoi(item_id: str):





    conn = get_conn()





    c = conn.cursor()





    c.execute("DELETE FROM envois WHERE id=?", (item_id,))





    conn.commit()





    conn.close()





    _queue(SUPABASE_TABLE_ENVOIS, "delete", item_id, None)





    return True








def get_envois():





    conn = get_conn()





    c = conn.cursor()





    rows = [


        dict(r)


        for r in c.execute(


            """





            SELECT





              id,





              type,





              reference,





              description,





              expediteur,





              destinataire,





              adresse,





              date_envoi,





              statut,





              COALESCE(qte_prevue, quantite_prevue, 0) AS qte_prevue,





              COALESCE(qte_recue,  quantite_recue,  0) AS qte_recue,





              COALESCE(qte_recue,  quantite_recue,  0) - COALESCE(qte_prevue, quantite_prevue, 0) AS ecart,





              COALESCE(poids,      poids_kg,        0) AS poids,





              transporteur,





              mode,





              COALESCE(cout,       cout_transport,  0) AS cout





            FROM envois





            ORDER BY id DESC





            """


        )


    ]





    conn.close()





    return rows








def upsert_from_cloud(item: dict):





    # utilisà© par pull() pour rà©pliquer du cloud vers local





    return create_envoi(item) if not item.get("id") else update_envoi(item["id"], item)


