p = r"C:\Users\hp\Desktop\SUIVI\main.app.py"
start = 620
end = 660
with open(p, encoding='utf-8') as f:
    lines = f.readlines()
for i in range(start-1, min(end, len(lines))):
    print(f"{i+1}: {lines[i].rstrip()}")
