#!/usr/bin/env python3





"""





Repository local pour les envois - Interface standardisée





"""








import os
import sqlite3
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional


class LocalRepository:


    """Repository local pour gérer les envois avec interface standardisée"""





    def __init__(self, db_path: str = None):





        self.db_path = db_path or self._find_db_path()





        self._ensure_connection()





    def _find_db_path(self) -> str:


        """Trouve automatiquement le chemin de la base de données"""





        for path in ["data/roma.db", "db/roma.db", "roma.db"]:





            if os.path.exists(path):





                return path





        return "data/roma.db"  # défaut





    def _ensure_connection(self):


        """Assure que la base de données est accessible"""





        try:





            conn = sqlite3.connect(self.db_path)





            conn.close()





        except Exception as e:





            print(f"[ERROR] Impossible de se connecter à {self.db_path}: {e}")





            raise





    def _get_connection(self) -> sqlite3.Connection:


        """Obtient une connexion à la base de données"""





        conn = sqlite3.connect(self.db_path)





        conn.row_factory = sqlite3.Row  # Pour accéder aux colonnes par nom





        return conn





    def create_envoi(self, data: Dict[str, Any]) -> str:


        """





        Crée un nouvel envoi











        Args:





            data: Dictionnaire avec les données de l'envoi











        Returns:





            ID de l'envoi créé





        """





        conn = self._get_connection()





        cursor = conn.cursor()





        try:





            # Générer un ID unique si non fourni





            envoi_id = data.get("id") or f"env_{uuid.uuid4().hex[:8]}"





            # Préparer les données avec valeurs par défaut





            now = datetime.now().isoformat()





            insert_data = {


                "id": envoi_id,


                "ref": data.get("ref", ""),


                "client": data.get("client", ""),


                "statut": data.get("statut", "En préparation"),


                "type": data.get("type", ""),


                "reference": data.get("reference", ""),


                "description": data.get("description", ""),


                "expediteur": data.get("expediteur", ""),


                "destinataire": data.get("destinataire", ""),


                "adresse": data.get("adresse", ""),


                "date_envoi": data.get("date_envoi", ""),


                "qte_prevue": data.get("qte_prevue", 0),


                "qte_recue": data.get("qte_recue", 0),


                "ecart": data.get("ecart", 0),


                "receptionnaire": data.get("receptionnaire", ""),


                "date_reception": data.get("date_reception", ""),


                "commentaire_reception": data.get("commentaire_reception", ""),


                "etat_reception": data.get("etat_reception", ""),


                "date_prevue": data.get("date_prevue", ""),


                "poids_kg": data.get("poids_kg", 0),


                "transporteur": data.get("transporteur", ""),


                "mode_transport": data.get("mode_transport", ""),


                "cout_transport": data.get("cout_transport", 0),


                "created_at": now,


                "updated_at": datetime.now().timestamp(),


                "synced": 0,


                "deleted_at": None,


                "device_id": data.get("device_id", "local"),


                "qte_receptionnee": data.get("qte_receptionnee", 0),


            }





            # Construire la requête INSERT





            columns = list(insert_data.keys())





            placeholders = [f":{col}" for col in columns]





            query = f"""





                INSERT INTO envois ({', '.join(columns)})





                VALUES ({', '.join(placeholders)})





            """





            cursor.execute(query, insert_data)





            conn.commit()





            print(f"[OK] Envoi créé: {envoi_id}")





            return envoi_id





        except Exception as e:





            print(f"[ERROR] Erreur création envoi: {e}")





            conn.rollback()





            raise





        finally:





            conn.close()





    def get_all_envois(self, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:


        """





        Récupère tous les envois avec filtres optionnels











        Args:





            filters: Dictionnaire de filtres (statut, client, etc.)











        Returns:





            Liste des envois





        """





        conn = self._get_connection()





        cursor = conn.cursor()





        try:





            # Base query





            query = "SELECT * FROM envois WHERE deleted_at IS NULL"





            params = {}





            # Ajouter les filtres





            if filters:





                filter_conditions = []





                for key, value in filters.items():





                    if value and key in ["statut", "client", "type", "transporteur"]:





                        filter_conditions.append(f"{key} = :{key}")





                        params[key] = value





                    elif key == "date_from" and value:





                        filter_conditions.append("date_envoi >= :date_from")





                        params["date_from"] = value





                    elif key == "date_to" and value:





                        filter_conditions.append("date_envoi <= :date_to")





                        params["date_to"] = value





                if filter_conditions:





                    query += " AND " + " AND ".join(filter_conditions)





            # Trier par date de création (plus récents en premier)





            query += " ORDER BY created_at DESC"





            cursor.execute(query, params)





            rows = cursor.fetchall()





            # Convertir en dictionnaires





            envois = []





            for row in rows:





                envoi = dict(row)





                # Calculer l'écart automatiquement





                if envoi["qte_prevue"] and envoi["qte_recue"]:





                    envoi["ecart"] = envoi["qte_recue"] - envoi["qte_prevue"]





                envois.append(envoi)





            print(f"[OK] {len(envois)} envois récupérés")





            return envois





        except Exception as e:





            print(f"[ERROR] Erreur récupération envois: {e}")





            raise





        finally:





            conn.close()





    def get_envoi_by_id(self, envoi_id: str) -> Optional[Dict[str, Any]]:


        """Récupère un envoi par son ID"""





        conn = self._get_connection()





        cursor = conn.cursor()





        try:





            cursor.execute(


                "SELECT * FROM envois WHERE id = ? AND deleted_at IS NULL", (envoi_id,)


            )





            row = cursor.fetchone()





            if row:





                return dict(row)





            return None





        except Exception as e:





            print(f"[ERROR] Erreur récupération envoi {envoi_id}: {e}")





            raise





        finally:





            conn.close()





    def update_envoi(self, envoi_id: str, updates: Dict[str, Any]) -> bool:


        """





        Met à jour un envoi











        Args:





            envoi_id: ID de l'envoi à mettre à jour





            updates: Dictionnaire des champs à mettre à jour











        Returns:





            True si succès, False sinon





        """





        conn = self._get_connection()





        cursor = conn.cursor()





        try:





            # Ajouter timestamp de modification





            updates["updated_at"] = datetime.now().timestamp()





            updates["synced"] = 0  # Marquer comme non synchronisé





            # Construire la requête UPDATE





            set_clauses = [f"{key} = :{key}" for key in updates.keys()]





            query = f"UPDATE envois SET {', '.join(set_clauses)} WHERE id = :id"





            # Ajouter l'ID aux paramètres





            params = dict(updates)





            params["id"] = envoi_id





            cursor.execute(query, params)





            if cursor.rowcount > 0:





                conn.commit()





                print(f"[OK] Envoi {envoi_id} mis à jour")





                return True





            else:





                print(f"[WARN] Aucun envoi trouvé avec l'ID {envoi_id}")





                return False





        except Exception as e:





            print(f"[ERROR] Erreur mise à jour envoi {envoi_id}: {e}")





            conn.rollback()





            raise





        finally:





            conn.close()





    def mark_received(


        self,


        envoi_id: str,


        qte_recue: float,


        receptionnaire: str = "",


        commentaire: str = "",


    ) -> bool:


        """





        Marque un envoi comme reçu











        Args:





            envoi_id: ID de l'envoi





            qte_recue: Quantité reçue





            receptionnaire: Nom du réceptionnaire





            commentaire: Commentaire de réception











        Returns:





            True si succès





        """





        updates = {


            "qte_recue": qte_recue,


            "qte_receptionnee": int(qte_recue),


            "receptionnaire": receptionnaire,


            "commentaire_reception": commentaire,


            "date_reception": datetime.now().strftime("%Y-%m-%d"),


            "etat_reception": "Reçu" if qte_recue > 0 else "Non reçu",


            "statut": "Livré",


        }





        # Calculer l'écart





        envoi = self.get_envoi_by_id(envoi_id)





        if envoi and envoi.get("qte_prevue"):





            updates["ecart"] = qte_recue - envoi["qte_prevue"]





        return self.update_envoi(envoi_id, updates)





    def delete_envoi(self, envoi_id: str) -> bool:


        """





        Supprime (marque comme supprimé) un envoi











        Args:





            envoi_id: ID de l'envoi à supprimer











        Returns:





            True si succès





        """





        updates = {"deleted_at": datetime.now().timestamp(), "synced": 0}





        return self.update_envoi(envoi_id, updates)





    def get_statistics(self) -> Dict[str, Any]:


        """Retourne des statistiques sur les envois"""





        conn = self._get_connection()





        cursor = conn.cursor()





        try:





            stats = {}





            # Total envois actifs





            cursor.execute("SELECT COUNT(*) FROM envois WHERE deleted_at IS NULL")





            stats["total_envois"] = cursor.fetchone()[0]





            # Par statut





            cursor.execute(


                """





                SELECT statut, COUNT(*)





                FROM envois





                WHERE deleted_at IS NULL





                GROUP BY statut





            """


            )





            stats["par_statut"] = dict(cursor.fetchall())





            # Envois en attente





            cursor.execute(


                """





                SELECT COUNT(*)





                FROM envois





                WHERE deleted_at IS NULL





                AND (statut NOT IN ('Livré', 'Annulé') OR statut IS NULL)





            """


            )





            stats["en_attente"] = cursor.fetchone()[0]





            # Livraisons récentes (7 derniers jours)





            cursor.execute(


                """





                SELECT COUNT(*)





                FROM envois





                WHERE deleted_at IS NULL





                AND statut = 'Livré'





                AND date_reception >= date('now', '-7 days')





            """


            )





            stats["livraisons_recent"] = cursor.fetchone()[0]





            return stats





        except Exception as e:





            print(f"[ERROR] Erreur calcul statistiques: {e}")





            return {}





        finally:





            conn.close()








# Test de base





if __name__ == "__main__":





    repo = LocalRepository()





    # Test création





    test_envoi = {


        "ref": "TEST001",


        "client": "Client Test",


        "type": "Colis",


        "description": "Test du repository",


        "qte_prevue": 5,


    }





    envoi_id = repo.create_envoi(test_envoi)





    print(f"Test envoi créé: {envoi_id}")





    # Test récupération





    envois = repo.get_all_envois()





    print(f"Total envois: {len(envois)}")





    # Test statistiques





    stats = repo.get_statistics()





    print(f"Statistiques: {stats}")


