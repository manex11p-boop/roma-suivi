import os


# Configuration

SEARCH_PATTERNS = {
    "main_files": "main*.py",
    "main_blocks": r"if __name__ == .__main__.:",
    "qapp_instances": "QApplication",
    "backup_files": ["*.BAK*", "*AUTOFIX*", "*copy*", "*copie*", "*_OLD*", "*_backup*"],
}


def find_files(root_dir, patterns, file_type_label):

    print(f"--- Searching for {file_type_label} ---")

    if isinstance(patterns, list):

        for pattern in patterns:

            os.system(
                f"powershell -Command \"Get-ChildItem -Path '{root_dir}' -Recurse -File -Include '{pattern}' | Select-Object FullName | Sort-Object FullName\""
            )

    else:

        os.system(
            f"powershell -Command \"Get-ChildItem -Path '{root_dir}' -Recurse -File -Include '{patterns}' | Select-Object FullName | Sort-Object FullName\""
        )

    print("-" * (len(file_type_label) + 18))

    print("")


def find_strings_in_files(root_dir, pattern, search_label):

    print(f"--- Searching for {search_label} ---")

    os.system(
        f"powershell -Command \"Get-ChildItem -Path '{root_dir}' -Recurse -Filter *.py | Select-String -Pattern '{pattern}' | Sort-Object Path\""
    )

    print("-" * (len(search_label) + 18))

    print("")


def main():

    workspace_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

    print(f"Running audit in: {workspace_root}")

    # 1. Find main*.py files

    find_files(workspace_root, SEARCH_PATTERNS["main_files"], "main*.py files")

    # 2. Find __main__ blocks

    find_strings_in_files(
        workspace_root, SEARCH_PATTERNS["main_blocks"], "__main__ blocks"
    )

    # 3. Find QApplication instances

    find_strings_in_files(
        workspace_root, SEARCH_PATTERNS["qapp_instances"], "QApplication instances"
    )

    # 4. Find backup files

    find_files(workspace_root, SEARCH_PATTERNS["backup_files"], "Backup files")


if __name__ == "__main__":

    main()
