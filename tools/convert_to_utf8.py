import pathlib


ROOT = pathlib.Path(".")

FILES = [
    p
    for p in ROOT.rglob("*")
    if p.suffix.lower() in {".py", ".ui", ".md", ".txt", ".csv", ".json"} and ".venv" not in p.parts
]


# mapping de corrections simples (ex: rien, à  é, etc.)

REPL = {
    "à": "é",
    "à": "è",
    "ê": "ê",
    "à": "ë",
    "à": "",
    "à": "à",
    "à": "ù",
    "à": "û",
    "à": "ç",
    "à": "É",
    "Ê": "Ê",
    "à": "À",
    "à": "Ù",
    "Î": "Î",
    "Ì": "Ì",
    "": "'",
    "": "",
}


def to_utf8(path: pathlib.Path):

    raw = path.read_bytes()

    # essaye de deviner : si déjà utf8, on garde; sinon, tenter cp1252->utf8

    try:

        txt = raw.decode("utf-8")

    except UnicodeDecodeError:

        try:

            txt = raw.decode("cp1252")

        except UnicodeDecodeError:

            txt = raw.decode("latin1", errors="replace")

    # corrections heuristiques

    for k, v in REPL.items():

        txt = txt.replace(k, v)

    # sauver en utf-8 (sans BOM)

    path.write_text(txt, encoding="utf-8")


for f in FILES:

    try:

        to_utf8(f)

    except Exception as e:

        print("ENCODING-SKIP", f, e)


print("OK - converted to UTF-8 without BOM.")
