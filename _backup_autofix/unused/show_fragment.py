from pathlib import Path
p = Path(__file__).resolve().parent.parent / 'main.app.py'
s = p.read_bytes().decode('utf-8', errors='replace')
lines = s.splitlines()
keywords = ['new_password', 'updates["password"', 'updates["niveau_acces"', 'user.update(']
for i, l in enumerate(lines, start=1):
    for k in keywords:
        if k in l:
            start = max(1, i-5)
            end = min(len(lines), i+5)
            print(f"--- around line {i} (keyword='{k}') ---")
            for j in range(start, end+1):
                prefix = '>' if j==i else ' '
                print(f"{prefix}{j:5d}: {lines[j-1]}")
            print('\n')
