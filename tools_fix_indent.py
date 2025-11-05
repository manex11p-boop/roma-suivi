import pathlib
import re


root = pathlib.Path(".")

py_files = [p for p in root.rglob("*.py") if ".venv" not in p.parts]


def fix_one(path: pathlib.Path):

    txt = path.read_text(encoding="utf-8", errors="ignore")

    # Convertir les tabs en tête de ligne -> 4 espaces par tab

    def repl_leading_tabs(m):

        tabs = m.group(1)

        return " " * (len(tabs) * 4)

    txt = re.sub(r"^(\t+)", repl_leading_tabs, txt, flags=re.M)

    # Convertir tabs internes (rare) -> 4 espaces

    txt = txt.replace("\t", "    ")

    # Supprimer espaces fin de ligne

    txt = re.sub(r"[ \t]+(\r?\n)", r"\1", txt)

    # Normaliser EOL en CRLF pour Windows (optionnel)

    txt = txt.replace("\r\n", "\n").replace("\r", "\n").replace("\n", "\r\n")

    path.write_text(txt, encoding="utf-8")


for f in py_files:

    try:

        fix_one(f)

    except Exception as e:

        print("FIX-INDENT FAIL:", f, e)

print("OK - Tabs converted and trailing spaces trimmed.")
