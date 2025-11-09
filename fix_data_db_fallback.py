#!/usr/bin/env python3


# Correction de data.db pour le cas fallback


import sqlite3


print("=== CORRECTION data.db (FALLBACK) ===")


conn = sqlite3.connect("data.db")


cursor = conn.cursor()


# Créer la table envois complète avec commentaire_recp


cursor.execute(
    """



CREATE TABLE IF NOT EXISTS envois (



    id INTEGER PRIMARY KEY AUTOINCREMENT,



    reference TEXT,



    type TEXT,



    description TEXT,



    expediteur TEXT,



    destinataire TEXT,



    adresse TEXT,



    date_envoi TEXT,



    statut TEXT,



    qte_prevue INTEGER,



    poids_kg REAL,



    transporteur TEXT,



    mode TEXT,



    cout_transport REAL,



    date_reception TEXT,



    etat_reception TEXT,



    qte_recue INTEGER,



    ecart INTEGER,



    commentaire_recp TEXT



)



"""
)


conn.commit()


print("✅ Table envois créée dans data.db avec commentaire_recp")


# Vérification


cursor.execute("PRAGMA table_info(envois)")


cols = [row[1] for row in cursor.fetchall()]


has_col = "commentaire_recp" in cols


print(
    f'✅ Vérification: {len(cols)} colonnes, commentaire_recp: {"présente" if has_col else "absente"}'
)


conn.close()


print("✅ data.db est maintenant prêt comme base de fallback")
