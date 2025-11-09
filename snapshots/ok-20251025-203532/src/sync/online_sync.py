




# src/sync/online_sync.py





"""





Service de synchronisation bidirectionnelle entre SQLite local et Supabase.











Fonctionnalità©s:





- Push: envoie les lignes locales non synchronisà©es (synced=0) vers Supabase





- Pull: rà©cupà¨re les modifications distantes depuis le dernier pull





- Soft delete: gà¨re deleted_at pour suppression logique





- Device tracking: chaque device a un UUID persistant





- Thread automatique: tourne en background avec dà©tection connectività©





"""





from __future__ import annotations

import json
import pathlib
import sqlite3
import sys
import threading
import time
from typing import Any

from src.config import db_file


ROOT = pathlib.Path(__file__).resolve().parents[2]





if str(ROOT) not in sys.path:





    sys.path.insert(0, str(ROOT))








def get_db_path():


    """Helper pour obtenir le chemin de la DB SQLite."""





    return str(db_file())








# ---- Supabase client helper ----








_supa_client = None








def get_supa():


    """Lazy initialization du client Supabase."""





    global _supa_client





    if _supa_client is None:





        from src.supabase_client import SupabaseClient





        _supa_client = SupabaseClient()





    return _supa_client








# ---- Utilities ----








def now_s() -> float:


    """Current time in seconds (epoch)."""





    return time.time()








def ensure_columns():


    """





    Ajoute les colonnes de tracking si elles n'existent pas:





    - synced: 0=à  pousser, 1=synchronisà©





    - updated_at: epoch seconds de la dernià¨re modification





    - deleted_at: epoch seconds de la suppression logique (NULL si actif)





    - device_id: UUID du device ayant modifià© la ligne





    """





    with sqlite3.connect(get_db_path()) as c:





        cur = c.cursor()





        cur.execute("PRAGMA table_info(envois)")





        cols = {r[1] for r in cur.fetchall()}





        alters = []





        if "synced" not in cols:





            alters.append("ALTER TABLE envois ADD COLUMN synced INTEGER DEFAULT 0")





        if "updated_at" not in cols:





            alters.append(


                "ALTER TABLE envois ADD COLUMN updated_at REAL NOT NULL DEFAULT (strftime('%s','now'))"


            )





        if "deleted_at" not in cols:





            alters.append("ALTER TABLE envois ADD COLUMN deleted_at REAL NULL")





        if "device_id" not in cols:





            alters.append("ALTER TABLE envois ADD COLUMN device_id TEXT")





        for sql in alters:





            cur.execute(sql)





        c.commit()








def get_device_id() -> str:


    """





    Rà©cupà¨re ou gà©nà¨re un UUID unique par device.





    Persistà© dans .device_id à  la racine du workspace.





    """





    import uuid





    tag_file = ROOT / ".device_id"





    if tag_file.exists():





        return tag_file.read_text(encoding="utf-8").strip()





    did = str(uuid.uuid4())





    tag_file.write_text(did, encoding="utf-8")





    return did








DEVICE_ID = get_device_id()








# ---- PUSH (local -> Supabase) ----








# Colonnes locales à  synchroniser (mapping vers Supabase public.envois)





# Note: Utilise qte_prevue/qte_recue (colonnes normalisà©es)





PUSH_COLS = """





id, reference, type, description, expediteur, destinataire, statut, etat_reception,





date_envoi, date_reception, poids, transporteur, mode, cout,





device_id, updated_at, deleted_at,





qte_prevue, qte_recue, ecart, delai_calcule, receptionnaire,





commentaire_reception, date_prevue





"""








def pull_unsynced(limit=500) -> list[dict[str, Any]]:


    """Rà©cupà¨re les lignes locales non synchronisà©es (synced=0)."""





    with sqlite3.connect(get_db_path()) as c:





        c.row_factory = sqlite3.Row





        # Sà©lectionner toutes les colonnes nà©cessaires





        q = f"SELECT {PUSH_COLS} FROM envois WHERE IFNULL(synced,0)=0 ORDER BY updated_at ASC LIMIT ?"





        return [dict(r) for r in c.execute(q, (limit,)).fetchall()]








def mark_synced(ids: list[str]):


    """Marque les lignes comme synchronisà©es (synced=1)."""





    if not ids:





        return





    with sqlite3.connect(get_db_path()) as c:





        q = "UPDATE envois SET synced=1 WHERE id IN ({})".format(",".join("?" * len(ids)))





        c.execute(q, ids)





        c.commit()








def push_batch(rows: list[dict[str, Any]]) -> int:


    """





    Pousse un batch de lignes vers Supabase (upsert) en utilisant save_envoi_to_supabase().





    Si deleted_at est non NULL, la ligne est quand même poussà©e (soft delete).





    """





    from src.sync.sync_supabase import save_envoi_to_supabase





    pushed = 0





    for r in rows:





        try:





            # Utiliser la nouvelle fonction qui gà¨re tous les mappings et validations





            save_envoi_to_supabase(r)





            pushed += 1





        except Exception as e:





            print(f"[sync] push error for {r.get('id')}: {e}")





    mark_synced([r["id"] for r in rows])





    return pushed








# ---- PULL (Supabase -> local) ----








def get_last_pull_ts_file() -> pathlib.Path:


    """Fichier persistant le timestamp du dernier pull."""





    return ROOT / "_sync_last_pull.json"








def get_last_pull_ts() -> float:


    """Rà©cupà¨re le timestamp du dernier pull (0 si jamais fait)."""





    f = get_last_pull_ts_file()





    if not f.exists():





        return 0.0





    try:





        return float(json.loads(f.read_text()).get("ts", 0.0))





    except Exception:





        return 0.0








def set_last_pull_ts(ts: float):


    """Enregistre le timestamp du dernier pull."""





    get_last_pull_ts_file().write_text(json.dumps({"ts": ts}), encoding="utf-8")








def apply_remote(rows: list[dict[str, Any]]) -> int:


    """





    Applique les modifications distantes localement (upsert).





    Si deleted_at est non NULL, supprime la ligne localement.





    Marque les lignes comme synced=1.





    """





    changed = 0





    with sqlite3.connect(get_db_path()) as c:





        c.row_factory = sqlite3.Row





        cur = c.cursor()





        for r in rows:





            # uuid dans Supabase est stockà© comme "id" localement





            local_id = r.get("uuid") or r.get("id")





            if not local_id:





                continue





            if r.get("deleted_at"):





                # Soft delete distant -> suppression locale





                cur.execute("DELETE FROM envois WHERE id=?", (local_id,))





                changed += cur.rowcount





                continue





            # Mapping Supabase †’ local (colonnes exactes)





            r_mapped = {


                "id": local_id,


                "reference": r.get("reference"),


                "type": r.get("type"),


                "description": r.get("description"),


                "expediteur": r.get("expediteur"),


                "destinataire": r.get("destinataire"),


                "statut": r.get("statut"),


                "etat_reception": r.get("etat_reception"),


                "date_envoi": r.get("date_envoi"),


                "date_reception": r.get("date_reception"),


                "poids_kg": r.get("poids"),  # Supabase poids †’ local poids_kg


                "transporteur": r.get("transporteur"),


                "quantite_prevue": r.get(


                    "qte_prev"


                ),  # Supabase qte_prev †’ local quantite_prevue


                "quantite_receptionnee": r.get(


                    "qte_recue"


                ),  # Supabase qte_recue †’ local quantite_receptionnee


                "ecart": r.get("ecart"),


                "delai_calcule": r.get("delai_calcule"),


                "receptionnaire": r.get("receptionnaire"),


                "commentaire_reception": r.get("commentaire_reception"),


                "date_prevue": r.get("date_prevue"),


                "updated_at": r.get("updated_at"),


                "deleted_at": r.get("deleted_at"),


            }





            cols = list(r_mapped.keys())





            placeholders = ",".join("?" * len(cols))





            # INSERT avec ON CONFLICT DO UPDATE





            update_sets = ", ".join(f"{k}=excluded.{k}" for k in cols if k != "id")





            cur.execute(


                f"INSERT INTO envois ({','.join(cols)}) VALUES ({placeholders}) "


                f"ON CONFLICT(id) DO UPDATE SET {update_sets}",


                tuple(r_mapped.get(k) for k in cols),


            )





            # Marquer comme synchronisà© (donnà©es du serveur)





            cur.execute("UPDATE envois SET synced=1 WHERE id=?", (local_id,))





            changed += 1





        c.commit()





    return changed








def pull_remote_since() -> int:


    """





    Pull les modifications distantes depuis le dernier pull.





    Filtre par updated_at > last_ts (stratà©gie last-write-wins).





    Lit depuis public.envois (PAS envois_vue) avec colonnes Supabase exactes.





    """





    last_ts = get_last_pull_ts()





    supa = get_supa()





    # Colonnes Supabase à  rà©cupà©rer (noms exacts de public.envois)





    # Note: uuid dans Supabase, mais localement stockà© comme "id"





    q = (


        "uuid, reference, type, description, expediteur, destinataire, statut, etat_reception, "


        "date_envoi, date_reception, poids, transporteur, qte_prev, qte_recue, ecart, "


        "delai_calcule, receptionnaire, commentaire_reception, date_prevue, updated_at, deleted_at"


    )





    try:





        # Utiliser rest_select de SupabaseClient





        # Note: Supabase REST API filtre avec gte (greater than or equal)





        if last_ts <= 0:





            rows = supa.rest_select("envois", select=q, limit=2000)





        else:





            # Filtre personnalisà© via params (Supabase REST API syntax)





            rows = supa.rest_select(


                "envois",


                select=q,


                limit=2000,


                params={"updated_at": f"gte.{last_ts}"},


            )





        changed = apply_remote(rows or [])





        set_last_pull_ts(now_s())





        return changed





    except Exception as e:





        print(f"[sync] pull error: {e}")





        return 0








# ---- API publique ----








class OnlineSync:


    """





    Service de synchronisation bidirectionnelle.











    Usage:





        sync = OnlineSync(interval=10)





        sync.run_once()  # Sync manuelle





        sync.start_background(is_online_callable)  # Sync auto





    """





    def __init__(self, interval=10):


        """





        Args:





            interval: Intervalle en secondes entre les syncs automatiques





        """





        self.interval = interval





        self._stop = False





        ensure_columns()





    def run_once(self) -> dict:


        """





        Effectue une synchronisation complà¨te (push + pull).











        Returns:





            {"pushed": int, "pulled": int}





        """





        out = {"pushed": 0, "pulled": 0}





        # Push local -> Supabase





        rows = pull_unsynced()





        if rows:





            out["pushed"] = push_batch(rows)





        # Pull Supabase -> local





        out["pulled"] = pull_remote_since()





        return out





    def start_background(self, is_online_callable, on_tick=None):


        """





        Dà©marre la sync en background (thread daemon).











        Args:





            is_online_callable: Fonction retournant bool (True si connectà©)





            on_tick: Callback optionnel appelà© aprà¨s chaque sync avec rà©sultat dict











        Returns:





            Thread instance





        """





        def loop():





            while not self._stop:





                try:





                    if is_online_callable():





                        res = self.run_once()





                        if on_tick:





                            on_tick(res)





                except Exception as e:





                    print(f"[sync] error: {e}")





                time.sleep(self.interval)





        th = threading.Thread(target=loop, daemon=True)





        th.start()





        return th





    def stop(self):


        """Arrête le thread de sync background."""





        self._stop = True


