




"""





Diagnostic Supabase pour ROMA (SQLite ↔ Supabase)











- Vérifie SUPABASE_URL / SUPABASE_ANON_KEY





- Teste lecture (GET /rest/v1/envois)





- Si lecture OK, tente un INSERT minimal puis DELETE





- Interprète les codes HTTP: 200/401/403/404











Dépendances: python-dotenv, requests





"""





from __future__ import annotations

import os
import re
import time
import traceback
from typing import Any

import requests
from dotenv import dotenv_values, find_dotenv, load_dotenv


URL_RE = re.compile(r"^https://[a-z0-9-]+\.supabase\.co$")





TIMEOUT = 10  # seconds








def _mask_key(k: str | None) -> str:





    if not k:





        return ""





    if len(k) <= 8:





        return "***"





    return f"{k[:4]}…{k[-4:]}"








def _env() -> tuple[str | None, str | None]:





    # Charger .env et garder fallback direct si le shell n'injecte pas





    try:





        load_dotenv(find_dotenv(), override=True)





    except Exception:





        pass





    url = os.getenv("SUPABASE_URL")





    key = os.getenv("SUPABASE_ANON_KEY")





    if not url or not key:





        try:





            vals = dotenv_values()





            url = url or vals.get("SUPABASE_URL")





            key = key or vals.get("SUPABASE_ANON_KEY")





        except Exception:





            pass





    return url, key








def _headers(anon_key: str) -> dict[str, str]:





    return {


        "apikey": anon_key,


        "Authorization": f"Bearer {anon_key}",


        "Prefer": "count=exact",


        "Content-Type": "application/json",


    }








def _http_get(url: str, headers: dict[str, str]):





    try:





        r = requests.get(url, headers=headers, timeout=TIMEOUT)





        return r, None





    except requests.exceptions.SSLError as e:





        return None, f"SSL error: {e}"





    except requests.exceptions.ConnectTimeout:





        return None, "Connection timeout"





    except requests.exceptions.ReadTimeout:





        return None, "Read timeout"





    except requests.exceptions.ConnectionError as e:





        return None, f"Connection error: {e}"





    except Exception as e:





        return None, f"Unexpected error: {e}"








def _http_post(url: str, headers: dict[str, str], json_body: dict[str, Any]):





    try:





        r = requests.post(url, headers=headers, json=json_body, timeout=TIMEOUT)





        return r, None





    except Exception as e:





        return None, str(e)








def _http_delete(url: str, headers: dict[str, str]):





    try:





        r = requests.delete(url, headers=headers, timeout=TIMEOUT)





        return r, None





    except Exception as e:





        return None, str(e)








def diagnose() -> dict[str, Any]:





    url, anon = _env()





    report = {


        "URL": url or "",


        "URL_OK": False,


        "KEY_OK": bool(anon),


        "RLS_OK": None,


        "TABLE_OK": None,


        "INSERT_OK": None,


        "DELETE_OK": None,


        "details": [],


    }





    # URL checks





    if not url:





        report["details"].append("SUPABASE_URL manquant")





        return report





    base = url.rstrip("/")





    if not URL_RE.match(base):





        report["details"].append(


            "Format URL invalide (attendu https://<ref>.supabase.co)"


        )





        return report





    report["URL_OK"] = True





    if not anon:





        report["details"].append("SUPABASE_ANON_KEY manquant")





        return report





    rest = f"{base}/rest/v1"





    table = "envois"





    # 1) Lecture





    q = f"{rest}/{table}?select=id&limit=1"





    r, err = _http_get(q, _headers(anon))





    if err:





        report["details"].append(f"GET error: {err}")





        return report





    status = r.status_code





    if status == 200:





        report["TABLE_OK"] = True





        report["RLS_OK"] = True





        report["details"].append("Connexion OK (lecture)")





    elif status == 401:





        report["TABLE_OK"] = False





        report["RLS_OK"] = None





        report["details"].append("401: KEY invalide ou manquante")





        return report





    elif status == 403:





        report["TABLE_OK"] = True





        report["RLS_OK"] = False





        report["details"].append("403: RLS bloque (policies à créer)")





        return report





    elif status == 404:





        report["TABLE_OK"] = False





        report["RLS_OK"] = None





        report["details"].append("404: URL ou table/schéma incorrect")





        return report





    else:





        report["details"].append(f"GET status {status}: {r.text[:200]}")





        return report





    # 2) INSERT test





    ts = int(time.time())





    ref = f"TEST_CHATGPT_{ts}"





    insert_body = {


        "reference": ref,


        "qte_prevue": 0,


        "qte_recue": 0,


        "poids": 0,


    }





    ins_url = f"{rest}/{table}"





    headers = _headers(anon)





    headers["Prefer"] = headers.get("Prefer", "") + ",return=representation"





    r2, err2 = _http_post(ins_url, headers, insert_body)





    if err2:





        report["INSERT_OK"] = False





        report["details"].append(f"INSERT error: {err2}")





        return report





    if r2.status_code == 200 or r2.status_code == 201:





        report["INSERT_OK"] = True





        # Essayer d'extraire l'id pour DELETE





        inserted_id = None





        try:





            data = r2.json()





            if isinstance(data, list) and data:





                inserted_id = data[0].get("id") or data[0].get("uuid")





            elif isinstance(data, dict):





                inserted_id = data.get("id") or data.get("uuid")





        except Exception:





            pass





    elif r2.status_code == 401:





        report["INSERT_OK"] = False





        report["details"].append("401: KEY invalide pour INSERT")





        return report





    elif r2.status_code == 403:





        report["INSERT_OK"] = False





        report["details"].append("403: RLS bloque INSERT (ajouter policies)")





        return report





    elif r2.status_code == 400:





        report["INSERT_OK"] = False





        # Chercher colonnes NOT NULL





        try:





            msg = r2.text or ""





            missing = []





            # Common Postgres error pattern





            import re as _re





            for m in _re.finditer(r"null value in column \"([a-zA-Z0-9_]+)\"", msg):





                col = m.group(1)





                if col and col not in missing:





                    missing.append(col)





            if missing:





                report["details"].append(


                    "400: Contraintes NOT NULL manquantes: " + ", ".join(missing)


                )





            else:





                report["details"].append(f"400: {msg[:300]}")





        except Exception:





            report["details"].append("400: Bad Request")





        return report





    else:





        report["INSERT_OK"] = False





        report["details"].append(f"INSERT status {r2.status_code}: {r2.text[:200]}")





        return report





    # 3) DELETE test





    if report["INSERT_OK"]:





        if inserted_id:





            del_q = f"{rest}/{table}?id=eq.{inserted_id}"





        else:





            # fallback par reference





            del_q = f"{rest}/{table}?reference=eq.{ref}"





        r3, err3 = _http_delete(del_q, _headers(anon))





        if err3:





            report["DELETE_OK"] = False





            report["details"].append(f"DELETE error: {err3}")





        else:





            report["DELETE_OK"] = r3.status_code in (200, 204)





            if not report["DELETE_OK"]:





                report["details"].append(


                    f"DELETE status {r3.status_code}: {r3.text[:200]}"


                )





    return report








def _rls_template(table: str = "envois") -> str:





    return f"""





-- Activer RLS





alter table public.{table} enable row level security;











-- Autoriser lecture pour 'anon' (lecture publique)





create policy if not exists {table}_select_anon on public.{table}





for select to anon using (true);











-- Autoriser insertion pour 'authenticated' (ou `anon` si besoin)





create policy if not exists {table}_insert_auth on public.{table}





for insert to authenticated with check (true);











-- Optionnel: update/delete





-- create policy if not exists {table}_update_auth on public.{table}





-- for update to authenticated using (true) with check (true);





-- create policy if not exists {table}_delete_auth on public.{table}





-- for delete to authenticated using (true);





""".strip()








def main():





    url, key = _env()





    print("=== SUPABASE DIAGNOSE ===")





    print(f"URL: {url or '(absent)'}")





    print(f"ANON_KEY: {('présent ' + _mask_key(key)) if key else '(absent)'}")





    rep = diagnose()





    print()





    print("--- Résumé ---")





    print(f"URL_OK: {rep['URL_OK']}")





    print(f"KEY_OK: {rep['KEY_OK']}")





    print(f"RLS_OK: {rep['RLS_OK']}")





    print(f"TABLE_OK: {rep['TABLE_OK']}")





    print(f"INSERT_OK: {rep['INSERT_OK']}")





    print(f"DELETE_OK: {rep['DELETE_OK']}")





    print()





    for d in rep.get("details", []):





        print("-", d)





    # Si RLS bloque, afficher un template





    if rep.get("RLS_OK") is False:





        print()





        print("--- Policies SQL (exemple) ---")





        print(_rls_template("envois"))








if __name__ == "__main__":





    try:





        main()





    except Exception:





        print("Erreur inattendue:\n" + traceback.format_exc())


