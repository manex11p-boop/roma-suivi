import sys

import unicodedata

from pathlib import Path


COMMON_REPLACEMENTS = {
    "\u2018": "'",  # left single quote
    "\u2019": "'",  # right single quote / apostrophe
    "\u201c": '"',  # left double quote
    "\u201d": '"',  # right double quote
    "\u00ab": '"',  # guillemet left
    "\u00bb": '"',  # guillemet right
    "\u2013": "-",  # en dash
    "\u2014": "-",  # em dash
    "\u2026": "...",  # ellipsis
    "\u00a0": " ",  # nbsp -> space
}


# Typical mojibake seen in the repo (UTF-8 bytes interpreted as cp1252)

MOJIBAKE_FIXES = {
    "à©": "é",
    "à¨": "è",
    "ê": "ê",
    "à«": "ë",
    "à": "à",
    "à¢": "",
    "à¤": "ä",
    "à¹": "ù",
    "à»": "û",
    "à¼": "ü",
    "à§": "ç",
    "à‰": "É",
    "à€": "À",
    "Ê": "Ê",
    "à‹": "Ë",
    "àš": "Ú",
    "àœ": "Ü",
    "": "'",
    "": "-",
    "": "-",
    "¦": "...",
    "": '"',
    "": '"',
}


def normalize_text(s: str) -> str:

    s = unicodedata.normalize("NFC", s)

    for k, v in COMMON_REPLACEMENTS.items():

        s = s.replace(k, v)

    for k, v in MOJIBAKE_FIXES.items():

        s = s.replace(k, v)

    return s


def fix_file(path: Path) -> bool:

    raw = path.read_bytes()

    try:

        text = raw.decode("utf-8")

    except UnicodeDecodeError:

        try:

            text = raw.decode("cp1252")

        except Exception:

            text = raw.decode("utf-8", errors="replace")

    new_text = normalize_text(text)

    if new_text != text:

        path.write_text(new_text, encoding="utf-8", newline="\n")

        return True

    return False


def main():

    if len(sys.argv) < 2:

        targets = [Path("main_app.py")]

    else:

        targets = [Path(p) for p in sys.argv[1:]]

    changed = 0

    for p in targets:

        if p.exists() and p.is_file():

            if fix_file(p):

                print(f"Fixed: {p}")

                changed += 1

            else:

                print(f"No changes: {p}")

        else:

            print(f"Skip (missing): {p}")

    print(f"Done. Files changed: {changed}")


if __name__ == "__main__":

    main()
