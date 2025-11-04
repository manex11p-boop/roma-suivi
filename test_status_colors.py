#!/usr/bin/env python3
"""
Script de test pour vérifier l'application des couleurs de statut
"""

import sys
import os
import sqlite3

def test_status_colors():
    """Test les couleurs de statut dans l'application"""
    print("=== TEST DES COULEURS DE STATUT ===")
    
    # Connexion directe à la base SQLite
    possible_dbs = ["roma.db", "suivi.db", "data.db", "envois.db"]
    db_path = None
    
    for db_file in possible_dbs:
        full_path = os.path.join(os.path.dirname(__file__), db_file)
        if os.path.exists(full_path):
            db_path = full_path
            break
    
    if not db_path:
        print(f"❌ Aucune base de données trouvée parmi: {possible_dbs}")
        return
    
    print(f"✅ Utilisation de la base: {os.path.basename(db_path)}")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Récupérer quelques envois pour test
    cursor.execute("SELECT * FROM envois LIMIT 20")
    envois = cursor.fetchall()
    
    if not envois:
        print("❌ Aucun envoi trouvé pour le test")
        return
    
    print(f"✅ {len(envois)} envois trouvés")
    
    # Simuler la fonction _calculate_official_status
    def calculate_status(row_data, idx):
        """Simule le calcul de statut avec couleurs"""
        try:
            statut = str(row_data[idx.get("statut", 7)]).lower()
            ecart = float(row_data[idx.get("ecart", 13)] or 0)
            
            # Logique de couleurs
            if "action" in statut or ecart < 0:
                return "Action requise", "#FF4500", "#FFFFFF"  # Rouge
            elif "attente" in statut or "retard" in statut or ecart > 0:
                return "En attente", "#FF9506", "#FFFFFF"  # Orange  
            elif "clôturé" in statut or "conforme" in statut or ecart == 0:
                return "Conforme", "#16A085", "#FFFFFF"  # Vert
            else:
                return "En attente", "#FF9506", "#FFFFFF"  # Défaut orange
                
        except Exception as e:
            return "En attente", "#FF9506", "#FFFFFF"
    
    # Créer un mapping d'index simple
    idx = {
        "id": 0, "statut": 7, "ecart": 13, "quantite_prevue": 8, "quantite_recue": 9
    }
    
    # Tester sur les 10 premiers envois
    print("\n=== APERÇU DES STATUTS ET COULEURS ===")
    for i, envoi in enumerate(envois[:10]):
        status_text, bg_color, fg_color = calculate_status(envoi, idx)
        
        # Afficher les détails
        envoi_id = str(envoi[0])
        statut_original = str(envoi[7]) if len(envoi) > 7 else "N/A"
        ecart = float(envoi[13]) if len(envoi) > 13 and envoi[13] else 0.0
        
        print(f"Envoi {envoi_id:>3s}: {statut_original:12s} -> {status_text:15s} (écart: {ecart:+6.2f}) | Couleur: {bg_color}")
    
    print("\n=== DISTRIBUTION DES STATUTS ===")
    status_count = {}
    for envoi in envois:
        status_text, bg_color, fg_color = calculate_status(envoi, idx)
        status_count[status_text] = status_count.get(status_text, 0) + 1
    
    for status, count in status_count.items():
        print(f"{status:15s}: {count:3d} envois")
    
    print("\n✅ Test des couleurs de statut terminé")
    conn.close()

if __name__ == "__main__":
    test_status_colors()