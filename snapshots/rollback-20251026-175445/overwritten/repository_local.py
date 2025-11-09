




"""





Repository for interacting with the local SQLite database.





"""








import logging
import sqlite3
from typing import Any, Dict, List, Optional

from datastore_sqlite import get_db_connection
from src.data.models import Envoi


logger = logging.getLogger(__name__)








class LocalRepository:


    """





    Repository for local data operations using SQLite.





    """





    def __init__(self):


        """Initializes the local repository."""





        self.conn = get_db_connection()





        # Ensure schema exists





        try:





            from datastore_sqlite import ensure_envois_schema





            ensure_envois_schema(self.conn)





        except Exception as e:





            logger.error(f"Failed to ensure local schema: {e}")





    def get_all_envois(self) -> List[Envoi]:


        """





        Retrieves all 'envois' from the local SQLite database.





        """





        envois = []





        try:





            self.conn.row_factory = sqlite3.Row





            cursor = self.conn.cursor()





            cursor.execute("SELECT * FROM envois ORDER BY created_at DESC")





            rows = cursor.fetchall()





            for row in rows:





                envois.append(Envoi.parse_obj(dict(row)))





            logger.info(f"Fetched {len(envois)} records from local SQLite database.")





        except Exception as e:





            logger.error(f"Failed to get all envois from local DB: {e}", exc_info=True)





        return envois





    def get_envoi_by_id(self, envoi_id: str) -> Optional[Envoi]:


        """





        Retrieves a single 'envoi' by its ID from the local database.





        """





        try:





            self.conn.row_factory = sqlite3.Row





            cursor = self.conn.cursor()





            cursor.execute("SELECT * FROM envois WHERE id = ?", (envoi_id,))





            row = cursor.fetchone()





            if row:





                return Envoi.parse_obj(dict(row))





            return None





        except Exception as e:





            logger.error(f"Failed to get envoi by id {envoi_id} from local DB: {e}")





            return None





    def create_envoi(self, envoi: Envoi) -> bool:


        """





        Creates a new envoi record in the local database.





        """





        try:





            payload = envoi.dict()





            keys = payload.keys()





            columns = ", ".join(keys)





            placeholders = ", ".join(["?"] * len(keys))





            values = list(payload.values())





            cursor = self.conn.cursor()





            cursor.execute(


                f"INSERT INTO envois ({columns}) VALUES ({placeholders})", values


            )





            self.conn.commit()





            return True





        except Exception as e:





            logger.error(f"Failed to create envoi in local DB: {e}")





            return False





    def update_envoi(self, envoi_id: str, updates: Dict[str, Any]) -> bool:


        """





        Updates an existing envoi record in the local database.





        """





        try:





            # Filter out keys that are not in the Envoi model to prevent errors





            valid_keys = [field for field in Envoi.__fields__]





            update_fields = {k: v for k, v in updates.items() if k in valid_keys}





            if not update_fields:





                logger.warning("Update called with no valid fields to update.")





                return False





            set_clause = ", ".join([f"{key} = ?" for key in update_fields.keys()])





            values = list(update_fields.values())





            values.append(envoi_id)





            cursor = self.conn.cursor()





            cursor.execute(


                f"UPDATE envois SET {set_clause} WHERE id = ?", tuple(values)


            )





            self.conn.commit()





            return cursor.rowcount > 0





        except Exception as e:





            logger.error(f"Failed to update envoi {envoi_id} in local DB: {e}")





            return False





    def delete_envoi(self, envoi_id: str) -> bool:


        """





        Deletes an envoi record from the local database.





        """





        try:





            cursor = self.conn.cursor()





            cursor.execute("DELETE FROM envois WHERE id = ?", (envoi_id,))





            self.conn.commit()





            return cursor.rowcount > 0





        except Exception as e:





            logger.error(f"Failed to delete envoi {envoi_id} from local DB: {e}")





            return False


