from pathlib import Path

import sys


p = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("main.app.py")

lines = p.read_text(encoding="utf-8", errors="replace").splitlines()

out = []

i = 0

while i < len(lines):

    line = lines[i]

    if (
        'self.btn_late = self._primary_btn("Vérifier retards' in line
        and not line.strip().endswith('")')
    ):

        # skip this malformed line and possibly the preceding duplicate pdf connect line if it's right before

        # But safer: skip this line only; duplicates will be handled by keeping the correct block elsewhere

        i += 1

        continue

    # also drop an extra duplicate pdf connect directly following malformed lines

    if "self.btn_pdf.clicked.connect(self._export_pdf)" in line:

        # Check if next line is another malformed btn_late

        if (
            i + 1 < len(lines)
            and 'self.btn_late = self._primary_btn("Vérifier retards' in lines[i + 1]
            and not lines[i + 1].strip().endswith('")')
        ):

            # skip this pdf connect line as well (it belongs to broken block)

            i += 1

            continue

    # drop stray duplicate connection line

    if line.strip() == "self.btn_late.clicked.connect(self._check_late)":

        i += 1

        continue

    out.append(line)

    i += 1

p.write_text("\n".join(out) + "\n", encoding="utf-8")

print("Fixed malformed button lines if present.")
