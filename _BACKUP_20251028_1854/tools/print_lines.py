import sys

from pathlib import Path


p = Path(sys.argv[1])

start = int(sys.argv[2])

end = int(sys.argv[3])

text = p.read_text(encoding="utf-8", errors="replace").splitlines()

for i in range(start - 1, min(end, len(text))):

    print(f"{i+1:05d}: {repr(text[i])}")
