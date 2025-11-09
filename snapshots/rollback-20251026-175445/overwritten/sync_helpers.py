




"""





Helper pour marquer automatiquement synced=0 lors des opà©rations SQLite.











Usage dans l'app:





    from src.sync.sync_helpers import mark_for_sync, get_device_id











    # Aprà¨s INSERT





    mark_for_sync(conn, envoi_id)











    # Aprà¨s UPDATE





    mark_for_sync(conn, envoi_id)











    # Soft DELETE





    soft_delete(conn, envoi_id)





"""








import sqlite3
import time
from pathlib import Path


# Device ID (UUID persistà©)





_device_id_file = Path(__file__).resolve().parents[2] / ".device_id"








def get_device_id() -> str:


    """Rà©cupà¨re ou gà©nà¨re l'UUID du device."""





    if _device_id_file.exists():





        return _device_id_file.read_text(encoding="utf-8").strip()





    import uuid





    did = str(uuid.uuid4())





    _device_id_file.write_text(did, encoding="utf-8")





    return did








def mark_for_sync(conn: sqlite3.Connection, envoi_id: str):


    """





    Marque un envoi comme non synchronisà© (synced=0, updated_at=now).











    Args:





        conn: Connexion SQLite





        envoi_id: ID de l'envoi à  marquer





    """





    conn.execute(


        "UPDATE envois SET synced=0, updated_at=?, device_id=? WHERE id=?",


        (time.time(), get_device_id(), envoi_id),


    )








def soft_delete(conn: sqlite3.Connection, envoi_id: str):


    """





    Suppression logique d'un envoi (deleted_at=now, synced=0).











    Args:





        conn: Connexion SQLite





        envoi_id: ID de l'envoi à  supprimer





    """





    now = time.time()





    conn.execute(


        "UPDATE envois SET deleted_at=?, synced=0, updated_at=?, device_id=? WHERE id=?",


        (now, now, get_device_id(), envoi_id),


    )








def create_with_sync(conn: sqlite3.Connection, envoi_data: dict) -> str:


    """





    Crà©e un envoi et le marque automatiquement synced=0.











    Args:





        conn: Connexion SQLite





        envoi_data: Dict avec les champs de l'envoi (sans id, synced, updated_at, device_id)











    Returns:





        L'ID de l'envoi crà©à©





    """





    import uuid





    envoi_id = str(uuid.uuid4())





    now = time.time()





    device_id = get_device_id()





    # Colonnes communes





    cols = list(envoi_data.keys()) + ["id", "synced", "updated_at", "device_id"]





    vals = list(envoi_data.values()) + [envoi_id, 0, now, device_id]





    placeholders = ",".join("?" * len(cols))





    conn.execute(f"INSERT INTO envois ({','.join(cols)}) VALUES ({placeholders})", vals)





    return envoi_id








def update_with_sync(conn: sqlite3.Connection, envoi_id: str, updates: dict):


    """





    Met à  jour un envoi et le marque automatiquement synced=0.











    Args:





        conn: Connexion SQLite





        envoi_id: ID de l'envoi





        updates: Dict avec les champs à  mettre à  jour





    """





    # Ajouter les champs de sync





    updates_full = {


        **updates,


        "synced": 0,


        "updated_at": time.time(),


        "device_id": get_device_id(),


    }





    set_clause = ", ".join(f"{k}=?" for k in updates_full.keys())





    vals = list(updates_full.values()) + [envoi_id]





    conn.execute(f"UPDATE envois SET {set_clause} WHERE id=?", vals)


