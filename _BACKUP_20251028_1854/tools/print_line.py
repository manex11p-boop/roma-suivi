import sys

from pathlib import Path


p = Path(sys.argv[1])

line_no = int(sys.argv[2])

text = p.read_text(encoding="utf-8", errors="replace").splitlines()

idx = line_no - 1

if 0 <= idx < len(text):

    print("REPR:", repr(text[idx]))

    print("TEXT:", text[idx])

else:

    print("Out of range:", line_no, "len=", len(text))
