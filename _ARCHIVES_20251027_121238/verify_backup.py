import json
import os
import pathlib
import sys
import time
from datetime import datetime


PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[1]





BACKUPS_DIR = PROJECT_ROOT / "_backups"





REPORT = BACKUPS_DIR / "last_check.json"








REQUIRED_HINTS = ["src", ".vscode"]  # indices attendus dans un snapshot sain








def latest_backup_path():





    if not BACKUPS_DIR.exists():





        return None





    cands = sorted(


        [p for p in BACKUPS_DIR.iterdir() if p.is_dir()],


        key=lambda p: p.stat().st_mtime,


        reverse=True,


    )





    return cands[0] if cands else None








def run_backup_if_needed():





    before = latest_backup_path()





    os.chdir(PROJECT_ROOT)





    # Lance une sauvegarde (tolère l’échec si le script n’existe pas)





    if (PROJECT_ROOT / "backup_project.py").exists():





        os.system(


            f"{sys.executable} backup_project.py > NUL 2>&1"


            if os.name == "nt"


            else f"{sys.executable} backup_project.py >/dev/null 2>&1"


        )





    time.sleep(0.5)





    after = latest_backup_path()





    return before, after








def sanity_check(path: pathlib.Path):





    ok = path and path.exists() and path.is_dir()





    details = {"exists": bool(ok)}





    hints = []





    if ok:





        # Cherche quelques éléments structurants





        for hint in REQUIRED_HINTS:





            hints.append(hint if (path / hint).exists() else f"!missing:{hint}")





    details["hints"] = hints





    details["ok_hints"] = (


        all(not h.startswith("!missing:") for h in hints) if hints else False


    )





    return details








def main():





    BACKUPS_DIR.mkdir(exist_ok=True)





    before, after = run_backup_if_needed()





    status = {


        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),


        "project_root": str(PROJECT_ROOT),


        "before": str(before) if before else None,


        "after": str(after) if after else None,


        "created_new_snapshot": (after is not None and after != before),


    }





    target = after or before





    status["target_checked"] = str(target) if target else None





    status["sanity"] = (


        sanity_check(target)


        if target


        else {"exists": False, "hints": [], "ok_hints": False}


    )





    REPORT.parent.mkdir(exist_ok=True)





    with open(REPORT, "w", encoding="utf-8") as f:





        json.dump(status, f, indent=2, ensure_ascii=False)





    # Sortie console résumée





    ok = status["sanity"]["exists"] and status["sanity"]["ok_hints"]





    print(("✅" if ok else "❌") + " Vérification backup")





    print(json.dumps(status, indent=2, ensure_ascii=False))





    sys.exit(0 if ok else 1)








if __name__ == "__main__":





    main()


