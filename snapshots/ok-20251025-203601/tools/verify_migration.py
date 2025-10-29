# -*- coding: utf-8 -*-
import sqlite3

con = sqlite3.connect("roma.db")
cur = con.cursor()

print("\n" + "=" * 80)
print("VÃ‰RIFICATION TABLE ENVOIS (3 premiÃ¨res lignes)")
print("=" * 80)

cur.execute("SELECT id, qte_prevue, qte_recue, ecart, statut FROM envois LIMIT 3")
for row in cur.fetchall():
    print(
        f"ID: {row[0][:8]}... | qte_prevue: {row[1]} | qte_recue: {row[2]} | ecart: {row[3]} | statut: {row[4]}"
    )

print("=" * 80)
print("âœ… Colonnes qte_prevue et qte_recue fonctionnelles!")
print()

# VÃ©rifier la vue de compatibilitÃ©
print("=" * 80)
print("VÃ‰RIFICATION VUE envois_compat (alias anciens noms)")
print("=" * 80)

cur.execute(
    "SELECT id, quantite_prevue, quantite_receptionnee FROM envois_compat LIMIT 2"
)
for row in cur.fetchall():
    print(
        f"ID: {row[0][:8]}... | quantite_prevue: {row[1]} | quantite_receptionnee: {row[2]}"
    )

print("=" * 80)
print("âœ… Vue de compatibilitÃ© fonctionnelle!")
print()

con.close()

