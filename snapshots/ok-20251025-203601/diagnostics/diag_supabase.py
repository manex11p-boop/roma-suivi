




"""





Script de diagnostic complet Supabase pour ROMA.





Gà©nà¨re un rapport Markdown dà©taillà©.





"""








import sys
import time
from datetime import datetime
from pathlib import Path


# Add project root





sys.path.insert(0, str(Path(__file__).parent.parent))








from src.supabase_client import (
    ENVOIS_COLUMNS,
    SUPABASE_ANON_KEY,
    SUPABASE_SERVICE_ROLE_KEY,
    SUPABASE_URL,
    get_client,
    get_table_columns,
    healthcheck,
)


def mask_key(key: str) -> str:


    """Masque une clà© API pour affichage sà©curisà©."""





    if not key:





        return "Œ MANQUANT"





    return f"{key[:20]}...{key[-10:]}"








def run_diagnostic():


    """Exà©cute le diagnostic complet et retourne un rapport."""





    report_lines = []





    report_lines.append("# ðŸ” Rapport de diagnostic Supabase ROMA")





    report_lines.append(


        f"\n**Gà©nà©rà© le:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"


    )





    # 1. Configuration





    report_lines.append("## 1ï¸ƒ£ Configuration")





    report_lines.append(f"- **SUPABASE_URL:** `{SUPABASE_URL or 'Œ MANQUANT'}`")





    report_lines.append(f"- **SUPABASE_ANON_KEY:** `{mask_key(SUPABASE_ANON_KEY)}`")





    report_lines.append(


        f"- **SUPABASE_SERVICE_ROLE_KEY:** `{mask_key(SUPABASE_SERVICE_ROLE_KEY)}`"


    )





    report_lines.append("")





    if not SUPABASE_URL or not SUPABASE_ANON_KEY:





        report_lines.append("Œ **ERREUR CRITIQUE:** Credentials Supabase manquants!\n")





        return "\n".join(report_lines), False





    # 2. Test connexion avec ANON





    report_lines.append("## 2ï¸ƒ£ Test connexion (ANON_KEY)")





    ok_anon, lat_anon, err_anon = healthcheck(use_service_role=False)





    if ok_anon:





        report_lines.append(


            f"œ… **Connexion rà©ussie** - Latence: **{lat_anon:.1f} ms**"


        )





        if lat_anon > 1500:





            report_lines.append(f"š ï¸  *Latence à©levà©e (>{1500}ms)*")





    else:





        report_lines.append(f"Œ **à‰chec connexion:** `{err_anon}`")





    report_lines.append("")





    # 3. Test connexion avec SERVICE_ROLE





    if SUPABASE_SERVICE_ROLE_KEY:





        report_lines.append("## 3ï¸ƒ£ Test connexion (SERVICE_ROLE_KEY)")





        ok_svc, lat_svc, err_svc = healthcheck(use_service_role=True)





        if ok_svc:





            report_lines.append(


                f"œ… **Connexion rà©ussie** - Latence: **{lat_svc:.1f} ms**"


            )





        else:





            report_lines.append(f"Œ **à‰chec connexion:** `{err_svc}`")





        report_lines.append("")





    else:





        report_lines.append("## 3ï¸ƒ£ Test connexion (SERVICE_ROLE_KEY)")





        report_lines.append(


            "š ï¸  **SERVICE_ROLE_KEY non dà©fini** - Utilisation de ANON_KEY pour sync"


        )





        report_lines.append("")





    # 4. Schà©ma table envois





    report_lines.append("## 4ï¸ƒ£ Schà©ma table `public.envois`")





    detected_cols = get_table_columns("envois")





    if detected_cols:





        report_lines.append(f"ðŸ“‹ **Colonnes dà©tectà©es ({len(detected_cols)}):**")





        for col in detected_cols:





            status = "œ…" if col in ENVOIS_COLUMNS else "š ï¸ "





            report_lines.append(f"  {status} `{col}`")





        # Colonnes manquantes





        missing = [c for c in ENVOIS_COLUMNS if c not in detected_cols]





        if missing:





            report_lines.append(f"\nŒ **Colonnes manquantes ({len(missing)}):**")





            for col in missing:





                report_lines.append(f"  - `{col}`")





        else:





            report_lines.append(


                "\nœ… **Toutes les colonnes requises sont prà©sentes**"


            )





    else:





        report_lines.append(


            "Œ **Impossible de rà©cupà©rer le schà©ma** (table vide ou inaccessible)"


        )





    report_lines.append("")





    # 5. Test à©criture (rollback)





    report_lines.append("## 5ï¸ƒ£ Test à©criture (INSERT + ROLLBACK)")





    try:





        client = get_client(service=bool(SUPABASE_SERVICE_ROLE_KEY))





        test_payload = {


            "type": "Test",


            "expediteur": "Diagnostic",


            "destinataire": "System",


            "date_envoi": datetime.now().date().isoformat(),


            "statut": "En attente",


            "qte_prevue": 1,


        }





        # On fait un upsert puis on le supprime





        t0 = time.time()





        result = client.rest_upsert("envois", test_payload, on_conflict="id")





        insert_time = (time.time() - t0) * 1000





        if result and len(result) > 0:





            test_id = result[0]["id"]





            report_lines.append(


                f"œ… **UPSERT rà©ussi** ({insert_time:.1f}ms) - ID: `{test_id}`"


            )





            # Nettoyage





            client.rest_delete("envois", filter=f"id=eq.{test_id}")





            report_lines.append("œ… **DELETE nettoyage** - Test row supprimà©e")





        else:





            report_lines.append("Œ **UPSERT à©chouà©** - Aucune donnà©e retournà©e")





    except Exception as e:





        report_lines.append(


            f"Œ **à‰chec test à©criture:** `{type(e).__name__}: {str(e)}`"


        )





        report_lines.append("\n**Causes possibles:**")





        report_lines.append("- RLS activà© et politique bloque INSERT")





        report_lines.append("- Colonnes obligatoires manquantes")





        report_lines.append("- SERVICE_ROLE_KEY requis")





    report_lines.append("")





    # 6. Recommandations





    report_lines.append("## 6ï¸ƒ£ Recommandations")





    # Check latency





    if ok_anon and lat_anon < 500:





        report_lines.append("œ… Latence excellente (<500ms)")





    elif ok_anon and lat_anon < 1500:





        report_lines.append("š ï¸  Latence acceptable (500-1500ms)")





    elif ok_anon:





        report_lines.append(


            "š ï¸  Latence à©levà©e (>1500ms) - Performance dà©gradà©e"


        )





    # Check SERVICE_ROLE





    if not SUPABASE_SERVICE_ROLE_KEY:





        report_lines.append(


            "š ï¸  **Ajouter SUPABASE_SERVICE_ROLE_KEY dans .env** pour bypass RLS"


        )





    # Check missing columns





    if detected_cols:





        missing = [c for c in ENVOIS_COLUMNS if c not in detected_cols]





        if missing:





            report_lines.append(


                f"Œ **Exà©cuter migration SQL** pour ajouter colonnes manquantes: {', '.join(missing)}"


            )





    report_lines.append("")





    report_lines.append("---")





    report_lines.append("*Fin du rapport*")





    # Dà©terminer si diagnostic global OK





    success = ok_anon and (


        not detected_cols


        or len([c for c in ENVOIS_COLUMNS if c not in detected_cols]) == 0


    )





    return "\n".join(report_lines), success








if __name__ == "__main__":





    print("=" * 80)





    print("ðŸ” DIAGNOSTIC SUPABASE ROMA")





    print("=" * 80)





    print()





    report, success = run_diagnostic()





    # Afficher dans console





    print(report)





    print()





    # Sauvegarder rapport





    report_file = Path(__file__).parent / "last_supabase_report.md"





    report_file.write_text(report, encoding="utf-8")





    print("=" * 80)





    if success:





        print("œ… DIAGNOSTIC Rà‰USSI")





    else:





        print("š ï¸  DIAGNOSTIC AVEC AVERTISSEMENTS - Voir rapport")





    print(f"ðŸ“„ Rapport sauvegardà©: {report_file}")





    print("=" * 80)





    sys.exit(0 if success else 1)


