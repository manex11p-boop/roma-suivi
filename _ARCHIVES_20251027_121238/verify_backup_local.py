import json
import os
import pathlib
import sys
from datetime import datetime


ROOT = pathlib.Path(__file__).resolve().parents[1]





sys.path.insert(0, str(ROOT))








def _latest_backup_dir(root: pathlib.Path) -> pathlib.Path | None:





    bdir = root / "_backups"





    if not bdir.exists():





        return None





    candidates = sorted(


        bdir.glob("*_backup_*"), key=lambda p: p.stat().st_mtime, reverse=True


    )





    return candidates[0] if candidates else None








def _check_structure(backup: pathlib.Path) -> dict:





    checks = {}





    expected = ["src", ".vscode"]





    for name in expected:





        p = backup / name





        checks[f"exists:{name}"] = "OK" if p.exists() else "MISSING"





    file_count = sum(1 for _ in backup.rglob("*") if _.is_file())





    checks["files>=20"] = "OK" if file_count >= 20 else f"LOW:{file_count}"





    return checks








def main():





    os.makedirs(ROOT / "_backups", exist_ok=True)





    # Crée une nouvelle sauvegarde





    # Import inside main to allow sys.path adjustment first





    import backup_project  # doit exposer backup_project.backup_project()





    backup_project.backup_project()





    latest = _latest_backup_dir(ROOT)





    if latest is None:





        print(


            json.dumps(


                {"status": "ERROR", "message": "Aucun dossier _backups trouvé"},


                ensure_ascii=False,


            )


        )





        raise SystemExit(2)





    checks = _check_structure(latest)





    status = "OK" if all(v == "OK" for v in checks.values()) else "WARN"





    out = {


        "status": status,


        "latest_backup": str(latest),


        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),


        "checks": checks,


    }





    print(json.dumps(out, indent=2, ensure_ascii=False))





    raise SystemExit(0 if status == "OK" else 1)








if __name__ == "__main__":





    main()


