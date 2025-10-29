# Migration script: Ajout colonne reference
Write-Host "Migration: ajout colonne reference"

# Utiliser python via les tâches (contourne le problème PATH)
$taskResult = python -c "
import sqlite3
from pathlib import Path

db_path = 'data.db'
if Path(db_path).exists():
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Vérifier colonnes existantes
        cursor.execute('PRAGMA table_info(envois)')
        columns = [row[1] for row in cursor.fetchall()]
        
        if 'reference' not in columns:
            cursor.execute('ALTER TABLE envois ADD COLUMN reference TEXT')
            conn.commit()
            print('✅ Colonne reference ajoutée')
        else:
            print('✅ Colonne reference déjà présente')
        
        conn.close()
    except Exception as e:
        print(f'❌ Erreur: {e}')
else:
    print('❌ Base data.db introuvable')
"

Write-Host "Migration terminée"