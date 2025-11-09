import re


with open("main_app.py", encoding="utf-8") as f:
    content = f.read()

# Correction des caractères problématiques
content = re.sub(
    r"Application PyQt5 .*Gestion des Envois.*ROMA.*",
    "# Application PyQt5 - Gestion des Envois (ROMA)",
    content,
)

with open("main_app.py", "w", encoding="utf-8") as f:
    f.write(content)

print("✅ Ligne problématique corrigée")
