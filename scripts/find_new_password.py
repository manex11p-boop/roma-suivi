from pathlib import Path
import re
p = Path(__file__).resolve().parent.parent / 'main.app.py'
s = p.read_bytes().decode('utf-8', errors='replace')
for m in re.finditer(r'new_password', s):
    idx = m.start()
    line = s.count('\n', 0, idx) + 1
    start = max(0, idx - 80)
    end = min(len(s), idx + 80)
    ctx = s[start:end].replace('\n','\\n')
    print(f'Found at line {line}: ...{ctx}...')

print('\n--- All lines containing "updates" (showing line numbers) ---')
for i, l in enumerate(s.splitlines(), start=1):
    if 'updates' in l:
        print(f'{i}: {l}')
