




import os
import shutil
from datetime import datetime


# Ignore basenames/globs (applied per-directory)





IGNORE_PATTERNS = (


    "_backups",  # avoid backing up backups


    ".venv*",  # skip Python venvs


    "venv*",


    "__pycache__",


    "*.pyc",


    "*.log",


    ".git",


    ".vscode",  # ignore whole VS Code folder (pattern matches directory name)


    ".mypy_cache",


    ".pytest_cache",


    ".DS_Store",


)








def backup_project():





    project_root = os.path.dirname(os.path.abspath(__file__))





    # script is in scripts/, so project root is its parent





    project_root = os.path.abspath(os.path.join(project_root, os.pardir))





    backups_dir = os.path.join(project_root, "_backups")





    os.makedirs(backups_dir, exist_ok=True)





    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")





    # Nom lisible incluant le nom du dossier courant





    project_name = os.path.basename(project_root.rstrip(os.sep)) or "project"





    backup_name = f"{project_name}_backup_{timestamp}"





    backup_path = os.path.join(backups_dir, backup_name)





    # Sà©curità© : ne pas sauvegarder si le dossier existe dà©jà  (trà¨s improbable)





    if os.path.exists(backup_path):





        raise SystemExit(f"Backup dà©jà  prà©sent : {backup_path}")





    shutil.copytree(


        project_root,


        backup_path,


        ignore=shutil.ignore_patterns(*IGNORE_PATTERNS),


        dirs_exist_ok=False,


    )





    # Petit fichier marqueur avec l€™heure et la source





    with open(


        os.path.join(backup_path, "_BACKUP_INFO.txt"), "w", encoding="utf-8"


    ) as f:





        f.write(


            f"Backup crà©à© le {timestamp}\nSource: {project_root}\nIgnorà©s: {', '.join(IGNORE_PATTERNS)}\n"


        )





    print(f"œ… Sauvegarde crà©à©e : {backup_path}")








if __name__ == "__main__":





    backup_project()


