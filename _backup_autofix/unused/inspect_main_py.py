p = r"C:\Users\hp\Desktop\SUIVI\main.app.py"
with open(p, encoding='utf-8') as f:
    for i, line in enumerate(f, start=1):
        if 'new_password' in line or 'updates[' in line:
            print(i, line.rstrip())
